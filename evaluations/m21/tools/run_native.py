"""Run native M21 replays with one physical game/save tree per anonymous ID."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess

IGNORE = shutil.ignore_patterns("saves", "cache", "*.rpyc", "*.rpyc.tmp")


def run(sdk, project, directory, name, action, *, motion=False):
    env = dict(os.environ, RENPY_PATH_TO_SAVES=str(directory / "saves"),
               MYGAL_EVIDENCE=str(directory / "frames"), MYGAL_MOTION_CONTROL=str(int(motion)))
    with (directory / f"{name}.log").open("x", encoding="utf-8") as trace:
        code = subprocess.run([sdk, project, *action], stdout=trace, stderr=subprocess.STDOUT,
                              env=env, check=False).returncode
    if code:
        raise RuntimeError(f"{name}: SDK returned {code}. Read {directory / (name + '.log')}")
    print(f"{directory.name}/{name}: passed", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, required=True, help="Path to SDK renpy.sh")
    parser.add_argument("--project", type=Path, required=True, help="Build made with --native-tests")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--variants", type=int, default=1)
    parser.add_argument("--control", action="store_true", help="Run the two synthetic STG001 suites")
    args = parser.parse_args()
    project = args.project.resolve()
    out = args.out.resolve()
    sdk = args.sdk.resolve()
    if not sdk.is_file() or not (project / "game/tests.rpy").is_file():
        parser.error("missing SDK or native-test project")
    if project.is_relative_to(out) or out.is_relative_to(project):
        parser.error("output must be separate from the input game")
    if args.control and args.variants != 1 or not 1 <= args.variants <= 16:
        parser.error("invalid variant count")
    out.mkdir(parents=True)
    if args.control:
        game = out / "project"
        shutil.copytree(project, game, ignore=IGNORE)
        run(sdk, game, out, "lint", ["lint"])
        run(sdk, game, out, "control-paths", ["test", "m21"])
        run(sdk, game, out, "control-auto", ["test", "auto_control"])
        run(sdk, game, out, "control-motion", ["test", "motion"], motion=True)
    else:
        failures = []
        for slot in range(1, args.variants + 1):
            directory = out / f"v{slot}"
            game = directory / "project"
            shutil.copytree(project, game, ignore=IGNORE)
            for test in ("lint", "path1", "path2", "save", "load", "preferences_rollback"):
                action = ["lint"] if test == "lint" else ["test", f"m21.v{slot}_{test}"]
                try:
                    run(sdk, game, directory, test, action)
                except RuntimeError as error:
                    failures.append(str(error))
        if failures:
            raise RuntimeError("\n".join(failures))


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError) as exc:
        raise SystemExit(f"M21 native: {exc}") from None
