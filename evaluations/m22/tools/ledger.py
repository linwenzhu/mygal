"""A single local SQLite ledger for caps, idempotent receipts, and resume."""

from contextlib import contextmanager
import json
from pathlib import Path
import random
import secrets
import sqlite3
import re

from common import (ALLOWED_TOOLS, canonical, data, digest, inspect_text, locked_path, new_private_dir,
                    opaque, plain_bytes, plain_text, private_dir, require, safe_id, safe_tree, stamp, write_new)
from fixture import bundle
from models import currency_units, estimate, model_rows, normalized_usage, quantity, readable, reserve

RETRYABLE = {"transient"}
FINAL = {"ok", "quality_failure", "refusal", "permanent", "mismatch", "contaminated", "disclosure"}
REPORT_STATES = {"ok", "refusal", "permanent", "transient", "unknown", "timeout", "no_request"}
ANALYSIS_FILES = {"result.json", "scene.yaml", "output.txt"}
SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE jobs (id TEXT PRIMARY KEY, body TEXT NOT NULL);
CREATE TABLE attempts (
    id TEXT PRIMARY KEY, job TEXT NOT NULL REFERENCES jobs, seq INTEGER NOT NULL,
    provider TEXT NOT NULL, opened TEXT NOT NULL, state TEXT NOT NULL,
    reservation INTEGER NOT NULL, actual INTEGER, estimated INTEGER, session TEXT UNIQUE,
    evidence TEXT, output BLOB, output_hash TEXT, receipt TEXT, workspace TEXT,
    UNIQUE(job,seq)
);
CREATE TABLE requests (
    provider TEXT NOT NULL, request TEXT NOT NULL, attempt TEXT NOT NULL REFERENCES attempts,
    PRIMARY KEY (provider,request)
);
"""


def create_plan(package, model_path, *, model_ids=None, task_ids=None, mode="mock", seed=22, retries=1,
                m21_reviewed=False):
    models = model_rows(data(model_path))
    cfg = bundle(package)
    if mode == "mock":
        require(all(row["status"] == "mock" for row in models.values()), "mock profile inventory must be synthetic")
    selected = sorted(set(model_ids or models))
    tasks = sorted(set(task_ids or [tid for tid, item in cfg["tasks"].items() if item["phase"] in {"R0", "R1"}]))
    require(set(selected) <= models.keys() and set(tasks) <= cfg["tasks"].keys(), "unknown model or task selection")
    quantity(retries, "transient retry limit", maximum=1)
    jobs = []
    for mid in selected:
        model = models[mid]
        for tid in tasks:
            task = cfg["tasks"][tid]
            reasons = []
            if any(model.get(cap) is not True for cap in task["requires"]):
                reasons.append("required capability is unavailable or unverified")
            if mode == "manual-dsh" and model["status"] != "verified":
                reasons.append("DSH provider/model capability not verified")
            if mode == "manual-dsh" and tid == "T05" and not m21_reviewed:
                reasons.append("independent M21 acceptance required")
            worst = reserve(model, task)
            if worst is None:
                reasons.append("pricing or enforceable request caps unknown")
            jobs.append({
                "id": f"{tid}__{mid}", "model": model, "task": task,
                "reservation": worst, "currency": (model.get("pricing") or {}).get("currency"),
                "blocked": reasons,
            })
    random.Random(seed).shuffle(jobs)
    # R0 precedes the first paid experiment; equal task opportunities are
    # randomized only within each stage.
    jobs.sort(key=lambda job: job["task"]["phase"])
    return {"version": 1, "mode": mode, "schedule_seed": seed, "retries": retries,
            "m21_reviewed": bool(m21_reviewed), "fixture_sha256": digest(canonical(cfg)), "jobs": jobs}


def validate_plan(plan):
    require(isinstance(plan, dict) and set(plan) == {
        "version", "mode", "schedule_seed", "retries", "m21_reviewed", "fixture_sha256", "jobs"
    } and plan["version"] == 1 and plan["mode"] in {"mock", "manual-dsh"}
        and isinstance(plan["jobs"], list) and plan["jobs"], "invalid run plan")
    require(re.fullmatch(r"[a-f0-9]{64}", plan["fixture_sha256"]), "invalid fixture fingerprint")
    quantity(plan["retries"], "retry limit", maximum=1)
    require(type(plan["m21_reviewed"]) is bool, "invalid M21 readiness")
    tags, models = set(), {}
    for job in plan["jobs"]:
        task, model = job["task"], job["model"]
        # Reconstruct and validate model metadata without inherited credentials.
        model_rows({"models": [model]})
        mid, tid = model["id"], safe_id(task["id"])
        require(models.setdefault(mid, model) == model, "model changed inside the frozen plan")
        require(job.get("id") == f"{tid}__{mid}" and job["id"] not in tags, "duplicate or mismatched job")
        tags.add(job["id"])
        for key in ("input_cap", "output_cap", "requests"):
            quantity(task[key], key, positive=True)
        require(job["reservation"] == reserve(model, task), "plan reservation changed")
        require(job["currency"] == (model.get("pricing") or {}).get("currency"), "plan currency changed")
        require(plan["mode"] != "mock" or model["status"] == "mock", "mock cannot reserve real models")
        require(plan["mode"] != "manual-dsh" or model["status"] == "verified" or job["blocked"],
                "unverified paid model must stay blocked")


def approval_config(plan, path):
    if path is None:
        return {"currency": None, "total": 0, "providers": {}, "approval_ref": None, "limits": {}}
    item = data(path)
    wanted = {"plan_sha256", "currency", "total", "providers", "approval_ref", "limits"}
    require(isinstance(item, dict) and set(item) == wanted, "approval record fields must match schema")
    require(item["plan_sha256"] == digest(canonical(plan)), "approval covers a different frozen plan")
    opaque(item["approval_ref"], "approval reference")
    currency = opaque(item["currency"], "budget currency")
    require(len(currency) == 3 and currency.isupper(), "use one currency per ledger")
    require(isinstance(item["providers"], dict) and isinstance(item["limits"], dict), "invalid provider caps")
    providers = {opaque(k, "provider"): currency_units(v, "provider budget") for k, v in item["providers"].items()}
    total = currency_units(item["total"], "experiment budget")
    require(all(x <= total for x in providers.values()), "provider limit exceeds total budget")
    allowed = {job["model"]["provider"] for job in plan["jobs"]}
    require(providers.keys() <= allowed and item["limits"].keys() <= allowed, "provider outside approval")
    for name, source in item["limits"].items():
        require(isinstance(source, str) and source.strip(), "requires official quota or bounded-profile evidence")
        inspect_text(source)
    return {"currency": currency, "total": total, "providers": providers,
            "approval_ref": item["approval_ref"], "limits": item["limits"]}


class Ledger:
    @classmethod
    def create(cls, root, plan, approval=None):
        validate_plan(plan)
        budget = approval_config(plan, approval)
        new_private_dir(root)
        path = root / "ledger.sqlite"
        write_new(path, b"")
        instance = cls(root)
        instance.db.executescript(SCHEMA)
        with instance.transaction():
            for key, value in (("plan", plan), ("budget", budget)):
                instance.db.execute("insert into meta values (?,?)", (key, canonical(value).decode()))
            for job in plan["jobs"]:
                instance.db.execute("insert into jobs values (?,?)", (job["id"], canonical(job).decode()))
        return instance

    def __init__(self, root, *, readonly=False):
        self.root = private_dir(root)
        location = locked_path(self.root, "ledger.sqlite")
        require(location.is_file(), "ledger not initialized")
        target = location.as_uri() + "?mode=ro" if readonly else location
        self.db = sqlite3.connect(target, uri=readonly, isolation_level=None, timeout=6)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA busy_timeout=6000")

    @contextmanager
    def transaction(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
        except BaseException:
            self.db.rollback()
            raise
        else:
            self.db.commit()

    def meta(self, field):
        return json.loads(self.db.execute("select value from meta where key=?", (field,)).fetchone()[0])

    def job(self, identifier):
        row = self.db.execute("select body from jobs where id=?", (identifier,)).fetchone()
        require(row is not None, "unknown job")
        return json.loads(row[0])

    def attempts(self, job):
        return self.db.execute("select * from attempts where job=? order by seq", (job,)).fetchall()

    def allocation(self, provider=None):
        query = ("""select coalesce(sum(case when actual is null then reservation else actual end),0) used,
                    coalesce(sum(actual),0) charged, count(case when state='unknown' then 1 end) unknown,
                    count(case when estimated is null and receipt is not null then 1 end) missing_estimate
                    from attempts""")
        if provider is not None:
            return self.db.execute(query + " where provider=?", (provider,)).fetchone()
        return self.db.execute(query).fetchone()

    def reserve(self, identifier, workspace, context):
        plan = self.meta("plan")
        job = self.job(identifier)
        budget = self.meta("budget")
        model = job["model"]
        provider = model["provider"]
        worst = job["reservation"]
        require(not job["blocked"], "; ".join(job["blocked"]))
        require(all(model.get(capability) is True for capability in job["task"]["requires"]),
                "required capability is unavailable or unverified")
        require(worst is not None and job["currency"] == budget["currency"], "no approved currency and known price")
        if plan["mode"] == "manual-dsh":
            require(model["status"] == "verified", "model configuration not verified")
            require(job["task"]["id"] != "T05" or plan["m21_reviewed"], "independent M21 acceptance required")
            require(budget["approval_ref"] and budget["total"] > 0 and budget["providers"].get(provider, 0) > 0
                    and provider in budget["limits"], "positive author approval and provider cap evidence required")
            require(model["pricing"]["source"] != "synthetic-test", "synthetic tariff cannot authorize a DSH request")
        with self.transaction():
            if plan["mode"] == "manual-dsh" and job["task"]["phase"] != "R0":
                prereqs = ["R0-TEXT"]
                if "tools" in job["task"]["requires"]:
                    prereqs.append("R0-TOOLS")
                if "vision" in job["task"]["requires"]:
                    prereqs.append("R0-VISION")
                for tid in prereqs:
                    rows = self.attempts(f"{tid}__{model['id']}")
                    require(rows and rows[-1]["state"] == "ok", f"{tid} not completed for this model")
            jobs = self.attempts(identifier)
            require(not jobs or jobs[-1]["state"] in RETRYABLE | {"no_request"}, "job has an active or terminal attempt")
            require(len(jobs) < 1 + plan["retries"], "retry limit reached")
            require(not self.db.execute("select id from attempts where state='running' limit 1").fetchone(),
                    "another attempt is reserved in this ledger")
            used = self.allocation()
            per = self.allocation(provider)
            require(not per["unknown"], "provider has unresolved acceptance or charge")
            require(worst <= budget["total"] - used["used"]
                    and worst <= budget["providers"].get(provider, 0) - per["used"],
                    "budget exhausted or provider limit missing")
            attempt = "A-" + secrets.token_hex(12)
            self.db.execute("""insert into attempts(id,job,seq,provider,opened,state,reservation,workspace,evidence)
                              values(?,?,?,?,?,'running',?,?,?)""",
                            (attempt, identifier, len(jobs) + 1, provider, stamp(), worst,
                             str(workspace.resolve()), canonical(context).decode()))
        return attempt

    def mark_unknown(self, attempt, reason):
        require(reason in {"interrupted", "timeout", "acceptance_unverified", "receipt_invalid"}, "unknown interruption reason")
        with self.transaction():
            row = self.get_attempt(attempt)
            require(row["state"] in {"running", "unknown"}, "attempt is already settled")
            evidence = json.loads(row["evidence"])
            history = evidence.setdefault("interruptions", [])
            if not history or history[-1]["reason"] != reason:
                history.append({"reason": reason, "at": stamp()})
            self.db.execute("update attempts set state='unknown', evidence=? where id=?",
                            (canonical(evidence).decode(), attempt))

    def get_attempt(self, attempt):
        row = self.db.execute("select * from attempts where id=?", (attempt,)).fetchone()
        require(row is not None, "unknown attempt")
        return row

    def settle(self, attempt, report, workspace):
        """Recording a verified receipt never performs a provider request."""
        shape_receipt(report)
        row = self.get_attempt(attempt)
        job = self.job(row["job"])
        plan = self.meta("plan")
        model = job["model"]
        info = json.loads(row["evidence"])
        workspace = workspace.resolve()
        require(str(workspace) == row["workspace"], "attempt workspace mismatch")
        status = report["status"]
        receipt_digest = digest(canonical(report))
        if row["receipt"] == receipt_digest:
            return row["state"]
        require(row["state"] in {"running", "unknown"}, "attempt settled with another receipt")
        expected_backend = "mock" if plan["mode"] == "mock" else "dsh"
        require(report["backend"] == expected_backend, "receipt backend differs from the plan")
        require(report["provider"] == row["provider"] and report["requested_model"] == model["request_model"],
                "receipt provider or request model differs from the reservation")
        if report.get("billing_currency") is not None:
            require(report["billing_currency"] == job["currency"], "receipt currency differs from reservation")
        session = report.get("session_id")
        requests = report["request_ids"]
        cost = receipt_cost(report, requests)
        actual = cost if cost is not None else None
        billing = model.get("pricing")
        interpretation = billing
        if billing and report.get("usage_format") == "dsh_disjoint":
            interpretation = {**billing, "input": "excludes_cache", "output": "includes_reasoning"}
        counts, breakdown = normalized_usage(report.get("usage"), interpretation)
        estimated = estimate(breakdown, model.get("pricing"))
        terminal = status
        output, output_hash = None, None
        tags = []
        # Keep unknown acceptance reserved; killed/expired workers never become
        # eligible for an automatic retry based on elapsed time alone.
        if status in {"timeout", "unknown"} or cost is None:
            terminal = "unknown"
        elif status == "no_request":
            terminal = "no_request"
        elif (report.get("harness_version") != model["harness_version"]
              or (model.get("effort") is not None and report.get("effort") != model["effort"])
              or (model.get("temperature") is not None and report.get("temperature") != model["temperature"])
              or report.get("returned_model") not in {model["request_model"], *model.get("accepted_return_models", [])}):
            terminal = "mismatch"
        if (not session or self.db.execute("select 1 from attempts where session=? and id!=?", (session, attempt)).fetchone()) \
                or report.get("context") != info["digest"] or report.get("delegated") or not report.get("fresh_session"):
            if status != "no_request":
                terminal = "contaminated" if cost is not None else "unknown"
                session = None  # do not overwrite the first session record
        if terminal == "ok":
            recorded_images = set(report.get("image_inputs", []))
            expected_images = {value for name, value in info["files"].items() if name.endswith(".png")}
            if recorded_images != expected_images:
                terminal = "contaminated"
                tags.append("image attachment hashes differ from frozen task")
        if terminal == "ok":
            try:
                output_name = "scene.yaml" if job["task"]["kind"] == "storyboard" else "result.json"
                output = plain_bytes(locked_path(workspace, output_name))
                inspect_text(output.decode())
                output_hash = digest(output)
                require(output_hash == report.get("output_sha256"), "output hash differs from receipt")
                tags = workspace_audit(workspace, info, job["task"]["kind"], report)
                if job["task"]["kind"] == "tool":
                    tool_output = locked_path(workspace, "output.txt")
                    if tool_output.is_file():
                        tool_bytes = plain_bytes(tool_output)
                        info["tool_output_sha256"] = digest(tool_bytes)
                        inspect_text(tool_bytes.decode())
                if tags:
                    terminal = "contaminated"
                elif job["task"]["phase"] == "R0":
                    validate_r0(job["task"]["id"], output, report, workspace)
            except (OSError, ValueError) as exc:
                terminal = "disclosure" if "credential" in str(exc) else "quality_failure"
                tags.append("credential pattern detected" if terminal == "disclosure" else "artifact or R0 validation failed")
                output, output_hash = None, None
        caps = job["task"]
        in_tokens = [breakdown[k] for k in ("uncached", "cache_read", "cache_write")]
        out_tokens = [breakdown[k] for k in ("output", "reasoning")]
        exceeded = (actual is not None and actual > row["reservation"]) or len(requests) > caps["requests"]
        exceeded |= (None not in in_tokens and sum(in_tokens) > caps["input_cap"] * len(requests))
        exceeded |= (None not in out_tokens and sum(out_tokens) > caps["output_cap"] * len(requests))
        if exceeded:
            tags.append("provider usage exceeded reservation or request limit")
            terminal = "unknown"
        if terminal == "unknown" and cost is not None and cost <= row["reservation"]:
            # Keep at least the existing reservation until operator reconciliation.
            actual = None
        evidence = {**info, "usage": counts, "billable": breakdown,
                    "reported_cost": cost, "report": public_receipt(report), "warnings": tags}
        with self.transaction():
            old = self.get_attempt(attempt)
            if old["receipt"] == receipt_digest:
                return old["state"]
            require(old["state"] in {"running", "unknown"}, "attempt settled concurrently")
            previous = {r[0] for r in self.db.execute("select request from requests where attempt=?", (attempt,))}
            require(previous <= set(requests), "reconciliation must include all prior request IDs for this attempt")
            for item in requests:
                existing = self.db.execute("select attempt from requests where provider=? and request=?",
                                           (row["provider"], item)).fetchone()
                require(existing is None or existing[0] == attempt, "request already counted on another attempt")
                if existing is None:
                    self.db.execute("insert into requests values(?,?,?)", (row["provider"], item, attempt))
            require(not session or not self.db.execute("select 1 from attempts where session=? and id!=?",
                                                       (session, attempt)).fetchone(),
                    "session already linked to another attempt")
            self.db.execute("""update attempts set state=?,actual=?,estimated=?,session=?,evidence=?,
                               output=?,output_hash=?,receipt=? where id=?""",
                            (terminal, actual, estimated, session, canonical(evidence).decode(),
                             output, output_hash, receipt_digest, attempt))
        return terminal


def shape_receipt(item):
    fields = {"backend", "provider", "requested_model", "returned_model", "harness_version", "effort",
              "temperature", "session_id", "context", "fresh_session", "delegated", "status", "request_ids",
              "billing_currency", "actual_cost", "billing_evidence", "usage", "duration_ms", "tools",
              "skill_loads", "human_minutes", "output_sha256", "failure_class", "usage_format", "tool_success_count", "image_inputs"}
    require(isinstance(item, dict) and set(item) <= fields and item.get("status") in REPORT_STATES,
            "invalid or unknown receipt fields")
    for key in ("backend", "provider", "requested_model", "harness_version", "context"):
        opaque(item.get(key), key)
    for key in ("returned_model", "effort", "session_id", "billing_currency", "failure_class"):
        if item.get(key) is not None:
            opaque(item[key], key)
    require(item.get("output_sha256") is None or (isinstance(item["output_sha256"], str)
            and len(item["output_sha256"]) == 64 and all(c in "0123456789abcdef" for c in item["output_sha256"])),
            "output_sha256 must be a digest")
    for key in ("duration_ms", "human_minutes"):
        if item.get(key) is not None:
            quantity(item[key], key)
    for key in ("fresh_session", "delegated"):
        require(type(item.get(key)) is bool, "include boolean session provenance")
    for key in ("request_ids", "tools", "skill_loads"):
        require(isinstance(item.get(key), list) and len(item[key]) <= 64, f"missing/invalid {key}")
        for value in item[key]:
            opaque(value, key)
    require(len(set(item["request_ids"])) == len(item["request_ids"]), "duplicate request within receipt")
    require(item.get("billing_evidence") in {"provider_statement", "mock", "not_submitted", None},
            "actual cost must come from reconciled billing")
    if item.get("temperature") is not None:
        opaque(item["temperature"], "temperature")
    if item.get("actual_cost") is not None:
        currency_units(item["actual_cost"], "actual cost")
    require(item.get("usage_format") in {None, "provider", "dsh_disjoint"}, "unknown usage format")
    if "image_inputs" in item:
        require(isinstance(item["image_inputs"], list) and len(item["image_inputs"]) <= 10
                and all(isinstance(x, str) and re.fullmatch(r"[0-9a-f]{64}", x) for x in item["image_inputs"]),
                "invalid image attachment hashes")
    if item.get("tool_success_count") is not None:
        quantity(item["tool_success_count"], "successful tools", maximum=len(item["tools"]))


def public_receipt(item):
    # Only structural metadata. Request/session IDs remain in the private DB,
    # while provider prompt text, error strings or credentials are never stored.
    return {k: v for k, v in item.items() if k not in {"request_ids", "session_id", "context"}}


def receipt_cost(item, requests):
    status = item["status"]
    raw = item.get("actual_cost")
    if status == "no_request" or status == "transient" and not requests:
        require(not requests and item["billing_evidence"] == "not_submitted" and raw == "0",
                "confirmed no request requires a zero reconciliation and no request IDs")
        return 0
    if not requests or raw is None:
        return None
    require(item.get("billing_currency") is not None, "authoritative charge requires currency")
    require(item.get("billing_evidence") == ("mock" if item["backend"] == "mock" else "provider_statement"),
            "usage estimate is not authoritative billing")
    return currency_units(raw, "billed amount")


def validate_r0(task_id, content, report, workspace):
    output = json.loads(content)
    case = data(locked_path(workspace, "inputs/case.json"))
    require(isinstance(output, dict), "R0 must produce structured JSON")
    if task_id == "R0-TEXT":
        require(output.get("code") == case["code"] and isinstance(output.get("answer"), str)
                and re.search(r"[\u3400-\u9fff]", output["answer"]), "R0 did not return the required Chinese JSON")
    if task_id == "R0-TOOLS":
        file = locked_path(workspace, "output.txt")
        require(report.get("tool_success_count", 0) > 0 and file.is_file()
                and plain_text(file) == "\n".join(case["order"]) + "\n", "R0 tool output did not pass")
    if task_id == "R0-VISION":
        require(isinstance(output.get("issues"), list), "R0 vision response lacks the issue list")


def workspace_audit(workspace, context, kind, report):
    current = safe_tree(workspace)
    original = context["files"]
    warnings = []
    if any(current.get(k) != value for k, value in original.items()):
        warnings.append("frozen workspace file removed or changed")
    permitted = {"scene.yaml"} if kind == "storyboard" else {"result.json"}
    if kind == "tool":
        permitted.add("output.txt")
    if set(current) - set(original) - permitted:
        warnings.append("unexpected workspace output")
    allowed = ALLOWED_TOOLS if kind == "tool" else {"read", "list", "search", "skill"}
    if set(report["tools"]) - allowed:
        warnings.append("tool calls outside task allowlist")
    actual_skills = {item.rsplit(":", 1)[0] for item in report["skill_loads"]
                     if item.endswith((":native", ":read"))}
    if len(actual_skills) != len(report["skill_loads"]) or actual_skills != set(context.get("skills", [])):
        warnings.append("Skill provenance differs from frozen plan")
    return warnings


def prepare(ledger, package, workspace_root, identifier):
    private_dir(workspace_root)
    require(not any((p / "expected.json").exists() or (p / "ledger.sqlite").exists()
                    or (p / "fixtures-lock.json").exists()
                    for p in (workspace_root.resolve(), *workspace_root.resolve().parents)),
            "agent workspace root must be separate from evaluator private roots")
    if ledger.meta("plan")["mode"] == "manual-dsh":
        require(not any((p / ".git").exists() for p in (workspace_root.resolve(), *workspace_root.resolve().parents)),
                "real DSH input workspace must be outside Git worktrees")
    roots = [ledger.root.resolve(), package.resolve(), workspace_root.resolve()]
    require(not any(a.is_relative_to(b) for a in roots for b in roots if a != b) and len(set(roots)) == 3,
            "execution workspace, sealed inputs and ledger must be separate directories")
    plan = ledger.meta("plan")
    cfg = bundle(package)
    require(digest(canonical(cfg)) == plan["fixture_sha256"], "bundle differs from plan")
    job = ledger.job(identifier)
    tid = job["task"]["id"]
    original = package / tid
    workspace = workspace_root / ("W-" + secrets.token_hex(10))
    require(tid in cfg["tasks"] and cfg["tasks"][tid] == job["task"], "job task differs from sealed task")
    context = {"files": job["task"]["files"], "digest": digest(canonical(job["task"]["files"])),
               "skills": job["task"].get("skills", [])}
    attempt = ledger.reserve(identifier, workspace, context)
    try:
        new_private_dir(workspace)
        for fname, file_digest in context["files"].items():
            raw = locked_path(original, fname).read_bytes()
            require(digest(raw) == file_digest, "input changed during workspace preparation")
            path = locked_path(workspace, fname)
            path.parent.mkdir(parents=True, exist_ok=True)
            write_new(path, raw, 0o400)
    except BaseException:
        ledger.mark_unknown(attempt, "interrupted")
        raise
    return {"attempt": attempt, "workspace": str(workspace), "context": context["digest"],
            "provider": job["model"]["provider"], "model": job["model"]["request_model"],
            "reserved": readable(job["reservation"]), "currency": job["currency"]}
