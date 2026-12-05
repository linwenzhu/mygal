"""Offline two-arm replay. Private historical input is optional and used only here."""
import argparse
from copy import deepcopy
from pathlib import Path
import sys

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from m25 import (CHAINS, REPO, adjudicate, confirm_facts, ingest, init, packet, read_json,
                 record, setup_workspace, validate_board)
from freeze import REFERENCE, digest, git_blob, immutable_file, put
from story_gate import dump, lines, load


def control_fixture(board, shared):
    for shot in board["shots"]:
        for idx, event in enumerate(shot["events"]):
            if event.get("line_id") == shared:
                shot["events"].insert(idx + 1, {"type": "narration", "line_id": "SC001_R001"})
                return board
    raise ValueError("fixture anchor missing")


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--root", type=Path, required=True)
    args.add_argument("--oh", type=Path, required=True)
    args.add_argument("--sdk", type=Path, required=True)
    args.add_argument("--historical-board", type=Path)
    a = args.parse_args()
    root = init(a.root, "read", control_seed=200)
    vault = root / "vault"
    truth = read_json(vault / "truth.json")
    base = load((vault / "original-baseline.yaml").read_bytes())
    flawed = load((vault / "common-draft.yaml").read_bytes())
    public = git_blob(REPO, "dsh", REFERENCE)
    raw_historical = immutable_file(a.historical_board) if a.historical_board else None
    inputs = root / "offline-controls"
    inputs.mkdir(mode=0o700)
    read_locks = []
    for chain in CHAINS:
        directory = inputs / chain
        directory.mkdir(mode=0o700)
        stage = setup_workspace(root, chain, "review", a.oh)
        read_locks.append(read_json(stage / "input-lock.json")["sha256"])
        chosen = list(truth["known"].items())
        if chain == "M":
            chosen = chosen[:-1]
        review, decisions = [], {}
        for tid, row in chosen:
            rid = "R" + tid[1:]
            review.append(dict(id=rid, kind="objective", severity=row["severity"], line_id=row["line_id"],
                               quote=row["defect"], conflict="离线模拟矛盾", suggestion="恢复共同事实"))
            decisions[rid] = dict(verdict="known", truth_id=tid, notes="离线对照已验证位置")
        if chain == "M":
            control = truth["controls"][0]
            review.append(dict(id="FP1", kind="objective", severity="minor", line_id=control,
                               quote=lines(flawed)[control]["text"], conflict="合成误报", suggestion="保留"))
            decisions["FP1"] = dict(verdict="false", notes="正常对照")
        for name, value in (("review.json", review), ("decisions.json", decisions)):
            record(directory / name, value)
        assert ingest(root, chain, "review", directory / "review.json")["status"] == "accepted"
        metrics = adjudicate(root, chain, directory / "decisions.json")
        assert (metrics["tp"], metrics["fp"], metrics["fn"]) == ((4, 0, 0) if chain == "S" else (3, 1, 1))

        setup_workspace(root, chain, "revision", a.oh)
        revised = deepcopy(flawed if chain == "M" else base)
        for _, row in chosen:
            lines(revised)[row["line_id"]]["text"] = row["original"]
        shared_id = chosen[0][1]["line_id"]
        if chain == "S":
            segment = next(seg["lines"] for seg in revised["segments"]
                           if any(x["line_id"] == shared_id for x in seg["lines"]))
            index = next(i for i, x in enumerate(segment) if x["line_id"] == shared_id)
            segment.insert(index + 1, {"line_id": "SC001_R001", "type": "narration", "text": "我没有再问。"})
        out = directory / "revised.yaml"
        put(out, dump(revised))
        result = ingest(root, chain, "revision", out)
        assert result["status"] == "accepted", result
        assert result["strict_count"] == (49 if chain == "S" else 48)
        misses = [defect for defect in truth["known"].values() if defect["line_id"] not in
                  {item["line_id"] for _, item in chosen}]
        # The M fixture intentionally leaves a known error open to exercise
        # the exploratory partial-review path. Never count it as fact approval.
        record(directory / "fact-check.json", dict(
            status="partial" if misses else "confirmed", evidence="离线对照逐条核对",
            issues=[dict(line_id=item["line_id"], status="open", notes="合成漏报保留") for item in misses]))
        confirm_facts(root, chain, directory / "fact-check.json")

        setup_workspace(root, chain, "board", a.oh)
        if chain == "M":
            board = raw_historical or public
        else:
            board = dump(control_fixture(yaml.safe_load(public), shared_id))
        put(directory / "draft.yaml", board)
        assert ingest(root, chain, "board", directory / "draft.yaml")["status"] == "accepted"
    assert read_locks[0] == read_locks[1]
    results = {chain: validate_board(root, chain, a.sdk.resolve(), allow_repair=True) for chain in CHAINS}
    summary = {"engine_results": results, "historical_control": raw_historical is not None,
               "review_input_sha256": read_locks[0], "model_requests": 0, "author": packet(root, a.sdk.resolve())}
    record(vault / "offline-results.json", summary)
    print(summary)
    assert all(row["playable_attempt"] for row in results.values()), summary
    assert raw_historical is None or (results["M"]["original"] == "blocked" and
                                      results["M"]["repair_operations"] == 1 and
                                      results["M"]["repaired"] == "playable"), summary


if __name__ == "__main__":
    main()
