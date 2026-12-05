import { GuardError, identifier, need, publicText, sameRoute } from './contract.mjs';

export function waitFor(promise, signal) {
  const operation = Promise.resolve(promise);
  if (signal.aborted) {
    void operation.catch(() => {});
    return Promise.reject(signal.reason);
  }
  let rejectOnAbort;
  const aborted = new Promise((_, reject) => {
    rejectOnAbort = () => reject(signal.reason);
    signal.addEventListener('abort', rejectOnAbort, { once: true });
  });
  return Promise.race([operation, aborted]).finally(() => signal.removeEventListener('abort', rejectOnAbort));
}

function deadline(ms, code) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(new GuardError(code, 'Local wait limit exceeded.')), ms);
  return { signal: controller.signal, clear: () => clearTimeout(timer) };
}

async function dispose(activation) {
  void Promise.resolve(activation?.result).catch(() => {});
  const limit = deadline(3000, 'CLEANUP_TIMEOUT');
  try {
    need(typeof activation?.dispose === 'function', 'CLEANUP_MISSING', 'No activation disposer was returned.');
    await waitFor(Promise.resolve().then(() => activation.dispose()), limit.signal);
  } finally {
    limit.clear();
  }
}

export async function runActivation({ services, parent, intent, cwd, child, signal, result, validateStart, onCleanupSettled }) {
  // The Host reserves the supplied childId, checks the local backend and admits a flat spec.
  const pending = Promise.resolve().then(() => {
    signal.throwIfAborted();
    validateStart();
    return services.spawn.startActivation({
      provider: 'spawn', childId: child.id, label: 'MyGal explicit text delegation', parent, cwd,
      prompt: [{ type: 'text', text: intent.brief }], agentOptions: { ...intent.target, maxTokens: 2048 },
      signal, delivery: 'caller', maxDepth: 1,
    });
  });
  let activation;
  try {
    activation = await waitFor(pending, signal);
    result.childId = identifier(activation?.childId, 'INVALID_CHILD');
    need(result.childId === child.id && child.initialized === true,
      'INVALID_CHILD', 'Activation did not match the guarded local child.');
    need(typeof activation.result?.then === 'function', 'INVALID_CHILD', 'Missing child result.');
    const reply = await waitFor(activation.result, signal);
    result.stopReason = publicText(reply?.stopReason) ?? 'unknown';
    result.diagnostic = publicText(reply?.diagnostic);
    result.fallback = reply?.fallback === true;
    need(reply?.fallback === undefined || reply.fallback === false, 'UNEXPECTED_FALLBACK', 'Unexpected fallback.');
    const observed = services.agents.get(child.id)?.model?.current?.() ?? child.route;
    if (observed) result.hostChildRoute = { provider: observed.provider, model: observed.model };
    need(observed && sameRoute(observed, intent.target), 'CHILD_MISMATCH', 'The live child model did not match.');
    need(result.stopReason === 'completed' && child.requests === 1, 'CHILD_INCOMPLETE', 'The child did not complete one request.');
    result.output = publicText((Array.isArray(reply?.output) ? reply.output : [])
      .filter((item) => item?.type === 'text' && typeof item.text === 'string').map(({ text }) => text).join('\n').trim());
    result.status = 'completed';
  } catch (error) {
    if (!activation && signal.aborted) {
      result.cleanup = 'deferred';
      void pending.then(async (late) => {
        if (late?.childId === child.id) await dispose(late);
        else throw new GuardError('INVALID_CHILD', 'Unexpected late activation identity.');
      }, () => {}).then(() => onCleanupSettled(!services.agents.get(child.id)), () => onCleanupSettled(false));
    } else if (!activation && services.agents.get(child.id)) {
      result.cleanup = 'unconfirmed';
    }
    throw error;
  } finally {
    if (activation) {
      try {
        await dispose(activation);
        result.cleanup = 'disposed';
      } catch (error) {
        result.status = 'unknown';
        result.cleanup = 'unconfirmed';
        result.code ??= 'CLEANUP_UNCONFIRMED';
        result.cleanupError = error instanceof GuardError ? error.code : 'CLEANUP_FAILED';
      }
    }
  }
}
