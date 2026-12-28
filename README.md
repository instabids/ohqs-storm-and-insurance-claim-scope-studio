# OHQS Post-Storm & Insurance-Claim Damage Scope & Documentation Studio

**Live Static Utility:** [instabids.github.io/ohqs-storm-and-insurance-claim-scope-studio](https://instabids.github.io/ohqs-storm-and-insurance-claim-scope-studio/)

Zero-dependency, zero-cookie, zero-fetch client-side **Post-Storm & Insurance-Claim Damage Scope & Documentation Studio** powered by the physical-safety-hardened **Open Home Quote Standard (OHQS `v1.11.2`)** — covering Roofing, Siding, Tree, Gutter, Fence, Water Damage, Window, and HVAC storm recovery packs (plus all **59 published residential trade packs** and **75 published flagship municipal permit overlays across 45 U.S. states + Washington, D.C. / 61 cities**).

## Physical Safety First (`OHQS STANDARD.md §3.5`)

- **Ground-level safe-distance photo/video documentation ONLY:** Never climb onto a wet, steep, or storm-damaged roof.
- **Downed power lines & electrical equipment:** Stay well clear of downed utility lines, damaged meter masts, and flooded equipment; keep electrical panel doors closed and never remove any cover.
- **Standing water:** Never step into standing water near outlets, appliances, or electrical panels.

## What It Does

- **Structured Post-Storm Damage Log:** Record hail, wind, tree-impact, flood, and storm-debris physical observations by elevation/room, storm event date, and severity, mapped cleanly to OHQS `v1.11.2` trades.
- **Safe Ground-Level Documentation & Adjuster Packet Checklist:** Track pre-mitigation wide-angle photos, temporary tarp/dry-out receipts, municipal permit checks, and written scope comparisons (strictly informational — never insurance or legal advice).
- **Trade-Grouped Anonymous Three-Bid RFP Packets (`Bidder A`, `Bidder B`, `Bidder C`):** Combines logged storm damage items with OHQS `v1.11.2` baseline physical scope checklists, standard exclusions, safe photo prompts, and local `.gov` municipal permit rules + SHA-256 capture digests.
- **Offline Exports:** Print / Save PDF (`@media print`), Download Claim Documentation & 3-Bid RFP Markdown (`.md`), Download Damage Log CSV (`.csv`), and Download Structured JSON (`.json`).

## Strict Product & Privacy Boundaries

- **Zero invented prices, deductibles, or claim payout estimates:** Documents physical storm observations and scope specifications only. Contractors enter their own written pricing directly.
- **Zero telemetry, zero cookies, zero browser storage, zero runtime fetches:** Runs 100% locally in your browser using bundled OHQS `v1.11.2` data (`site/storm-data.js`) with DOM-safe `createElement` / `textContent` rendering (zero `innerHTML`).

## Canonical Resources on `instabids.ai`

- [Disaster Recovery Contractor Bid & Permit Checklist](https://instabids.ai/us/disaster-recovery-contractor-bid-and-permit-checklist)
- [Contractor Bid-Sheet Builder](https://instabids.ai/us/scope-checklists/contractor-bid-sheet-builder)
- [U.S. Building Permits Reference Hub](https://instabids.ai/us/building-permits)
- [OHQS Coverage Matrix](https://instabids.ai/us/scope-checklists/coverage)

## Local Refresh & Validation

```bash
python3 scripts/sync_storm_data.py
python3 tests/validate_storm_studio.py
```

## License

- Software, HTML, CSS, JavaScript, and tooling: [MIT License](LICENSE) — © InstaBids Labs, Inc.
- Bundled OHQS `v1.11.2` trade scope packs & municipal permit overlays: **CC BY 4.0** — see [DATA-LICENSE.md](DATA-LICENSE.md).
