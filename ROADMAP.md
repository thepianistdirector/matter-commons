# Matter Commons Roadmap — 12-Month Vision & Quarterly Arc

## Purpose: What Changes for Engineers (and the World)

By our project estimate, turning a two-page industrial hardware specification into a machined or molded enclosure, a 4-layer PCB, a sourced BOM, and a fab-ready order package typically burns an estimated **6 to 14 weeks** of senior mechanical and electronics engineering time—most of it lost in MCAD/ECAD handoffs, manual tolerance stackups, mounting-hole collisions caught after cutting metal, obsolete parts discovered at procurement, and weeks of fab-house DFM ping-pong.

**Our 12-month target:** compress an estimated **8 weeks of cross-discipline industrial hardware engineering into 10 minutes**. A senior mechanical or electronics engineer in heavy or regulated industry inputs a structured engineering brief (operating envelope, ingress target, power/I/O rails, target manufacturing process, and unit-cost/lead-time bounds) and in **one click** generates:

- a **tolerance-verified, parametric FreeCAD / OpenSCAD enclosure**,
- a **matching KiCad PCB layout, schematic link, and sourced BOM**,
- **automated 3D fit, worst-case GD&T stackup, DFM/DFA, and electrical/thermal margin proof**, and
- a **live-quoted, human-approved purchasing and fabrication order package** ready to send directly to machine shops, PCB fabs, and component distributors (`owner: 2026-12-08-matter-commons-matter-commons-north-star-347ae2`, `2026-12-08-matter-commons-matter-commons-audience-13426e`, `2026-12-08-matter-commons-matter-commons-ambition-direct-e5c671`).

With Matter Commons, industrial hardware teams ship first-spin-right prototypes in days instead of quarters—accelerating grid monitoring, industrial automation, field instrumentation, and rugged robotics on an open, auditable AGPL-3.0 stack that engineers can inspect, edit, and own forever.

## What Has to Be True to Hit This

An ambitious vision is worthless without naming the hard engineering problems it must solve:

1. **Unified Cross-Discipline Constraint Graph (MCAD ↔ ECAD ↔ BOM):** One typed source of truth for dimensions, units, coordinate frames, tolerances, and component references so changing a connector, wall thickness, or power IC immediately propagates across enclosure cutouts, PCB keepouts, mounting bosses, and BOM line items.
2. **Zero Opaque Meshes:** Every AI-synthesized output compiles into native, human-editable FreeCAD-Python, OpenSCAD, and KiCad S-expression sources. Senior engineers never accept black-box STLs they cannot edit or defend in a design review.
3. **Closed-Loop Deterministic Self-Correction (`Synthesize → Verify → Repair`):** Generation is gated by real worst-case fit checks, CNC/injection/PCB DFM rules, and 24–48 VDC electrical/thermal sanity checks—iterating automatically until every check passes or surfacing the exact conflicting requirement.
4. **Live Supply-Chain & Fab-Capability Grounding:** Part selection and geometry synthesis run against real distributor stock, lifecycle status, pricing, and fab-house capability envelopes, producing human-approved quote and order payloads without ever spending money autonomously.
5. **Strict Evidence Boundaries:** Analytical/simulated estimates, manufacturer datasheet claims, and physical prototype measurements stay explicitly separated. **Regulated certification** (UL, CE, FDA, ATEX, IEC 61508 compliance signoff) stays out of scope (`owner: 2026-12-08-matter-commons-matter-commons-out-of-scope-221f99`) so senior engineers always know what software verifies versus what accredited labs must certify.

---

## Long-Term Horizons

The machine-readable version of this roadmap lives in [`tanduna/roadmap.json`](tanduna/roadmap.json); this section says the same in prose.

**In five years**, Matter Commons is the open, default way rugged industrial hardware is specified and verified. Shops, utilities and integrators share designs as self-checking packages that anyone can rebuild byte for byte. Fabs and distributors publish capability and stock data the checks read directly, and field and lab measurements flow back into tolerances with estimates, datasheet claims and measurements kept apart. Certification labs receive traceable requirement-to-evidence packs, while the tool itself never claims compliance.

**In three years**, the copilot covers the hardware industrial teams build most: sensor nodes, I/O modules, motor controllers and multi-board assemblies with harnesses. Thermal, power and creepage checks cover 24–48 V rails. At least ten prototypes built from generated files have been measured and their results published against the predictions. Quote and order packages for several fabs and distributors sit behind a hard human approval gate.

**In twelve months** (by November 2027, when Q4 closes), a senior engineer types a brief for a rugged sensor node and, in one click, gets a parametric enclosure, a KiCad board, a sourced parts list, fit, manufacturing and electrical proofs, and a quote pack that a human approves. People outside the project reproduce the reference sensor, and two more device classes go through the same pipeline.

---

## Quarterly Arc (12 Months)

### Q1 — v0.1 "Industrial Reference Proof" (Dec 2026–Feb 2027 · Milestones M1–M3)

**What ships:** The reference **industrial environmental sensor (`MC-ENV-01`)** is proved end to end (`owner: 2026-12-08-matter-commons-matter-commons-first-release-584dbd`). Q1 delivers:
- a formal spec validator;
- a typed engine for units, tolerances, coordinate frames and design lineage;
- editable OpenSCAD and FreeCAD-Python enclosures;
- a KiCad board and parts-list adapter;
- an automated board-to-case fit check under worst-case tolerances;
- manufacturing and temperature checks;
- reviewed design changes with their history;
- a design review pack;
- a portable `.mcpack` file per design.

**What a senior engineer can do:** Open the reference sensor, change any enclosure or board dimension, rebuild native FreeCAD/OpenSCAD and KiCad files with one command, and see at once whether the board still fits under worst-case tolerances, whether every part's and seal's documented temperature rating covers −20 to +70 °C (a check of ratings, not of physical survival, which needs measured evidence), and what the change touches before accepting it.

**Q1 in six two-week waves** (56 quests: MC-02, MC-07 and MC-08 are already published, and 53 new quests are in one Tanduna plan; the grouping is in [`tanduna/quarter-plan.json`](tanduna/quarter-plan.json)). The Q1 quests numbered MC-03..MC-06, MC-09, MC-11 and MC-12 are first slices of the milestone epics below with the same ID; those epics stay open until their full scope ships. Wave 6 ends on Mar 1, one day into Q2:

1. **Dec 8–21 — Foundations anyone can start on today.** Units and lineage engine, component and DFM catalogs, a published JSON Schema for specs, the board's electronics record, a KiCad file reader, evidence labels on every number, lint in CI, a contributor quickstart and a plain-language guide to the sensor.
2. **Dec 22–Jan 4 — Every dimension traces back to a requirement.** Lineage and coverage commands, absolute versus relative temperatures, a written assumptions register, a lineage graph, a materials catalog, the 24 V power budget, the parts-list export, the KiCad outline and holes, and the change-proposal format.
3. **Jan 5–18 — Enclosure and board exist as editable files.** The enclosure parameter model, OpenSCAD and FreeCAD generators, a geometry manifest, `export-cad`, the gasket groove, component placement and `export-kicad`.
4. **Jan 19–Feb 1 — The computer proves the board fits the box.** Wall, height, hole and connector checks under worst-case tolerances, `verify-fit` with its report, four deliberately broken designs, mounting flanges and the gland boss, KiCad clearance rules and a cross-section drawing.
5. **Feb 2–15 — Design changes are reviewed before they land.** Impact analysis, safe apply and reject, change history, manufacturing rules on the real design, parts checked against the catalog, catalog drift detection, tolerance sensitivity, the temperature-rating check, a Markdown impact summary and the first deterministic copilot step (requirements to parameter ranges).
6. **Feb 16–Mar 1 — v0.1: the reference sensor end to end.** One `build` command, a reproducible golden build, a 15-minute tutorial, `.mcpack` pack and unpack, a second sensor variant, a design review pack, the diagnostics reference and the v0.1.0 release candidate.

### Q2 — v0.4 "DFM-Hardened One-Click Copilot" (Months 4–6 · Milestone M4)

**What ships:** Machine-checkable DFM/DFA rule engine (CNC 6061-T6 aluminum, sheet metal, injection molding, 2/4-layer industrial PCBs), electrical power-budget / temperature-derating / creepage-clearance gate for 24–48 VDC rails, and the closed-loop `matter-commons generate` AI copilot emitting complete fabrication bundles (editable CAD, KiCad PCB/Gerber plan, pick-and-place CSV, BOM, fit + DFM + electrical reports).

**What a senior engineer can do:** Supply a concise industrial hardware brief to `matter-commons generate` and receive a fit-verified, DFM-clean, editable enclosure + PCB + BOM fabrication bundle in minutes—with every tolerance, cutout, and copper clearance linked to its requirement and ready to open directly in FreeCAD and KiCad.

### Q3 — v0.7 "Direct Sourcing & One-Click Human-Gated Manufacturing" (Months 7–9 · Milestone M5)

**What ships:** Pluggable distributor BOM sourcing engine (real-time stock, lifecycle/obsolescence checks, lead-time and multi-source alternate matching), fab-house DFM capability profiles and quote-pack adapters (PCB/PCBA + CNC/injection enclosure), unit-cost/lead-time optimizer, and a mandatory human-approval spend gate for order submission.

**What a senior engineer can do:** Turn a verified design bundle into live distributor stock checks, automated obsolete-part swap proposals, multi-fab cost and lead-time quotes, and a single human-approved purchasing & fabrication order payload—collapsing weeks of procurement and vendor emails into one audited signoff. The first physical prototype of the reference sensor is built from generated files and measured this quarter.

### Q4 — v1.0 "Multi-Device Industrial Hardware Copilot & Open Ecosystem" (Months 10–12 · Milestone M6)

**What ships:** Portable `.mcpack` open design archive with tool-version lockfiles and license auditing, first-article CMM/bench physical measurement ingestion closing the model-to-prototype loop, independent engineering reproduction & adapter conformance across a second industrial device class (`MC-12`), and follow-on Q4 multi-board/harness-aware synthesis across three industrial hardware classes (environmental telemetry node, DIN-rail PLC/I/O module, rugged motor/actuator controller). Follow-on Q4 quests for multi-board/harness synthesis and the third device class open once `MC-09` (Q2) lands.

**What a senior engineer can do:** Go from industrial requirements to first-spin-right metal and PCBs across multiple hardware families in days instead of months, feed measured CMM/bench deviations straight back into parametric tolerances, and share self-contained `.mcpack` packages that any external team can reproduce without proprietary lock-in.

---

## Milestones & Quest Ladder

## M1 — Industrial Environmental Sensor Reference & Units/Lineage Core (Q1)

**Observable outcome:** Versioned `MC-ENV-01` reference spec + typed units/tolerances/coordinate-frame/lineage engine + industrial component provenance schema catching unit mismatches, orphan dimensions, clearance conflicts, and unbacked physical claims in automated tests.

- **MC-01** *(Q1, delivered in PR #17)*: Specify the industrial environmental sensor reference (`specs/env-sensor-v1/`) and build `matter-commons validate-spec`.
- **MC-02** *(Q1)*: Build typed units, bilateral/unilateral tolerances, coordinate frames, and cross-artifact design lineage engine.
- **MC-07** *(Q1)*: Create industrial component provenance schema and datasheet-vs-measured validator.

## M2 — Parametric Mechanical CAD, KiCad/BOM Adapters & DFM Rules (Q1–Q2)

**Observable outcome:** Editing a declared requirement or parameter deterministically regenerates editable OpenSCAD/FreeCAD-Python enclosures and KiCad `.kicad_pcb` + BOM packages, while rejecting unsupported geometry, missing components, or DFM violations before export.

- **MC-03** *(Q1)*: Build the parametric mechanical enclosure CAD adapter (`matter-commons export-cad`).
- **MC-04** *(Q1)*: Build the KiCad board outline, mounting-hole, and BOM adapter (`matter-commons export-kicad`).
- **MC-08** *(Q2)*: Author the machine-checkable DFM/DFA rule catalog for CNC/injection enclosures and 2/4-layer industrial PCBs.

## M3 — Automated Board-to-Case Fit Verification & Typed Change Review (Q1)

**Observable outcome:** Automated verification catches oversized boards, displaced mounting holes under worst-case tolerance stackup, and cutout collisions while disclosing uncovered geometry; typed change proposals show cross-artifact impact and leave accepted designs intact on rejection.

- **MC-05** *(Q1)*: Implement automated board-to-case fit, clearance, and tolerance-stackup verification (`matter-commons verify-fit`).
- **MC-06** *(Q1)*: Implement typed design change proposals and cross-artifact impact analysis (`matter-commons propose-change`).

## M4 — One-Click AI Copilot Pipeline, Electrical/Thermal Gates & Fab Bundle (Q2)

**Observable outcome:** `matter-commons generate` compiles an engineering brief through a closed-loop synthesize → verify → repair pipeline into a fit-verified, DFM-clean, electrically/thermally checked, editable enclosure + PCB + BOM manufacturing bundle.

- **MC-11** *(Q2)*: Implement 24–48 VDC electrical power-budget, temperature-derating, and creepage/clearance verification gate (`matter-commons verify-electrical`).
- **MC-09** *(Q2)*: Build the one-click requirement-to-enclosure+PCB copilot pipeline and manufacturing export bundle (`matter-commons generate`).

## M5 — Direct Sourcing, Quote-Pack & Human-Gated Manufacturing Order Handoff (Q3)

**Observable outcome:** Verified BOM and fab bundles resolve against distributor and fab-house interfaces, flag obsolete/out-of-stock parts, generate multi-vendor quote payloads, and enforce a hard human-approval authorization gate before any spend or order submission.

- **MC-10** *(Q3)*: Implement supplier BOM sourcing, quote-pack adapter, and human-gated manufacturing order handoff (`matter-commons quote-order`).

## M6 — Portable `.mcpack` Standard, Physical Feedback Loop & Multi-Device Conformance (Q4)

**Observable outcome:** External senior engineers reopen self-contained `.mcpack` packages without private files, ingest first-article CMM/bench measurements back into tolerance lineage, and validate multiple industrial device classes through the same core adapters.

- **MC-12** *(Q4)*: Build the portable `.mcpack` open design archive exporter/importer and physical prototype measurement feedback ingestor (`matter-commons pack`).

---

See [`tanduna/quests.json`](tanduna/quests.json) and GitHub issues labeled `quest` for pickable, self-contained tasks laddering into every quarter.
