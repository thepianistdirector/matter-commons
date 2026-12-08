# Matter Commons Roadmap

## 12-Month North Star

Build an open-source (AGPL-3.0) **AI hardware copilot that generates manufacturing-ready enclosures and PCBs in one click**, engineered for **senior mechanical and electronics engineers in heavy and regulated industries** (`owner: 2026-12-08-matter-commons-matter-commons-north-star-347ae2`, `2026-12-08-matter-commons-matter-commons-audience-13426e`).

Every generated artifact stays parametric, editable, unit-safe, and traceable back to engineering requirements—no opaque meshes or black-box exports.

## First Release (v0.1) Proof

Prove the **reference industrial environmental sensor end-to-end**: formal requirements specification, units/tolerances and design-lineage engine, parametric enclosure CAD adapter, KiCad board & BOM adapter, and automated board-to-case fit verification (`owner: 2026-12-08-matter-commons-matter-commons-first-release-584dbd`).

## Scope Boundary

- **Out of scope:** Regulated certification and safety-critical compliance signoff (e.g., UL, CE, FDA, ATEX, IEC 61508). Accredited labs and licensed engineers own certification (`owner: 2026-12-08-matter-commons-matter-commons-out-of-scope-221f99`).
- **In scope (Year 1):** Direct purchasing and manufacturing integration—DFM-checked fabrication export bundles, distributor BOM sourcing, and quote/order-package handoff—always gated by explicit human approval before any spend.

---

## M1 — Industrial Environmental Sensor Reference & Units/Lineage Core

**Observable outcome:** A versioned, machine-validated reference sensor specification plus a typed units, tolerances, coordinate-frame, and design-lineage engine that catches unit mismatches, orphan dimensions, and clearance conflicts in automated tests.

- **MC-01:** Specify the industrial environmental sensor reference (`specs/env-sensor-v1/`) and build the `matter-commons validate-spec` CLI check.
- **MC-02:** Implement typed units, bilateral/unilateral tolerances, coordinate frames, and cross-artifact design lineage across enclosure, board, and BOM.
- **MC-07:** Define the industrial component record schema separating datasheet claims from measured physical provenance.

## M2 — Parametric Mechanical CAD & KiCad Board/BOM Adapters

**Observable outcome:** Editing a declared requirement or parameter regenerates editable OpenSCAD/FreeCAD-Python enclosure sources, KiCad `.kicad_pcb` board outlines/mounting holes, and a consistent BOM—rejecting unsupported operations or missing components before export.

- **MC-03:** Build the parametric mechanical enclosure CAD adapter (OpenSCAD `.scad`, FreeCAD-Python `.py`, and geometric envelope manifest).
- **MC-04:** Build the KiCad board & BOM adapter preserving component reference designators, footprints, outlines, and mounting holes across schematic, PCB, and BOM.
- **MC-08:** Author the machine-checkable DFM/DFA rule catalog for CNC/injection enclosures and 2/4-layer industrial PCBs.

## M3 — Automated Board-to-Case Fit Verification & Typed Change Review

**Observable outcome:** Automated verification catches oversized boards, displaced mounting holes (including worst-case tolerance stackup), and wall/cutout clearance violations, while typed change proposals display exact cross-artifact impact before acceptance.

- **MC-05:** Implement automated board-to-case fit, clearance, and tolerance-stackup verification with explicit disclosure of uncovered geometry.
- **MC-06:** Implement typed design change proposals with impact analysis across dimensions, components, drawings, and estimated BOM cost.

## M4 — One-Click AI Copilot Pipeline & Manufacturing Export Bundle

**Observable outcome:** Given a structured engineering brief (dimensions, environment, interfaces, power, target process), the copilot pipeline generates an editable enclosure + PCB + BOM package, runs automated fit and DFM checks, and emits a deterministic fabrication bundle (STEP/OpenSCAD/FreeCAD sources, KiCad PCB/Gerber plan, pick-and-place, BOM, assembly notes).

- **MC-09:** Build the one-click requirement-to-enclosure+PCB copilot generation pipeline and manufacturing-ready export bundle with automated fit/DFM gates.

## M5 — Direct Sourcing, Quote & Manufacturing Order Integration (Human-Gated)

**Observable outcome:** A verified design package resolves BOM line items against distributor/fab catalog interfaces, flags obsolete or long-lead parts, estimates landed cost/lead time, and prepares a reviewable quote/order payload that requires explicit human signoff before execution.

- **MC-10:** Build the supplier BOM sourcing, quote-pack adapter, and human-gated manufacturing order handoff.

## M6 — Open Design Package Format, Independent Reproduction & Conformance

**Observable outcome:** External senior engineers can reopen a self-contained design package without private files, reproduce fit and DFM checks independently, and validate a second industrial device through the same adapters without core changes.

- Open package archive specification with tool-version lockfiles and license-compatibility checks.
- Independent engineering reproduction exercises (reporting discrepancies alongside passes) and adapter conformance suite.

---

See [`tanduna/quests.json`](tanduna/quests.json) and GitHub issues labeled `quest` for pickable, self-contained tasks.
