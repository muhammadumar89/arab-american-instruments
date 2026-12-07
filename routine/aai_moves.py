#!/usr/bin/env python3
"""Net new moves for the aai-site-daily routine (Personal Context Stream, Umar 7 Dec 2026).
The run reads what every CodeNinja agent records in Engram, proposes ONE net new move, and the NEXT run executes it.
Mirror routine/moves.json; Engram aai_moves holds the same rows and is the source of truth.

    python3 aai_moves.py propose '<json>'      {day, episode, move, hypothesis, grounded_in[], why_new, first_step, owner, metric, revert}
                                              sets status proposed, execute_day = next day, judge_day = day + 14; refuses a repeat
    python3 aai_moves.py due [day]            moves to EXECUTE this run (status proposed or running, execute_day <= day) and moves to JUDGE (judge_day <= day)
    python3 aai_moves.py mark <n> <status> '<outcome>' [episode]   status executed|running|won|dropped|blocked
    python3 aai_moves.py list                 every move, newest first (read before proposing: never repeat one)
    python3 aai_moves.py sources              the Engram collections to read (routine/context_sources.json)
"""
import datetime
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
STORE = HERE / "moves.json"
STATUS = ("proposed", "executed", "running", "won", "dropped", "blocked")
NEED = ("day", "move", "hypothesis", "grounded_in", "why_new", "first_step", "owner", "metric")


def load():
    return json.loads(STORE.read_text()) if STORE.exists() else []


def save(d):
    STORE.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")


def words(s):
    return {w for w in "".join(c.lower() if c.isalnum() else " " for c in s).split() if len(w) > 3}


def propose(payload):
    j = json.loads(payload)
    missing = [k for k in NEED if not j.get(k)]
    if missing:
        sys.exit(f"propose: missing {missing}")
    if len(j["grounded_in"]) < 2:
        sys.exit("propose: a net new move joins at least two sources the routine does not own")
    d = load()
    for m in d:
        a, b = words(m["move"]), words(j["move"])
        if a and b and len(a & b) / len(a | b) > 0.6:
            sys.exit(f"propose: repeats move {m['n']} ({m['day']}): {m['move'][:80]}")
    day = datetime.date.fromisoformat(j["day"])
    j.update(n=len(d) + 1, status="proposed", execute_day=str(day + datetime.timedelta(days=1)),
             judge_day=str(day + datetime.timedelta(days=14)), outcome="", executed_in_episode=None)
    d.append(j)
    save(d)
    print(json.dumps(j, indent=1, ensure_ascii=False))


def due(day=None):
    day = day or str(datetime.date.today())
    d = load()
    print(json.dumps({
        "day": day,
        "execute": [m for m in d if m["status"] in ("proposed", "running") and m["execute_day"] <= day],
        "judge": [m for m in d if m["status"] in ("executed", "running") and m["judge_day"] <= day],
    }, indent=1, ensure_ascii=False))


def mark(n, status, outcome, episode=None):
    if status not in STATUS:
        sys.exit(f"mark: status must be one of {STATUS}")
    d = load()
    for m in d:
        if m["n"] == int(n):
            m["status"], m["outcome"] = status, outcome
            if episode:
                m["executed_in_episode"] = int(episode)
            save(d)
            print(json.dumps(m, indent=1, ensure_ascii=False))
            return
    sys.exit(f"mark: no move {n}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "propose":
        propose(a[1])
    elif a[0] == "due":
        due(a[1] if len(a) > 1 else None)
    elif a[0] == "mark":
        mark(a[1], a[2], a[3], a[4] if len(a) > 4 else None)
    elif a[0] == "list":
        print(json.dumps(sorted(load(), key=lambda m: m["day"], reverse=True), indent=1, ensure_ascii=False))
    elif a[0] == "sources":
        print((HERE / "context_sources.json").read_text())
    else:
        sys.exit(__doc__)
