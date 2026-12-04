"""Shared YAML, path and identifier checks for S0 data files."""

import argparse
import re
from pathlib import Path, PurePosixPath

import yaml


class DataError(ValueError):
    """A project data error with the affected path or ID."""


class Loader(yaml.SafeLoader):
    pass


def unique_mapping(loader, node):
    loader.flatten_mapping(node)
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if not isinstance(key, str) or key in result:
            raise DataError(f"Invalid or duplicate YAML key {key!r} at {key_node.start_mark}")
        result[key] = loader.construct_object(value_node)
    return result


Loader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def demand(condition, message):
    if not condition:
        raise DataError(message)


def read_yaml(path):
    try:
        data = yaml.load(path.read_text(encoding="utf-8"), Loader=Loader)
    except (OSError, yaml.YAMLError, UnicodeError) as exc:
        raise DataError(f"{path}: {exc}") from exc
    demand(isinstance(data, dict), f"{path}: expected a YAML mapping")
    return data


def index(records, key, where):
    demand(isinstance(records, list), f"{where}: expected a list")
    result = {}
    for item in records:
        demand(isinstance(item, dict), f"{where}: expected mapping entries")
        value = item.get(key)
        demand(isinstance(value, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", value),
               f"{where}: invalid {key} {value!r}")
        demand(value not in result, f"{where}: duplicate {key} {value}")
        result[value] = item
    return result


def project_path(root, name, *, must_exist=True):
    demand(isinstance(name, str) and bool(name) and "\\" not in name and ":" not in name,
           f"invalid relative path: {name!r}")
    path = PurePosixPath(name)
    demand(not path.is_absolute() and all(part not in {"", ".", ".."} for part in name.split("/")),
           f"invalid relative path: {name!r}")
    candidate = root / path
    demand(candidate.resolve().is_relative_to(root.resolve()), f"path escapes project: {name}")
    if must_exist:
        demand(candidate.is_file(), f"file missing: {name}")
    return candidate


def read_registry(root):
    return index(read_yaml(root / "story/characters.yaml").get("characters"), "id", "characters")


def cli(check, summary, *, add_arguments=None):
    parser = argparse.ArgumentParser(description=summary)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    if add_arguments is not None:
        add_arguments(parser)
    args = parser.parse_args()
    options = {} if add_arguments is None else {key: value for key, value in vars(args).items() if key != "root"}
    try:
        count = check(args.root.resolve(), **options)
    except DataError as exc:
        parser.exit(1, f"{exc}\n")
    print(f"{summary}: {count} verified")
