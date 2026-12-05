// M22-R1. Exact arithmetic and fail-closed inputs for the independent adapter.
import { createHash } from 'node:crypto';
import { lstatSync, realpathSync } from 'node:fs';
import { isAbsolute, relative, resolve, sep } from 'node:path';

export const LIMIT_USD = 5_000_000_000; // 1 unit = USD 0.000000001.
export const BUCKETS = ['input', 'cacheRead', 'cacheWrite', 'output', 'reasoning'];
const SCALE = 1_000_000_000n;
const MILLION = 1_000_000n;
const IDENTIFIER = /^[a-zA-Z0-9][a-zA-Z0-9_./:@+-]{0,127}$/;
const SECRET = /(?:Bearer\s+[\w.-]{8,}|\b(?:sk|rk|ghp)[-_][\w-]{14,}|(?:api[_ -]?key|authorization|private[_ -]?key)\s*[:=])/i;

export class GuardError extends Error {
  constructor(code, message) {
    super(message);
    this.code = code;
  }
}

export function need(value, code, message) {
  if (!value) throw new GuardError(code, message);
}

export function offline() {
  need(process.permission?.has('net') === false && process.permission?.has('child') === false,
    'OFFLINE_REQUIRED', 'Run the adapter with Node permissions and without network or child-process access.');
}

export function exactKeys(value, required, optional = [], code = 'INVALID_INPUT') {
  need(value && Object.getPrototypeOf(value) === Object.prototype, code, 'Expected a plain object.');
  const keys = Object.keys(value);
  need(required.every((key) => Object.hasOwn(value, key)) &&
    keys.every((key) => required.includes(key) || optional.includes(key)), code, 'Missing or unsupported field.');
}

export function identifier(value, code = 'INVALID_ID') {
  need(typeof value === 'string' && IDENTIFIER.test(value) && !SECRET.test(value), code, 'Invalid exact identifier.');
  return value;
}

export function string(value, max, code = 'INVALID_TEXT') {
  need(typeof value === 'string' && value.length > 0 && value.length <= max &&
    value.trim() === value && !SECRET.test(value) && !value.includes('\0'), code, 'Invalid or sensitive text.');
  return value;
}

export const sameRoute = (a, b) => a?.provider === b?.provider && a?.model === b?.model;
export const routeKey = ({ provider, model }) => JSON.stringify([provider, model]);

export function route(value) {
  exactKeys(value, ['provider', 'model'], [], 'INVALID_ROUTE');
  return { provider: identifier(value.provider, 'INVALID_ROUTE'), model: identifier(value.model, 'INVALID_ROUTE') };
}

export function count(n, max = 1_000_000_000, code = 'UNKNOWN_CAP') {
  need(Number.isSafeInteger(n) && n >= 0 && n <= max, code, 'Invalid or unknown integer limit.');
  return n;
}

export function units(value, code = 'UNKNOWN_PRICE') {
  need(typeof value === 'string' && /^(?:0|[1-9][0-9]{0,5})(?:\.[0-9]{1,9})?$/.test(value),
    code, 'Expected a finite decimal amount with at most nine fractional digits.');
  const [whole, fraction = ''] = value.split('.');
  return BigInt(whole) * SCALE + BigInt(fraction.padEnd(9, '0'));
}

const ceil = (n, d) => (n + d - 1n) / d;
export const asUsd = (minor) => {
  const v = BigInt(minor);
  return `${v / SCALE}.${String(v % SCALE).padStart(9, '0')}`;
};

function provenance(value, options) {
  exactKeys(value, ['source', 'asOf', ...options], [], 'UNVERIFIED_EVIDENCE');
  let source;
  try { source = new URL(value.source); } catch { /* rejected below */ }
  need(source?.protocol === 'https:' && !source.username && !source.password &&
    !source.search && !source.hash && !SECRET.test(value.source), 'UNVERIFIED_EVIDENCE', 'Use a clean HTTPS evidence reference.');
  const date = new Date(value.asOf);
  need(typeof value.asOf === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(value.asOf) &&
    !Number.isNaN(+date) && date.toISOString().slice(0, 10) === value.asOf, 'UNVERIFIED_EVIDENCE', 'Evidence date is invalid.');
}

function billable(value) {
  exactKeys(value, BUCKETS, [], 'UNKNOWN_PRICE');
  return Object.fromEntries(BUCKETS.map((bucket) => [bucket, units(value[bucket])]));
}

export function caps(value) {
  exactKeys(value, ['requests', 'tokens', 'enforcement', 'evidence'], [], 'UNKNOWN_CAP');
  need(value.enforcement === 'verified-mock-boundary', 'UNKNOWN_CAP', 'No verified boundary for these caps.');
  identifier(value.evidence, 'UNKNOWN_CAP');
  exactKeys(value.tokens, BUCKETS, [], 'UNKNOWN_CAP');
  const tokens = Object.fromEntries(BUCKETS.map((key) => [key, count(value.tokens[key])]));
  const requests = count(value.requests, 100, 'UNKNOWN_CAP');
  need(requests > 0 && tokens.input > 0 && tokens.output > 0, 'UNKNOWN_CAP', 'Input, output and request caps must be positive.');
  return { requests, tokens, enforcement: value.enforcement, evidence: value.evidence };
}

function priced(value) {
  exactKeys(value, ['route', 'pricing', 'caps']);
  const target = route(value.route);
  const tariff = value.pricing;
  provenance(tariff, ['currency', 'verified', 'perMillion', 'fx']);
  need(tariff.verified === true && typeof tariff.currency === 'string' && /^[A-Z]{3}$/.test(tariff.currency),
    'UNKNOWN_CURRENCY', 'Missing verified billing currency or rates.');
  let fx = SCALE;
  if (tariff.currency === 'USD') {
    need(tariff.fx === null, 'UNKNOWN_CURRENCY', 'USD should use its native amount.');
  } else {
    need(tariff.fx, 'UNKNOWN_CURRENCY', 'Missing conservative USD conversion evidence.');
    provenance(tariff.fx, ['verified', 'usdUpperPerUnit']);
    need(tariff.fx.verified === true, 'UNKNOWN_CURRENCY', 'Currency conversion evidence is unverified.');
    fx = units(tariff.fx.usdUpperPerUnit, 'UNKNOWN_CURRENCY');
    need(fx > 0n, 'UNKNOWN_CURRENCY', 'Missing conservative USD conversion bound.');
  }
  const rates = billable(tariff.perMillion);
  const bounds = caps(value.caps);
  // Disjoint, independently bounded token dimensions; ceil each request.
  const perRequest = BUCKETS.reduce((amount, k) =>
    amount + ceil(BigInt(bounds.tokens[k]) * rates[k] * fx, MILLION * SCALE), 0n);
  const worst = perRequest * BigInt(bounds.requests);
  need(worst <= BigInt(LIMIT_USD), 'OVER_BUDGET', 'One role alone exceeds the experiment budget.');
  return { route: target, pricing: JSON.parse(JSON.stringify(tariff)), caps: bounds, fx, usd: Number(worst) };
}

export function stable(value) {
  if (Array.isArray(value)) return value.map(stable);
  if (value !== null && typeof value === 'object') {
    return Object.fromEntries(Object.keys(value).sort().map((k) => [k, stable(value[k])]));
  }
  return value;
}

export const digest = (value) => createHash('sha256').update(JSON.stringify(stable(value))).digest('hex');

export function policyConfig(input) {
  exactKeys(input, ['mode', 'scope', 'approvalRef', 'workspaceRoot', 'parent', 'children']);
  need(input.mode === 'offline-mock', 'PAID_HOST_BLOCKED', 'No verified request-wide guard for the real DSH Host.');
  need(input.scope === 'M22-R', 'INVALID_SCOPE', 'Use the isolated Model Router trial ledger.');
  identifier(input.approvalRef);
  need(typeof input.workspaceRoot === 'string' && isAbsolute(input.workspaceRoot) &&
    resolve(input.workspaceRoot) === input.workspaceRoot && physicalDirectory(input.workspaceRoot), 'UNSAFE_CWD', 'Workspace root must be a physical isolated directory.');
  const parent = priced(input.parent);
  need(Array.isArray(input.children) && input.children.length > 0, 'INVALID_ROUTE', 'Explicit approved child routes are required.');
  const children = new Map();
  for (const item of input.children.map(priced)) {
    const key = routeKey(item.route);
    need(!children.has(key) && !sameRoute(parent.route, item.route), 'DUPLICATE_ROUTE', 'Duplicate or non-cross-model route.');
    children.set(key, item);
  }
  return { approvalRef: input.approvalRef, workspaceRoot: input.workspaceRoot, parent, children };
}

function physicalDirectory(path) {
  try {
    return lstatSync(path).isDirectory() && realpathSync(path) === path;
  } catch {
    return false;
  }
}

export function safeCwd(root, cwd) {
  need(typeof cwd === 'string' && isAbsolute(cwd) && cwd === resolve(cwd), 'UNSAFE_CWD', 'Use a canonical trial directory.');
  const rel = relative(root, cwd);
  need(rel && rel !== '..' && !rel.startsWith('..' + sep) && !isAbsolute(rel), 'UNSAFE_CWD', 'Trial directory is outside the isolated root.');
  need(physicalDirectory(root), 'UNSAFE_CWD', 'Workspace root changed.');
  let entry = root;
  for (const part of rel.split(sep)) {
    entry = resolve(entry, part);
    need(physicalDirectory(entry), 'UNSAFE_CWD', 'Trial path contains a missing directory, symbolic link or non-directory.');
  }
  return cwd;
}

export function billedUsd(amount, currency, pricedRole) {
  need(currency === pricedRole.pricing.currency, 'UNKNOWN_CURRENCY', 'Receipt currency changed.');
  const value = ceil(units(amount, 'INVALID_RECEIPT') * pricedRole.fx, SCALE);
  need(value <= BigInt(Number.MAX_SAFE_INTEGER), 'INVALID_RECEIPT', 'Receipt outside exact ledger range.');
  return Number(value);
}

export function publicText(value) {
  if (typeof value !== 'string' || SECRET.test(value)) return null;
  return value.slice(0, 2048);
}
