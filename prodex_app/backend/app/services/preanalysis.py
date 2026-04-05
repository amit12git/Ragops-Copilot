from __future__ import annotations

import re
from collections import Counter


ERROR_PATTERNS = {
    "timeout": re.compile(r"timeout|timed out|deadline exceeded", re.IGNORECASE),
    "oom": re.compile(r"out of memory|oomkilled|cannot allocate memory", re.IGNORECASE),
    "auth": re.compile(r"unauthorized|forbidden|401|403|token expired", re.IGNORECASE),
    "db": re.compile(r"connection refused|too many connections|database|deadlock", re.IGNORECASE),
    "k8s": re.compile(r"crashloopbackoff|imagepullbackoff|evicted|back-off restarting", re.IGNORECASE),
}


def summarize_signals(chunks: list[str]) -> dict:
    counts: Counter[str] = Counter()
    for chunk in chunks:
        for name, pattern in ERROR_PATTERNS.items():
            if pattern.search(chunk):
                counts[name] += 1
    top = [{"signal": key, "count": value} for key, value in counts.most_common()]
    return {
        "top_signals": top,
        "issue_hint": top[0]["signal"] if top else "unknown",
        "total_chunks_scanned": len(chunks),
    }
