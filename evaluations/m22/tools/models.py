"""Model metadata and price accounting, independent of provider APIs."""

from decimal import Decimal, InvalidOperation, ROUND_CEILING
from urllib.parse import urlsplit
from datetime import date

from common import inspect_text, opaque, require, safe_id

UNIT = 10 ** 9
MILLION = 10 ** 6
BUCKETS = ("uncached", "cache_read", "cache_write", "output", "reasoning")


def quantity(value, where, *, positive=False, maximum=10 ** 12):
    require(type(value) is int and (1 if positive else 0) <= value <= maximum, f"{where}: invalid quantity")
    return value


def decimal(value, where):
    require(isinstance(value, str) and len(value) <= 32, f"{where}: decimal string required")
    try:
        result = Decimal(value)
    except InvalidOperation:
        require(False, f"{where}: invalid decimal")
    require(result.is_finite() and 0 <= result <= 1_000_000, f"{where}: decimal outside range")
    return result


def currency_units(value, where):
    return int((decimal(value, where) * UNIT).to_integral_value(rounding=ROUND_CEILING))


def readable(value):
    return None if value is None else format(Decimal(value) / UNIT, "f")


def validate_url(link, where):
    require(isinstance(link, str), f"{where}: URL required")
    inspect_text(link)
    parts = urlsplit(link)
    require(parts.scheme == "https" and parts.hostname and parts.username is None
            and parts.password is None and not parts.query and not parts.fragment, f"{where}: use clean HTTPS URL")


def model_rows(value):
    require(isinstance(value, dict) and set(value) == {"models"} and isinstance(value["models"], list)
            and value["models"], "configuration requires a nonempty models array")
    result = {}
    for row in value["models"]:
        require(isinstance(row, dict), "model record must be an object")
        allowed = {"id", "provider", "request_model", "accepted_return_models", "status", "harness_version",
                   "endpoint_type", "endpoint", "context_tokens", "efforts", "effort", "output_tokens",
                   "tools", "vision", "max_requests", "pricing", "capability_source", "temperature"}
        require(set(row) <= allowed, "unrecognized model field or credential; provide a non-secret inventory")
        mid = safe_id(row.get("id"))
        require(mid not in result, "duplicate model profile")
        opaque(row.get("provider"), "provider")
        opaque(row.get("request_model"), "request model")
        aliases = row.get("accepted_return_models", [])
        require(isinstance(aliases, list), "accepted_return_models must be an array")
        for alias in aliases:
            opaque(alias, "return model")
        require(row.get("status") in {"mock", "verified", "pending"}, "invalid model status")
        opaque(row.get("harness_version"), "harness version")
        require(row.get("endpoint_type") in {"mock", "native", "openai-compatible", "anthropic-compatible", "unknown"},
                "unverified endpoint type")
        if row.get("endpoint") is not None:
            validate_url(row["endpoint"], "provider endpoint")
        require(row["status"] != "mock" or row["endpoint_type"] == "mock", "mock cannot target a provider endpoint")
        if row["status"] == "verified":
            require(row["endpoint_type"] not in {"unknown", "mock"} and row.get("capability_source"),
                    "verified model requires capability provenance")
            validate_url(row["capability_source"], "capability source")
        for key in ("context_tokens", "output_tokens", "max_requests"):
            if row.get(key) is not None:
                quantity(row[key], key, positive=True)
        if row.get("context_tokens") and row.get("output_tokens"):
            require(row["context_tokens"] >= row["output_tokens"], "output limit exceeds context")
        for key in ("tools", "vision"):
            require(row.get(key) is None or type(row[key]) is bool, "capability must be true, false or unknown")
        efforts = row.get("efforts")
        if efforts is not None:
            require(isinstance(efforts, list), "efforts must be an array or unknown")
            for item in efforts:
                opaque(item, "effort")
        require(row.get("effort") is None or (efforts is not None and row["effort"] in efforts),
                "selected effort must be verified in the configured list")
        if row.get("temperature") is not None:
            require(decimal(row["temperature"], "temperature") <= 2, "temperature outside range")
        if row.get("pricing") is not None:
            price(row["pricing"])
        result[mid] = row
    return result


def price(record):
    require(isinstance(record, dict) and set(record) == {"currency", "rates", "as_of", "source", "input", "output"},
            "incomplete pricing snapshot")
    cur = opaque(record["currency"], "currency")
    require(len(cur) == 3 and cur.isascii() and cur.isupper() and cur.isalpha(), "use ISO-style currency code")
    date.fromisoformat(record["as_of"])
    if record["source"] != "synthetic-test":
        validate_url(record["source"], "tariff reference")
    require(record["input"] in {"includes_cache", "excludes_cache"}
            and record["output"] in {"includes_reasoning", "excludes_reasoning"}, "unknown billing interpretation")
    require(isinstance(record["rates"], dict) and set(record["rates"]) == set(BUCKETS),
            "supply every rate or leave the entire snapshot unknown")
    return {key: decimal(record["rates"][key], key) for key in BUCKETS}


def reserve(model, task):
    record = model.get("pricing")
    if not record or not all(model.get(k) for k in ("context_tokens", "output_tokens", "max_requests")):
        return None
    if task["requests"] > model["max_requests"] or task["output_cap"] > model["output_tokens"]:
        return None
    if task["input_cap"] + task["output_cap"] > model["context_tokens"]:
        return None
    rates = price(record)
    # Input cap covers all cache buckets; output cap covers visible plus
    # separately billed reasoning, all per provider request.
    input_rate = max(rates[k] for k in ("uncached", "cache_write", "cache_read"))
    output_rate = max(rates["output"], rates["reasoning"])
    worst = task["requests"] * (task["input_cap"] * input_rate + task["output_cap"] * output_rate)
    return int((worst * UNIT / MILLION).to_integral_value(rounding=ROUND_CEILING))


def normalized_usage(raw, billing):
    allowed = {"input", "output", "cache_read", "cache_write", "reasoning"}
    require(raw is None or isinstance(raw, dict) and set(raw) <= allowed, "invalid usage dimensions")
    supplied = raw or {}
    counts = {k: supplied.get(k) for k in allowed}
    for k, value in counts.items():
        if value is not None:
            quantity(value, k)
    total_in = counts["input"]
    visible_out = counts["output"]
    cr, cw, reasoning = (counts[k] for k in ("cache_read", "cache_write", "reasoning"))
    uncached = total_in if billing and billing["input"] == "excludes_cache" else None
    if billing and billing["input"] == "includes_cache" and None not in (total_in, cr, cw):
        uncached = total_in - cr - cw
        require(uncached >= 0, "inclusive input smaller than cache buckets")
    if billing and billing["output"] == "includes_reasoning" and None not in (visible_out, reasoning):
        visible_out -= reasoning
        require(visible_out >= 0, "inclusive output smaller than reasoning")
    elif not billing or billing["output"] == "includes_reasoning":
        visible_out = None
    return counts, dict(uncached=uncached, cache_read=cr, cache_write=cw, output=visible_out, reasoning=reasoning)


def estimate(counts, tariff):
    if tariff is None:
        return None
    rates = price(tariff)
    if any(counts[k] is None and rates[k] != 0 for k in BUCKETS):
        return None
    return int((sum((counts[k] or 0) * rates[k] for k in BUCKETS) * UNIT / MILLION)
               .to_integral_value(rounding=ROUND_CEILING))
