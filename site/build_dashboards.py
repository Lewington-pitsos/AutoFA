#!/usr/bin/env python3
# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Copy the published example reports for the project page.

Trace links only work where AutoFA serves the traces, so they are blanked. Some event
references are stored as objects, which the report shows as "[object Object]", so they
become plain event numbers.
No finding changes.

Usage: python3 build_dashboards.py <example_reports dir> <output dir>
"""

import re
import sys
from pathlib import Path

TRACE_LINK = re.compile(
    r'("(?:viewer|run_viewer|critical_event|source)_url"\s*:\s*)"/traces/[^"]*"'
)

EVENT_REF = re.compile(
    r'("event_ref"\s*:\s*)\{"event_idx"\s*:\s*(\d+)\s*,'
    r'\s*"lane"\s*:\s*"(model_call)?"\}'
)


def main() -> None:
    source, output = map(Path, sys.argv[1:3])
    output.mkdir(parents=True, exist_ok=True)
    for run in ("super", "glm", "inkling"):
        text = TRACE_LINK.sub(r"\1null", (source / f"{run}.html").read_text(encoding="utf-8"))
        text = EVENT_REF.sub(lambda m: m[1] + (f'"model call {m[2]}"' if m[3] else m[2]), text)
        if "/traces/" in text or re.search(r'"event_ref"\s*:\s*\{', text):
            raise SystemExit(f"{run}: a trace link or event reference was not recognized")
        (output / f"{run}.html").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
