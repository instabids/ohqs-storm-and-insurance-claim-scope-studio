#!/usr/bin/env python3
"""Bundle P0-hardened OHQS v1.14.0 (83 adaptive forms, 81 5-module packs, 77 overlays) into zero-fetch site/storm-data.js."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OHQS_DIR = ROOT.parent / "open-home-quote-standard" / "ohqs_schema"
OUT_JS = ROOT / "site" / "storm-data.js"

UNSAFE_SAFETY_PAT = re.compile(
    r"open\s+(?:only\s+)?the\s+(?:hinged\s+)?(?:outer\s+)?(?:hinged\s+)?(?:panel|breaker|door)"
    r"|open\s+the\s+panel|open\s+the\s+breaker|inside\s+the\s+breaker|remove\s+the\s+panel\s+cover"
    r"|abra\s+(?:solo\s+)?la\s+puerta|abrir\s+el\s+panel|dentro\s+del\s+panel"
    r"|walk\s+slowly\s+from\s+the\s+leak\s+origin\s+through\s+every\s+wet\s+room",
    re.I,
)


def main() -> None:
    forms_raw = json.loads((OHQS_DIR / "forms.json").read_text(encoding="utf-8"))
    packs_raw = json.loads((OHQS_DIR / "five-module-packs.v1.json").read_text(encoding="utf-8"))["packs"]
    overlays_doc = json.loads((OHQS_DIR / "city-overlays.v1.json").read_text(encoding="utf-8"))
    overlays_raw = overlays_doc["overlays"]

    assert len(forms_raw) == 83, f"Expected 83 forms, got {len(forms_raw)}"
    assert len(packs_raw) == 81, f"Expected 81 5-module packs, got {len(packs_raw)}"
    assert len(overlays_raw) == 77, f"Expected 77 overlays, got {len(overlays_raw)}"

    packs_by_id = {p["pack_id"]: p for p in packs_raw}

    trades = []
    for fm in forms_raw:
        pid = fm["pack_id"]
        pk = packs_by_id.get(pid)
        scope_items = []
        exclusions = []
        measurements = []
        photo_asks = []
        if pk:
            for si in pk.get("scope_items") or []:
                lbl = si.get("public_text") or si.get("label") or {}
                txt = lbl.get("en") if isinstance(lbl, dict) else str(lbl)
                if txt:
                    scope_items.append(txt)
            for ex in pk.get("exclusions") or []:
                lbl = ex.get("public_text") or ex.get("label") or {}
                txt = lbl.get("en") if isinstance(lbl, dict) else str(lbl)
                if txt:
                    exclusions.append(txt)
            for sm in pk.get("site_measurements") or []:
                lbl = sm.get("public_text") or sm.get("label") or {}
                txt = lbl.get("en") if isinstance(lbl, dict) else str(lbl)
                unit = sm.get("unit") or ""
                if txt:
                    measurements.append(f"{txt} ({unit})" if unit else txt)
            for ph in pk.get("photos") or []:
                ask = ph.get("ask") or ph.get("public_text") or ph.get("label") or {}
                txt = ask.get("en") if isinstance(ask, dict) else str(ask)
                if txt:
                    assert not UNSAFE_SAFETY_PAT.search(txt), f"Unsafe photo ask in {pid}: {txt}"
                    photo_asks.append(txt)
        else:
            for q in fm.get("questions") or []:
                lbl = (q.get("label") or {}).get("en") or ""
                if lbl:
                    scope_items.append(f"Baseline scope requirement: {lbl}")
        trades.append(
            {
                "pack_id": pid,
                "trade_slug": fm["trade"]["public_slug"],
                "job_mode": fm["job_mode"],
                "complexity_tier": fm["complexity_tier"],
                "permit_relevance": fm["permit_relevance"],
                "has_five_module": pk is not None,
                "question_count": len(fm.get("questions") or []),
                "scope_items": scope_items,
                "site_measurements": measurements,
                "exclusions": exclusions,
                "photo_asks": photo_asks,
            }
        )

    overlays = []
    for o in overlays_raw:
        overlays.append(
            {
                "overlay_id": o["overlay_id"],
                "city": o["city"],
                "state": o["state"],
                "county": o["county"],
                "trade_slug": o["trade_slug"],
                "pack_ids": o["pack_ids"],
                "local_building_department": o["local_building_department"],
                "ordinance_or_packet": o["ordinance_or_packet"],
                "checked_on": o["checked_on"],
                "permit_required_summary_en": (o.get("permit_required_summary") or {}).get("en", ""),
                "submittal_checklist": o.get("submittal_checklist") or [],
                "technical_rules": o.get("technical_rules") or [],
                "verbatim_quotes": o.get("verbatim_quotes") or [],
                "source_urls": o.get("source_urls") or [],
                "capture_sha256s": o.get("capture_sha256s") or {},
                "public_disclaimer": o["public_disclaimer"],
            }
        )

    payload = {
        "ohqs_version": "1.14.0",
        "counts": {
            "trades": len(trades),
            "five_module_packs": len(packs_raw),
            "overlays": len(overlays),
            "jurisdictions": len({o["state"] for o in overlays}),
            "cities": len({(o["city"], o["state"]) for o in overlays}),
        },
        "default_disclaimer": overlays_doc["default_public_disclaimer"],
        "trades": trades,
        "overlays": overlays,
    }

    OUT_JS.parent.mkdir(parents=True, exist_ok=True)
    OUT_JS.write_text(
        "// Auto-generated from OHQS v1.14.0 (CC BY 4.0) by scripts/sync_storm_data.py.\n"
        "window.OHQS_STORM_DATA = " + json.dumps(payload, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )
    print(f"STORM_STUDIO_DATA_SYNCED: {payload['counts']}")


if __name__ == "__main__":
    main()
