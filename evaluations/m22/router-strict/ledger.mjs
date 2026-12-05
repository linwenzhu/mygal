// M22-R standalone ledger. Uses the M22-C BEGIN IMMEDIATE + integer USD pattern.
import { DatabaseSync } from 'node:sqlite';
import { closeSync, lstatSync, openSync, realpathSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import {
  BUCKETS, LIMIT_USD, asUsd, billedUsd, count, digest, exactKeys, identifier, need, offline, route, sameRoute,
} from './contract.mjs';

const SCHEMA = `
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS trials (
  id TEXT PRIMARY KEY, intent_hash TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS attempts (
  trial TEXT NOT NULL REFERENCES trials, ordinal INTEGER NOT NULL, fingerprint TEXT NOT NULL UNIQUE,
  parent_id TEXT NOT NULL UNIQUE, child_id TEXT UNIQUE, contract TEXT NOT NULL,
  reserved INTEGER NOT NULL, state TEXT NOT NULL CHECK (state IN ('held','unknown','settled','retryable','violation')),
  actual INTEGER, receipt_hash TEXT, reason TEXT, started TEXT NOT NULL,
  PRIMARY KEY (trial, ordinal)
);
CREATE TABLE IF NOT EXISTS observed_requests (
  provider TEXT NOT NULL, request_id TEXT NOT NULL, fingerprint TEXT NOT NULL REFERENCES attempts(fingerprint),
  role TEXT NOT NULL, PRIMARY KEY(provider,request_id)
);
CREATE TABLE IF NOT EXISTS requests (
  provider TEXT NOT NULL, request_id TEXT NOT NULL, fingerprint TEXT NOT NULL REFERENCES attempts(fingerprint),
  role TEXT NOT NULL, session_id TEXT NOT NULL, requested TEXT NOT NULL, returned TEXT NOT NULL,
  tokens TEXT NOT NULL, usd INTEGER NOT NULL, amount TEXT NOT NULL, currency TEXT NOT NULL,
  PRIMARY KEY(provider,request_id)
);`;

function safeLedger(file) {
  const path = resolve(file);
  const parent = dirname(path);
  need(realpathSync(parent) === parent, 'UNSAFE_LEDGER', 'Use a physical private ledger directory.');
  const folder = lstatSync(parent);
  need(folder.isDirectory() && (folder.mode & 0o077) === 0, 'UNSAFE_LEDGER', 'Ledger directory must be private (0700).');
  try { closeSync(openSync(path, 'wx', 0o600)); } catch (error) {
    if (error.code !== 'EEXIST') throw error;
  }
  const info = lstatSync(path);
  need(!info.isSymbolicLink() && info.isFile() && (info.mode & 0o077) === 0 && info.nlink === 1,
    'UNSAFE_LEDGER', 'Ledger file must be private and unlinked.');
  return path;
}

export class Ledger {
  #db;
  constructor(file) {
    offline();
    this.#db = new DatabaseSync(safeLedger(file), { timeout: 2500 });
    try {
      this.#db.exec('PRAGMA foreign_keys=ON; PRAGMA busy_timeout=2500;');
      this.#atomic(() => {
        const tables = this.#db.prepare("select name from sqlite_master where type='table'").all();
        if (tables.length) {
          need(tables.some(({ name }) => name === 'meta'), 'WRONG_LEDGER', 'Use a new M22-R ledger.');
          const mark = this.#db.prepare("select value from meta where key='protocol'").get();
          need(mark?.value === 'M22-R1-offline-v1', 'WRONG_LEDGER', 'This file is not an M22-R ledger.');
        } else {
          this.#db.exec(SCHEMA);
          this.#db.prepare('insert into meta values (?,?)').run('protocol', 'M22-R1-offline-v1');
        }
      });
    } catch (error) {
      this.close();
      throw error;
    }
  }

  close() { this.#db.close(); }

  #atomic(action) {
    this.#db.exec('BEGIN IMMEDIATE');
    try {
      const value = action();
      this.#db.exec('COMMIT');
      return value;
    } catch (error) {
      this.#db.exec('ROLLBACK');
      throw error;
    }
  }

  summary() {
    const sums = this.#db.prepare(`
      select coalesce(sum(actual),0) as settled,
             coalesce(sum(case when state in ('held','unknown') then reserved else 0 end),0) as held,
             count(case when state in ('held','unknown') then 1 end) as open,
             count(case when state='violation' then 1 end) as violations from attempts
    `).get();
    return { ...sums, limitUsd: asUsd(LIMIT_USD), settledUsd: asUsd(sums.settled), heldUsd: asUsd(sums.held) };
  }

  pending() {
    return this.#db.prepare("select trial,fingerprint,state,parent_id,child_id,reason from attempts where state in ('held','unknown')").all();
  }

  attempt(fingerprint) {
    const row = this.#db.prepare('select * from attempts where fingerprint=?').get(fingerprint);
    need(row, 'NO_ATTEMPT', 'Unknown trial attempt.');
    return row;
  }

  requests(fingerprint) {
    this.attempt(fingerprint);
    return this.#db.prepare('select * from requests where fingerprint=? order by role,provider,request_id').all(fingerprint)
      .map(({ requested, returned, tokens, ...row }) => ({
        ...row, requested: JSON.parse(requested), returned: JSON.parse(returned), tokens: JSON.parse(tokens), usd: asUsd(row.usd),
      }));
  }

  reserve(plan) {
    return this.#atomic(() => {
      const budget = this.summary();
      need(!budget.open && !budget.violations, 'ACTIVE_OR_BLOCKED', 'An unsettled trial or billing violation blocks dispatch.');
      const sum = count(plan.parent.usd, LIMIT_USD, 'INVALID_RESERVATION') +
        count(plan.child.usd, LIMIT_USD, 'INVALID_RESERVATION');
      need(sum <= LIMIT_USD - budget.settled - budget.held, 'OVER_BUDGET', 'Settled plus held plus requested exceeds USD 5.00.');
      const trial = this.#db.prepare('select * from trials where id=?').get(plan.trial);
      const collision = this.#db.prepare('select id from trials where intent_hash=?').get(plan.intentHash);
      need(!collision || collision.id === plan.trial, 'DUPLICATE_TRIAL', 'Equivalent trial intent already exists.');
      let ordinal = 1;
      if (trial) {
        need(trial.intent_hash === plan.intentHash, 'CHANGED_TRIAL', 'Trial intent changed.');
        const last = this.#db.prepare('select ordinal,state,contract from attempts where trial=? order by ordinal desc limit 1').get(plan.trial);
        need(plan.retry === true && last.ordinal === 1 && last.state === 'retryable',
          'DUPLICATE_TRIAL', 'Only one explicit reconciled transient retry is allowed.');
        const previous = JSON.parse(last.contract);
        need(digest(previous) === digest(storeContract(plan)), 'CHANGED_TRIAL', 'The retry pricing, bounds or trial scope changed.');
        ordinal = 2;
      } else {
        need(plan.retry === false, 'INVALID_RETRY', 'No previous trial for retry.');
        this.#db.prepare('insert into trials values (?,?)').run(plan.trial, plan.intentHash);
      }
      need(!this.#db.prepare('select 1 from attempts where parent_id=? or child_id=?').get(plan.parentId, plan.parentId),
        'REUSED_SESSION', 'Use a new isolated parent session for each attempt.');
      const fingerprint = digest([plan.intentHash, ordinal, plan.parentId, plan.trial, storeContract(plan)]);
      this.#db.prepare(`
        insert into attempts(trial,ordinal,fingerprint,parent_id,contract,reserved,state,started)
        values (?,?,?,?,?,?,'held',?)
      `).run(plan.trial, ordinal, fingerprint, plan.parentId, JSON.stringify(storeContract(plan)), sum, new Date().toISOString());
      return { fingerprint, ordinal, reservedUsd: asUsd(sum) };
    });
  }

  bindChild(fingerprint, childId) {
    identifier(childId, 'INVALID_CHILD');
    this.#atomic(() => {
      const attempt = this.attempt(fingerprint);
      need(['held', 'unknown'].includes(attempt.state) && childId !== attempt.parent_id,
        'INVALID_CHILD', 'Child cannot be bound to this trial.');
      need(!attempt.child_id || attempt.child_id === childId, 'INVALID_CHILD', 'Child identity changed.');
      need(!this.#db.prepare('select 1 from attempts where (child_id=? or parent_id=?) and fingerprint<>?').get(childId, childId, fingerprint),
        'REUSED_SESSION', 'Child session was already bound.');
      this.#db.prepare('update attempts set child_id=? where fingerprint=?').run(childId, fingerprint);
    });
  }

  uncertain(fingerprint, reason) {
    identifier(reason, 'INVALID_REASON');
    this.#atomic(() => {
      const attempt = this.attempt(fingerprint);
      if (['held', 'unknown'].includes(attempt.state)) {
        this.#db.prepare("update attempts set state='unknown',reason=coalesce(reason,?) where fingerprint=?").run(reason, fingerprint);
      }
    });
  }

  recover(fingerprint) {
    // The offline operator confirms the original process has exited. This
    // preserves the full hold and does not infer a no-charge disposition.
    this.uncertain(fingerprint, 'PROCESS_INTERRUPTED');
    const row = this.attempt(fingerprint);
    return { state: row.state, reason: row.reason };
  }

  observeRequest(fingerprint, observation) {
    exactKeys(observation, ['role', 'provider', 'id', 'sessionId']);
    need(['parent', 'child'].includes(observation.role), 'INVALID_RECEIPT', 'Unknown observed role.');
    identifier(observation.id, 'INVALID_RECEIPT');
    this.#atomic(() => {
      const row = this.attempt(fingerprint);
      need(['held', 'unknown'].includes(row.state), 'ALREADY_SETTLED', 'Trial was already reconciled.');
      const contract = JSON.parse(row.contract)[observation.role];
      const session = observation.role === 'parent' ? row.parent_id : row.child_id;
      need(session && session === observation.sessionId && contract.route.provider === observation.provider,
        'SESSION_MISMATCH', 'Observed request is outside the original trial.');
      const known = this.#db.prepare('select fingerprint, role from observed_requests where provider=? and request_id=?')
        .get(observation.provider, observation.id);
      if (known) {
        need(known.fingerprint === fingerprint && known.role === observation.role,
          'DUPLICATE_REQUEST', 'Observed request belongs to another trial or role.');
        return;
      }
      need(!this.#db.prepare('select 1 from requests where provider=? and request_id=?')
        .get(observation.provider, observation.id), 'DUPLICATE_REQUEST', 'Observed request was already settled.');
      this.#db.prepare('insert into observed_requests values (?,?,?,?)')
        .run(observation.provider, observation.id, fingerprint, observation.role);
    });
  }

  settle(fingerprint, receipt) {
    exactKeys(receipt, ['fingerprint', 'source', 'evidence', 'final', 'parentId', 'childId',
      'checkedRoles', 'outcome', 'transientNotAccepted', 'requests']);
    need(receipt.fingerprint === fingerprint && receipt.source === 'mock-billing' && receipt.final === true,
      'INVALID_RECEIPT', 'A final, matching offline billing reconciliation is required.');
    identifier(receipt.evidence, 'INVALID_RECEIPT');
    need(Array.isArray(receipt.checkedRoles) && receipt.checkedRoles.length === 2 &&
      receipt.checkedRoles.includes('parent') && receipt.checkedRoles.includes('child'),
      'INVALID_RECEIPT', 'Both sides of the trial must be reconciled.');
    if (Array.isArray(receipt.requests)) {
      need(receipt.requests.length <= 200, 'INVALID_RECEIPT', 'Too many request records; preserve the hold for manual review.');
    }
    const hash = digest(receipt);
    return this.#atomic(() => {
      const row = this.attempt(fingerprint);
      if (row.receipt_hash === hash) return { state: row.state, actualUsd: asUsd(row.actual), idempotent: true };
      need(row.state !== 'held', 'ACTIVE_TRIAL', 'Wait for the trial to finish or record an interrupted process before settlement.');
      need(row.state === 'unknown', 'ALREADY_SETTLED', 'Trial was reconciled with a different receipt.');
      need(receipt.parentId === row.parent_id && (!row.child_id || receipt.childId === row.child_id),
        'SESSION_MISMATCH', 'Receipt is not for the original sessions.');
      if (receipt.childId !== null) {
        identifier(receipt.childId, 'INVALID_RECEIPT');
        need(receipt.childId !== row.parent_id &&
          !this.#db.prepare('select 1 from attempts where (child_id=? or parent_id=?) and fingerprint<>?').get(receipt.childId, receipt.childId, fingerprint),
          'SESSION_MISMATCH', 'Child session is already bound or equals parent.');
      }
      need(Array.isArray(receipt.requests) && typeof receipt.transientNotAccepted === 'boolean' &&
        ['closed', 'not_accepted'].includes(receipt.outcome), 'INVALID_RECEIPT', 'Incomplete settlement.');
      const empty = receipt.outcome === 'not_accepted';
      need(!empty || (receipt.transientNotAccepted && !receipt.requests.length),
        'INVALID_RECEIPT', 'A retry needs confirmed transient rejection of both sides and zero charge.');
      need(empty || !receipt.transientNotAccepted && receipt.requests.length > 0,
        'INVALID_RECEIPT', 'Closed trial needs original billed/zero-rated request receipts.');
      const approved = JSON.parse(row.contract);
      const known = new Map(this.#db.prepare('select provider,request_id,role from observed_requests where fingerprint=?')
        .all(fingerprint).map((x) => [JSON.stringify([x.provider, x.request_id]), x.role]));
      const seen = new Set();
      const counts = { parent: 0, child: 0 };
      const actualRequests = [];
      let violations = false;
      let cost = 0;
      for (const request of receipt.requests) {
        exactKeys(request, ['role', 'id', 'requested', 'returned', 'sessionId', 'tokens', 'amount', 'currency']);
        need(['parent', 'child'].includes(request.role), 'INVALID_RECEIPT', 'Unknown billed role.');
        const expected = approved[request.role];
        const selected = route(request.requested);
        const returned = request.returned === null ? null : route(request.returned);
        need(sameRoute(selected, expected.route), 'ROUTE_MISMATCH', 'Billed request differs from preapproved route.');
        // A missing actual identity leaves the hold unresolved. A known different
        // identity with a matched request is charged and blocks the whole ledger.
        need(returned, 'UNKNOWN_IDENTITY', 'Provider execution identity is unresolved.');
        violations ||= !sameRoute(returned, expected.route);
        const id = identifier(request.id, 'INVALID_RECEIPT');
        const session = request.role === 'parent' ? row.parent_id : receipt.childId;
        need(session && request.sessionId === session, 'SESSION_MISMATCH', 'Request is not associated with the original session.');
        const key = JSON.stringify([selected.provider, id]);
        need(!seen.has(key) &&
          !this.#db.prepare('select 1 from requests where provider=? and request_id=?').get(selected.provider, id),
          'DUPLICATE_REQUEST', 'Provider request is already counted.');
        const owner = this.#db.prepare('select fingerprint from observed_requests where provider=? and request_id=?')
          .get(selected.provider, id);
        need(!owner || (owner.fingerprint === fingerprint && known.get(key) === request.role),
          'DUPLICATE_REQUEST', 'An observed request belongs to another trial or role.');
        seen.add(key);
        exactKeys(request.tokens, BUCKETS, [], 'UNKNOWN_USAGE');
        for (const bucket of BUCKETS) {
          const usage = count(request.tokens[bucket], 1_000_000_000, 'UNKNOWN_USAGE');
          if (usage > expected.caps.tokens[bucket]) violations = true;
        }
        const actual = billedUsd(request.amount, request.currency, { ...expected, fx: BigInt(expected.fx) });
        if (actual > expected.usd / expected.caps.requests) violations = true;
        cost += actual;
        need(Number.isSafeInteger(cost), 'INVALID_RECEIPT', 'Receipt total exceeds exact integer range.');
        counts[request.role]++;
        actualRequests.push([selected.provider, id, fingerprint, request.role, session,
          JSON.stringify(selected), JSON.stringify(returned), JSON.stringify(request.tokens), actual, request.amount, request.currency]);
      }
      need([...known.keys()].every((key) => seen.has(key)), 'INCOMPLETE_RECEIPT', 'Receipt omits an already observed request.');
      violations ||= counts.parent > approved.parent.caps.requests || counts.child > approved.child.caps.requests || cost > row.reserved;
      const state = violations ? 'violation' : empty && row.ordinal === 1 ? 'retryable' : 'settled';
      const insert = this.#db.prepare('insert into requests values (?,?,?,?,?,?,?,?,?,?,?)');
      for (const data of actualRequests) insert.run(...data);
      this.#db.prepare('update attempts set child_id=?,state=?,actual=?,receipt_hash=? where fingerprint=?')
        .run(receipt.childId, state, cost, hash, fingerprint);
      return { state, actualUsd: asUsd(cost), idempotent: false };
    });
  }
}

function storeContract(plan) {
  const text = ({ fx, ...role }) => ({ ...role, fx: String(fx) });
  return { approvalRef: plan.approvalRef, parent: text(plan.parent), child: text(plan.child) };
}
