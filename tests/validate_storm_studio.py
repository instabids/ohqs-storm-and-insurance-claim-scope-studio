#!/usr/bin/env python3
"""Validate ohqs-storm-and-insurance-claim-scope-studio bundled OHQS v1.13.0 data, §3.5 safety, DOM safety, and link hygiene."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"

EXCLUDED_STATES = {"UT", "NJ", "CT", "RI", "ID"}
EXCLUDED_OVERLAY_CITIES: set[tuple[str, str]] = set()
EXCLUDED_PACKS = {
    "adu.installation",
    "concrete_leveling.repair",
    "epoxy_garage_floor.installation",
    "french_drain.installation",
    "gutter_guard.installation",
    "metal_roofing.installation",
    "spray_foam_insulation.installation",
    "water_softener.installation",
}
REQUIRED_LINKS = [
    "https://instabids.ai/us/disaster-recovery-contractor-bid-and-permit-checklist",
    "https://instabids.ai/us/scope-checklists/contractor-bid-sheet-builder",
    "https://instabids.ai/us/building-permits",
    "https://instabids.ai/us/scope-checklists/coverage",
    "https://instabids.ai",
]
UNSAFE_SAFETY_PAT = re.compile(
    r"(?<!never\s)(?<!not\s)(?<!don't\s)(?:open\s+(?:only\s+)?the\s+(?:hinged\s+)?(?:outer\s+)?(?:hinged\s+)?(?:panel|breaker|door)|open\s+the\s+panel|open\s+the\s+breaker|remove\s+the\s+panel\s+cover)"
    r"|inside\s+the\s+breaker"
    r"|(?<!nunca\s)(?<!no\s)(?<!sin\s)(?:abra\s+(?:solo\s+)?la\s+puerta|abrir\s+(?:la\s+puerta\s+del\s+|el\s+)?panel)"
    r"|dentro\s+del\s+panel"
    r"|walk\s+slowly\s+from\s+the\s+leak\s+origin\s+through\s+every\s+wet\s+room"
    r"|recorra\s+lentamente\s+desde\s+el\s+origen\s+de\s+la\s+fuga\s+por\s+cada\s+habitaci"
    r"|with\s+outer\s+door\s+open|con\s+la\s+puerta\s+abatible\s+abierta"
    r"|read\s+the\s+(?:rating|number)\s+(?:stamped|printed)\s+on\s+the\s+main\s+(?:breaker|shutoff)"
    r"|lea\s+el\s+(?:valor|número)\s+(?:grabado|impreso)\s+en\s+(?:la\s+palanca\s+del|el)\s+interruptor\s+principal"
    r"|count\s+breaker\s+handles\s+visible\s+inside\s+the\s+outer\s+door"
    r"|cuente\s+los\s+interruptores\s+visibles\s+dentro\s+de\s+la\s+puerta\s+exterior"
    r"|printed\s+on\s+top\s+switch|if\s+visible\s+on\s+handle|if\s+printed\s+on\s+main\s+breaker"
    r"|brand\s+on\s+the\s+panel\s+door\s+label",
    re.I,
)


def main() -> None:
    data_js = (SITE / "storm-data.js").read_text(encoding="utf-8")
    marker = "window.OHQS_STORM_DATA = "
    idx = data_js.index(marker)
    bundle = json.loads(data_js[idx + len(marker):].strip().rstrip(";"))

    trades = bundle["trades"]
    overlays = bundle["overlays"]
    assert len(trades) == 75, f"Expected 75 trades, got {len(trades)}"
    trade_ids = {t["pack_id"] for t in trades}
    assert not (trade_ids & EXCLUDED_PACKS), f"Excluded staged pack leaked: {trade_ids & EXCLUDED_PACKS}"

    five_mod = [t for t in trades if t["has_five_module"]]
    assert len(five_mod) == 73
    for t in five_mod:
        assert len(t["scope_items"]) > 0, f"Empty scope_items on {t['pack_id']}"
        assert len(t["exclusions"]) > 0, f"Empty exclusions on {t['pack_id']}"
    total_scope = sum(len(t["scope_items"]) for t in five_mod)
    total_excl = sum(len(t["exclusions"]) for t in five_mod)
    assert total_scope >= 250 and total_excl >= 170
    assert len(overlays) == 77, f"Expected 77 overlays, got {len(overlays)}"

    states = {o["state"] for o in overlays}
    cities = {(o["city"], o["state"]) for o in overlays}
    assert len(states) == 46 and "DC" in states
    assert len(cities) == 63
    assert not (states & EXCLUDED_STATES), f"Held state leaked: {states & EXCLUDED_STATES}"
    assert not (cities & EXCLUDED_OVERLAY_CITIES), f"Held/in_audit city leaked: {cities & EXCLUDED_OVERLAY_CITIES}"

    trade_ids_v13 = {t["pack_id"] for t in trades}
    staged_w21_22 = {
        "adu.installation", "concrete_leveling.repair", "epoxy_garage_floor.installation",
        "french_drain.installation", "gutter_guard.installation", "metal_roofing.installation",
        "spray_foam_insulation.installation", "water_softener.installation",
    }
    assert not (trade_ids_v13 & staged_w21_22), f"Staged Wave 21-22 pack leaked: {trade_ids_v13 & staged_w21_22}"
    ov_ids = {o["overlay_id"] for o in overlays}
    assert "az-phoenix__work-exempt-from-permit-building-and-electrical" in ov_ids, "Expected Phoenix AZ overlay live"
    assert "fl-tampa__work-exempt-and-express-permits" in ov_ids, "Expected Tampa FL overlay live"
    for req_pid in ("pool_service.maintenance", "swimming_pool.repair", "pool_leak_detection.repair", "pool_equipment.replacement"):
        assert req_pid in trade_ids_v13, f"Missing Wave 20 pack {req_pid}"
    for tr in trades:
        assert tr.get("complexity_tier") in {"light", "standard", "heavy"}, f"Bad complexity_tier on {tr['pack_id']}"
        assert tr.get("permit_relevance") in {"none", "conditional", "typical"}, f"Bad permit_relevance on {tr['pack_id']}"
    for o in overlays:
        assert "not legal advice" in o["public_disclaimer"]
        assert "InstaBids does not check, verify, or require contractor licenses or insurance." in o["public_disclaimer"]
        assert len(o["source_urls"]) >= 1

    html = (SITE / "index.html").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    for forbidden in ("innerHTML", "outerHTML", "document.write", "insertAdjacentHTML", "localStorage", "sessionStorage", "document.cookie", "indexedDB", "fetch("):
        assert forbidden not in html, f"Forbidden token {forbidden!r} in site/index.html"

    for label, text in (("site/index.html", html), ("README.md", readme), ("site/storm-data.js", data_js)):
        assert not UNSAFE_SAFETY_PAT.search(text), f"Unsafe §3.5 instruction in {label}"
        assert not re.search(r"\$\d", text), f"Unexpected dollar figure in {label}"
        assert "instabids.ai/r/" not in text, f"Unprefixed /r/ URL in {label}"
        assert "cornell" not in text.lower(), f"Cornell mention in {label}"

    assert "never step into standing water near outlets or appliances" in data_js

    for label, text in (("site/index.html", html), ("README.md", readme)):
        for banned in (
            r"\bpilot\b",
            r"\bnon-pilot\b",
            r"\bbacked by\b",
            r"\bvetted\b",
            r"\bverified\b",
            r"\bapproved\b",
            r"\blicensed\b",
            r"\bcheapest\b",
            r"\blowest\b",
            r"\bguaranteed\b",
        ):
            assert not re.search(banned, text, flags=re.I), f"Banned wording {banned} in {label}"

    assert "Send to Any Contractor" in html, "Missing Send to Any Contractor export in index.html"
    assert "complexity_tier" in html and "permit_relevance" in html, "Missing v1.1 adaptive fields in index.html"
    for url in REQUIRED_LINKS:
        assert url in html, f"Missing required canonical link {url}"

    for tag in re.findall(r"<a\b[^>]*>", html, flags=re.I | re.S):
        if "instabids.ai" in tag:
            assert 'rel="nofollow noopener noreferrer"' in tag, f"Missing rel on instabids.ai link: {tag}"

    print(
        f"STORM_STUDIO_OK trades={len(trades)} five_module=73 scope_items={total_scope} "
        f"exclusions={total_excl} overlays={len(overlays)} jurisdictions={len(states)} cities={len(cities)} "
        f"p0_safety=true zero_fetch=true zero_innerHTML=true"
    )


if __name__ == "__main__":
    main()
