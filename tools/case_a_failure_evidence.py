"""Read-only Case A thermal failure evidence; no solver or physical verdict."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re

NUM = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
PREFIX = re.compile(r"^\s*\[(?:(?:\d+,)|(?:rank\s+))?(\d+)\](?:<(?:stdout|stderr)>:)?\s*", re.I)
TIME = re.compile(r"^\s*Time\s*=\s*("+NUM+r")\s*s?\s*$")
DT = re.compile(r"\bdeltaT\s*=\s*("+NUM+r")(?![\w.])")
CO = re.compile(r"Courant Number.*?max:\s*("+NUM+r")(?![\w.])")
NEG = re.compile(r"Negative initial temperature T0:\s*("+NUM+r")(?![\w.])")
KEYS = ("time_s", "deltaT_s", "max_Courant")

def blank():
    return dict.fromkeys(KEYS)

def parse_lines(lines):
    states, origins, timelines = {}, {}, {}
    fatal, negative, invalid = [], [], []
    tagged = False
    for number, raw in enumerate(lines, 1):
        m = PREFIX.match(raw)
        rank = int(m[1]) if m else None
        tagged |= m is not None
        line = raw[m.end():] if m else raw
        state = states.setdefault(rank, blank())
        origin = origins.setdefault(rank, dict.fromkeys(KEYS))
        for key, pattern in zip(KEYS, (TIME, DT, CO)):
            found = pattern.search(line)
            if found:
                value = float(found[1])
                if not math.isfinite(value) or (key == "deltaT_s" and value <= 0) or (key != "deltaT_s" and value < 0):
                    invalid.append({"rank": rank, "line_number": number, "field": key})
                    state[key], origin[key] = None, None
                else:
                    state[key], origin[key] = value, number
                    if key == "time_s":
                        timelines.setdefault(rank, []).append(value)
        def event():
            return {**state, "rank": rank, "line_number": number,
                    "context_line_numbers": dict(origin)}
        if "FOAM FATAL" in line:
            fatal.append({**event(), "line": raw.strip()})
        found = NEG.search(line)
        if found:
            value = float(found[1])
            if math.isfinite(value):
                negative.append({**event(), "T0_K": value})
            else:
                invalid.append({"rank": rank, "line_number": number, "field": "T0_K"})
    for item in fatal + negative:
        item["context_scope"] = ("rank_local" if item["rank"] is not None
            else "unranked_stream_not_rank_attributed" if tagged else "unranked_stream")
    # Legacy aggregate fields describe only a single unranked stream or a
    # single tagged stream. A mixed log has no uniquely attributable last step.
    single = next(iter(states)) if len(states) == 1 else None
    summary = states[single] if len(states) == 1 else blank()
    return {"reported_steps": len(timelines.get(single, [])) if len(states) == 1 else None,
            "last_reported_time_s": summary["time_s"],
            "last_deltaT_s": summary["deltaT_s"],
            "last_max_Courant": summary["max_Courant"],
            "fatal_markers": fatal, "negative_thermo_initial_temperature": negative,
            "rank_contexts": [{"rank": rank, **state,
                "context_line_numbers": origins[rank],
                "time_marker_count": len(timelines.get(rank, []))}
                for rank, state in states.items()],
            "invalid_numeric_markers": invalid, "rank_prefix_observed": tagged,
            "interpretation": "Context is last observed in the same explicit stream, not proof of the failed iteration or cell temperature. Missing rank-local context stays null; unranked lines are never assigned to an MPI rank. Courant control alone does not ensure thermal/source convergence."}

def inspect_log(path):
    """Hash exactly the bytes parsed; reject detectable concurrent changes."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        before = os.fstat(stream.fileno())
        def lines():
            for raw in stream:
                digest.update(raw)
                yield raw.decode("utf-8", errors="replace")
        result = parse_lines(lines())
        after = os.fstat(stream.fileno())
    current = Path(path).stat()
    signature = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    if signature(before) != signature(after) or signature(after) != signature(current):
        raise RuntimeError("log changed during read; preserve and retry after writer stops")
    return {**result, "log_sha256": digest.hexdigest(), "log_bytes": before.st_size}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("log", type=Path)
    args = ap.parse_args()
    print(json.dumps(inspect_log(args.log), indent=2, allow_nan=False))

if __name__ == "__main__":
    main()
