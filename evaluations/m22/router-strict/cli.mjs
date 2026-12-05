/** Local preflight and offline ledger operations. No command starts a model. */
import { readFileSync } from 'node:fs';
import { GuardError, exactKeys, identifier, need, offline } from './contract.mjs';
import { Ledger } from './ledger.mjs';
import { inspect } from './router.mjs';

function read(path) {
  need(path, 'INVALID_INPUT', 'Missing input file.');
  return JSON.parse(readFileSync(path, 'utf8'));
}

function withLedger(path, action) {
  const ledger = new Ledger(path);
  try { return action(ledger); } finally { ledger.close(); }
}

try {
  offline();
  const [operation, first, second, third, ...extra] = process.argv.slice(2);
  need(extra.length === 0, 'INVALID_INPUT', 'Too many arguments.');
  let output;
  if (operation === 'preflight' && first && second && !third) {
    output = { ...inspect(read(first), read(second)), execution: 'offline-preflight-only', paid: 'blocked' };
  } else if (operation === 'status' && first && !second) {
    output = withLedger(first, (ledger) => ({ ...ledger.summary(), pending: ledger.pending() }));
  } else if (operation === 'attempt' && first && second && !third) {
    output = withLedger(first, (ledger) => {
      const fingerprint = identifier(second);
      return { ...ledger.attempt(fingerprint), requests: ledger.requests(fingerprint) };
    });
  } else if (operation === 'recover' && first && second && third === 'confirm-stopped') {
    output = withLedger(first, (ledger) => ledger.recover(identifier(second)));
  } else if (operation === 'settle' && first && second && !third) {
    const receipt = read(second);
    output = withLedger(first, (ledger) => ledger.settle(identifier(receipt.fingerprint), receipt));
  } else if (operation === 'observe' && first && second && third) {
    output = withLedger(first, (ledger) => {
      ledger.observeRequest(identifier(second), read(third));
      return { state: 'recorded' };
    });
  } else {
    throw new GuardError('INVALID_INPUT', 'Use preflight config.json trial.json, status ledger, attempt ledger fingerprint, recover ledger fingerprint confirm-stopped, settle ledger receipt.json, or observe ledger fingerprint observation.json.');
  }
  console.log(JSON.stringify(output, null, 2));
} catch (error) {
  console.error(JSON.stringify({ code: error instanceof GuardError ? error.code : 'INPUT_OR_FS_ERROR',
    message: error instanceof GuardError ? error.message : 'Check local file format and permissions.' }));
  process.exitCode = 1;
}
