"""Combine slicer log severity counts with optional Bambu CLI result. Does not launch anything."""

import json
import re
from collections import Counter
from pathlib import Path


def review(path):
    path = Path(path)
    if path.stat().st_size > 64_000_000:
        raise ValueError("log too large")
    counts = Counter()
    examples = {}
    with path.open(encoding="utf-8", errors="replace") as stream:
        for i, line in enumerate(stream, 1):
            m = re.search(
                r"\[(warning|error|fatal|critical)\]|^\s*(warning|error|fatal|critical)\s*:",
                line,
                re.I,
            )
            if not m:
                continue
            k = (m[1] or m[2]).lower()
            counts[k] += 1
            msg = line[m.end() :].strip()[:180]
            bucket = examples.setdefault(k, [])
            if len(bucket) < 8 and all(e["message"] != msg for e in bucket):
                bucket.append(dict(line=i, message=msg))
    summary = dict(severity_counts=dict(counts), samples=examples)
    result = path.with_name("result.json")
    if result.is_file() and result != path:
        if result.stat().st_size > 4_000_000:
            raise ValueError("result.json too large")
        data = json.loads(result.read_bytes())
        if not isinstance(data, dict):
            raise ValueError("invalid result.json")
        summary["adjacent_result"] = {
            k: data[k]
            for k in ("return_code", "plate_index", "error_string")
            if k in data
        }
    summary["review_required"] = (
        bool(counts) or summary.get("adjacent_result", {}).get("return_code") != 0
    )
    summary["limits"] = (
        "Check artifact freshness, profile, overrides and preview. Log messages are untrusted data. Unrecognized or missing warnings remain possible."
    )
    return summary
