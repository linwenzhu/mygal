"""Shared filesystem, serialization, and disclosure checks."""

import hashlib
import json
import os
from pathlib import Path
import re
import stat
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}\Z")
SECRET = re.compile(
    r"(?i)(?:\b(?:sk|rk|pk|key)-(?:proj-)?[a-z0-9_-]{12,}\b|"
    r"\b(?:gh[pousr]_[a-z0-9]{18,}|eyJ[a-z0-9_.-]{30,}|AKIA[A-Z0-9]{16})\b|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"\bBearer\s+[a-z0-9._+/=-]{8,}|"
    r'''["']?(?:[a-z0-9_]*api[_ -]?key|access[_ -]?token|authorization|password|client[_ -]?secret)["']?\s*[:=]\s*["']?[^\s,"';}]{8,}'''
    r")"
)
ALLOWED_TOOLS = {"read", "list", "search", "write", "edit", "skill"}
TIME_UNKNOWN = "unknown"


class EvalError(ValueError):
    """An operator can fix this input or retry after reconciliation."""


def require(condition, message):
    if not condition:
        raise EvalError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON property")
        result[key] = value
    return result


def loads(value):
    return json.loads(value, object_pairs_hook=unique,
                      parse_constant=lambda _: reject_constant())


def reject_constant():
    raise EvalError("non-finite JSON number")


def data(path):
    return loads(path.read_text(encoding="utf-8"))


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
            + "\n").encode()


def digest(value):
    return hashlib.sha256(value).hexdigest()


def file_hash(path):
    return digest(path.read_bytes())


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def safe_id(value):
    require(isinstance(value, str) and ID.fullmatch(value) and value not in {".", ".."}, "invalid identifier")
    return value


def opaque(value, where):
    require(isinstance(value, str) and 0 < len(value) <= 200
            and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:/@+\-]*", value),
            f"{where}: invalid metadata")
    require(SECRET.search(value) is None, f"{where}: possible credential")
    return value


def inspect_text(value):
    require(SECRET.search(value) is None, "possible credential detected; content quarantined by operator")
    require("\x00" not in value, "binary content in a text field")


def plain_bytes(path, max_bytes=512_000):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= max_bytes, "invalid text file")
    return path.read_bytes()


def plain_text(path, max_bytes=512_000):
    return plain_bytes(path, max_bytes).decode("utf-8")


def locked_path(root, relative):
    require(isinstance(relative, str) and "\\" not in relative and ":" not in relative,
            "invalid relative path")
    parts = relative.split("/")
    require(all(part not in {"", ".", ".."} for part in parts), "invalid relative path")
    target = root
    for part in parts:
        target /= part
        require(not target.is_symlink(), "symlink in sealed input path")
    require(target.resolve().is_relative_to(root.resolve()), "input path escapes package")
    return target


def new_private_dir(path):
    require(not path.is_symlink() and not path.exists(), "use a new output directory")
    require(not any(parent.is_symlink() for parent in path.parents), "symbolic parent is not allowed")
    path.mkdir(mode=0o700, parents=True)
    return path.resolve()


def write_new(path, content, mode=0o600):
    raw = content if isinstance(content, bytes) else canonical(content)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    with os.fdopen(os.open(path, flags, mode), "wb") as stream:
        stream.write(raw)


def private_dir(path):
    require(path.is_dir() and not path.is_symlink(), "expected a private directory")
    if os.name == "posix":
        require(stat.S_IMODE(path.stat().st_mode) & 0o077 == 0, "private directory must be 0700")
    return path.resolve()


def safe_tree(root, limit=100):
    files = {}
    for path in sorted(root.rglob("*")):
        require(not path.is_symlink(), "workspace contains a symbolic link")
        if not path.is_file():
            require(path.is_dir(), "workspace contains a special file")
            continue
        require(len(files) < limit and path.stat().st_size <= 2_000_000, "workspace exceeds audit scope")
        files[path.relative_to(root).as_posix()] = file_hash(path)
    return files
