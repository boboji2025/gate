#!/usr/bin/env python3
"""Generate the residential SSTP chain-proxy list for the edgetunnel admin UI.

Input is the data.json produced by vpngate.py. Only nodes that were actually
checked successfully and classified as residential are exported. Singapore and
United States residential nodes are placed first when present.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


PRIORITY_COUNTRIES = {"SG": 0, "US": 1}


def main() -> int:
    data_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("public/data.json")
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("public/sstp_nodes.txt")

    data = json.loads(data_path.read_text(encoding="utf-8"))
    candidates: list[tuple[int, str, str]] = []

    for group in (data.get("countries") or {}).values():
        for node in group.get("nodes") or []:
            if node.get("protocol") != "sstp":
                continue
            if node.get("residential") != "residential":
                continue
            if not node.get("success"):
                continue
            link = str(node.get("link") or "").strip()
            if not link.startswith("sstp://"):
                continue
            exit_info = node.get("exit") or {}
            code = str(
                exit_info.get("country_code")
                or node.get("country_code")
                or group.get("code")
                or ""
            ).upper()
            priority = PRIORITY_COUNTRIES.get(code, 9)
            candidates.append((priority, code, link))

    seen: set[str] = set()
    ordered: list[str] = []
    priority_count = 0
    for priority, _code, link in sorted(candidates, key=lambda item: (item[0], item[2])):
        if link in seen:
            continue
        seen.add(link)
        ordered.append(link)
        if priority in (0, 1):
            priority_count += 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(ordered) + "\n", encoding="utf-8")
    print(
        f"Residential SSTP list: {len(ordered)} nodes "
        f"({priority_count} SG/US), written to {out_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
