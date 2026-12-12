# Pick a reviewable change

[See how the organizer demos relate to these contracts](studio.md). A proposal, an analytical check and a physical measurement are separate records.

[Check live availability](https://tanduna.com/projects/matter-commons/quests) before starting. The first seven cards were open on 11 December. All others were waiting. No claim is reserved by this page.

Each linked brief controls the revision, full acceptance checks, path limits, base, tools and size. Below are the first failing test, review focus and exact proof commands to run **after** implementation. Run each command separately from the repository root in an activated development environment. Some test files are deliverables.

Require every listed input, including the six cross-publication links marked † that appear only in brief text. Use the [contribution guide](../CONTRIBUTING.md) for review and the [roadmap](../ROADMAP.md) for outcomes. Titles here describe proposed demos.

## 1. Trace a number · 2026-12-08 – 2026-12-21

Compare a tray and insert. Find the input, unit, tolerance, frame and source behind the gap. Read the remaining open decision in the reference file.

### MC-08 · Which rule rejected this value?

[Full brief, revision 2](https://tanduna.com/projects/matter-commons/quests/tsk_0ec595a7ae55e4237efef6c91c39acc7) · Requires none.

Choose one profile and write a failing threshold test. Return the rule ID, version and margin. Exercise ten rules and reject unknown profiles. No process approval.

- Edit only `rules/dfm/**`, `src/matter_commons/dfm.py`, `tests/test_dfm_rules.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_dfm_rules.py`, `pytest`.

### MC-25 · Where do the board dimensions come from?

[Full brief, revision 2](https://tanduna.com/projects/matter-commons/quests/tsk_d80bac6faa51686679fef502e0f1db4d) · Requires none.

Duplicate one designator in a copy of the record. Load the reference and distinguish duplicates, missing footprints and inadequate ratings. Preserve hole and connector tolerances. Leave the specification unchanged.

- Edit only `specs/env-sensor-v1/electronics.json`, `src/matter_commons/electronics.py`, `tests/test_electronics_record.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_electronics_record.py`, `pytest`.

### MC-51 · What is still undecided?

[Full brief, revision 1](https://tanduna.com/projects/matter-commons/quests/tsk_71e65e69430ae4e88b7fae99e2552c72) · Requires none.

Extract the ID set from the reference JSON. Cover every ID, flag open decisions and fail on an invented ID. Do not resolve open questions.

- Edit only `docs/reference-sensor.md`, `tests/test_reference_sensor_doc.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_reference_sensor_doc.py`, `pytest`.

### MC-60 · Will two parts still fit at their limits?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_e07aa972de491dd3e05a85dadda3a08c) · Requires none.

Compare two lengths in different units before converting. Reject mixed units, missing frames and orphans. Exercise both tolerance directions, a clearance conflict and absolute versus relative temperature. No CLI or adapter work.

- Edit only `src/matter_commons/units.py`, `src/matter_commons/lineage.py`, `specs/env-sensor-v1/lineage.json`, `tests/test_lineage_engine.py`, `tests/test_units_temperature.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_lineage_engine.py`, `pytest tests/test_units_temperature.py`, `pytest`.

### MC-61 · Can I trace a catalog value?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_f6101c9e9ac50b5c911de6dfacc06f25) · Requires none.

Give a measured value no source. Reject missing sources and incompatible licenses. Round-trip evidence labels and load five components and three material records. No live lookups or dependence on the units module.

- Edit only `catalog/components/**`, `src/matter_commons/catalog.py`, `tests/test_component_catalog.py`, `src/matter_commons/evidence.py`, `tests/test_evidence.py`, `catalog/materials/**`, `src/matter_commons/materials.py`, `tests/test_materials.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_component_catalog.py`, `pytest tests/test_evidence.py`, `pytest tests/test_materials.py`, `pytest`.

### MC-62 · Which decisions does the file leave open?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_f98ee84a4e97d36b0515936e0df7d1dc) · Requires none.

Remove one required check in a fixture. Validate the schema itself and compare three rejections. Match text and JSON unresolved IDs and retain error exit 1. Keep the runtime free of schema dependencies.

- Edit only `specs/schema/spec.schema.json`, `pyproject.toml`, `tests/test_spec_schema.py`, `src/matter_commons/cli.py`, `src/matter_commons/spec_validator.py`, `tests/test_cli_unresolved.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_spec_schema.py`, `pytest tests/test_cli_unresolved.py`, `pytest`.

### MC-63 · Can another contributor repeat the setup?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_58eddea6f12de8d8bcc957a581c255a3) · Requires none.

Extract the setup commands and insert a fictitious command in a test copy. Reject command drift and run Ruff and all tests in CI. Preserve the schema extra on rebase. Limit lint edits to baseline files. Preserve review policy.

- Edit only `CONTRIBUTING.md`, `tests/test_contributing_quickstart.py`, `pyproject.toml`, `.github/workflows/ci.yml`, `src/matter_commons/**`, `tests/**`.
- Exclude `LICENSE`, `.github/review-models.json`.
- Run `ruff check .`, `pytest tests/test_contributing_quickstart.py`, `pytest tests/test_lint_config.py`, `pytest`.

## 2. Follow an edit · 2026-12-22 – 2027-01-04

Trace a value to its source, expose an orphan and recover the same outline from an editable file.

### MC-64 · Does the board file preserve hole positions?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_aa20cf6a7c93f2242c2a75a1fa7d46dc) · Requires MC-60, MC-25†.

Round-trip a quoted string and a nested expression. Read back outline and four centres, compare two exports and report malformed input by position. No placement or routing.

- Edit only `src/matter_commons/adapters/__init__.py`, `src/matter_commons/adapters/sexpr.py`, `tests/test_sexpr.py`, `src/matter_commons/adapters/kicad_board.py`, `tests/test_kicad_board.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_sexpr.py`, `pytest tests/test_kicad_board.py`, `pytest`.

### MC-65 · Which dimensions lack a source?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_1bbde948c6d14979f28dbad43b4110d9) · Requires MC-60.

Break one requirement link. Report an orphan with exit 1, list uncovered requirements once and reject duplicate or unknown assumptions. Compare repeated JSON. No graph rendering.

- Edit only `src/matter_commons/cli.py`, `tests/test_cli_lineage.py`, `src/matter_commons/coverage.py`, `tests/test_coverage_report.py`, `specs/env-sensor-v1/assumptions.json`, `src/matter_commons/assumptions.py`, `src/matter_commons/lineage.py`, `tests/test_assumptions.py`.
- Exclude `LICENSE`, `.github/**`, `specs/env-sensor-v1/spec.json`.
- Run `pytest tests/test_cli_lineage.py`, `pytest tests/test_coverage_report.py`, `pytest tests/test_assumptions.py`, `pytest`.

### MC-66 · Why does a dimension have this value?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_4522c1fbb575645dc5a39a3ef95ae43c) · Requires MC-65, MC-60.

Draw a tiny graph with one disconnected node. Compare two DOT files and check every incoming source edge. Show the orphan and keep its validation error. No layout engine.

- Edit only `src/matter_commons/lineage_graph.py`, `src/matter_commons/cli.py`, `tests/test_lineage_graph.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_lineage_graph.py`, `pytest`.

### MC-67 · Is every entry accounted for?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_8aa1062b79591f8b07ca33a15e804e49) · Requires MC-61, MC-25†.

Omit one part from a budget fixture. Report total, margin and evidence classes. Distinguish missing data from a budget violation. No physical performance claims.

- Edit only `specs/env-sensor-v1/power.json`, `src/matter_commons/power.py`, `tests/test_power_budget.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_power_budget.py`, `pytest`.

## 3. Open the files · 2027-01-05 – 2027-01-18

Change a named dimension and compare two editable model exports with a matching board and parts list.

### MC-68 · Can one edit update the model and drawing?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_bb024411d5681c28c98dd2ec8041b5fd) · Requires MC-65, MC-60.

Change one named wall parameter in a fixture. Compare repeat exports, match model and manifest coordinates and reject three impossible combinations with sources. No FreeCAD exporter.

- Edit only `src/matter_commons/adapters/__init__.py`, `src/matter_commons/adapters/enclosure_model.py`, `specs/env-sensor-v1/lineage.json`, `specs/env-sensor-v1/assumptions.json`, `tests/test_enclosure_model.py`, `src/matter_commons/adapters/openscad.py`, `tests/test_openscad_adapter.py`, `src/matter_commons/adapters/geometry_manifest.py`, `tests/test_geometry_manifest.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_enclosure_model.py`, `pytest tests/test_openscad_adapter.py`, `pytest tests/test_geometry_manifest.py`, `pytest`.

### MC-69 · Can a second editor reopen the design?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_932af734acafdef95edeba0fd4bbcd15) · Requires MC-68.

Compare named dimensions in both source formats. Inspect the generated script and STEP export call. Check the command writes all expected files and leaves no partial set on invalid input. Keep real tool execution in MC-75.

- Edit only `src/matter_commons/adapters/freecad.py`, `tests/test_freecad_adapter.py`, `src/matter_commons/cli.py`, `tests/test_cli_export_cad.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_freecad_adapter.py`, `pytest tests/test_cli_export_cad.py`, `pytest`.

### MC-70 · Do the board and parts list agree?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_de5a54679e01d2cb1c5f55d9daa418c0) · Requires MC-64, MC-25†, MC-08†.

Introduce a duplicate placement in a fixture. Compare placed parts with both lists, check the stricter clearance rule and ensure rejected input writes nothing. No board routing.

- Edit only `src/matter_commons/adapters/kicad_board.py`, `tests/test_kicad_placement.py`, `src/matter_commons/adapters/bom.py`, `tests/test_bom_export.py`, `src/matter_commons/cli.py`, `tests/test_cli_export_kicad.py`, `src/matter_commons/adapters/kicad_rules.py`, `tests/test_kicad_rules.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_kicad_placement.py`, `pytest tests/test_bom_export.py`, `pytest tests/test_cli_export_kicad.py`, `pytest tests/test_kicad_rules.py`, `pytest`.

## 4. Find the conflict · 2027-01-19 – 2027-02-01

Break one fit check at a time. Locate each fault by ID and distinguish native tool results from parser tests.

### MC-71 · Can new features keep their sources?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_ada4298671b498c562c26a8db3bb3894) · Requires MC-65, MC-68, MC-69.

Make one new feature overlap another in a fixture. Reject conflicts, compare both outputs and trace each new dimension. Keep old manifest keys stable. No sealing or installation claims.

- Edit only `src/matter_commons/adapters/enclosure_model.py`, `src/matter_commons/adapters/openscad.py`, `src/matter_commons/adapters/freecad.py`, `specs/env-sensor-v1/lineage.json`, `specs/env-sensor-v1/assumptions.json`, `tests/test_gasket_groove.py`, `src/matter_commons/adapters/geometry_manifest.py`, `tests/test_enclosure_mounting.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_gasket_groove.py`, `pytest tests/test_enclosure_mounting.py`, `pytest`.

### MC-72 · Where is the smallest gap?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_ce645350383e8c9452317fae5a3bda25) · Requires MC-68, MC-64, MC-70.

Start with the oversized board fixture. Report four margins and the tallest part. Fail independently on width and height with requirement IDs. Leave alignment checks to MC-73.

- Edit only `src/matter_commons/fit/__init__.py`, `src/matter_commons/fit/walls.py`, `tests/test_fit_walls.py`, `src/matter_commons/fit/height.py`, `tests/test_fit_height.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_fit_walls.py`, `pytest tests/test_fit_height.py`, `pytest`.

### MC-73 · Which alignment failed?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_0d020aae4caa78cd7e8a7243dd7f9388) · Requires MC-68, MC-64, MC-72, MC-70.

Displace just one hole in the fixture. Show all four margins and isolate the displaced hole. Test connector offset separately with its remaining allowance. No changes to source geometry.

- Edit only `src/matter_commons/fit/holes.py`, `tests/test_fit_holes.py`, `src/matter_commons/fit/connector.py`, `tests/test_fit_connector.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_fit_holes.py`, `pytest tests/test_fit_connector.py`, `pytest`.

### MC-74 · Can a reviewer reproduce a failure?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_73c838efd5db7f8c6116b7a4fbde7cac) · Requires MC-72, MC-73.

Choose a single fault and assert the failing check name. Compare JSON and Markdown for all four checks and limitations. Isolate each fault and compare repeat runs. Keep manufacturing rules separate.

- Edit only `src/matter_commons/fit/report.py`, `src/matter_commons/cli.py`, `tests/test_fit_report.py`, `tests/fixtures/fit/**`, `tests/test_fit_faults.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_fit_report.py`, `pytest tests/test_fit_faults.py`, `pytest`.

### MC-75 · Can native tools read the files?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_1dae952dd4ba8c97f585217afbff03df) · Requires MC-70, MC-69.

Assert the workflow runs on pull requests. Require successful native checks on the reference and the intended diagnostic on the broken file. Save job evidence. A parser test alone cannot satisfy this quest.

- Edit only `.github/workflows/real-tools.yml`, `scripts/real_tools_check.sh`, `tests/fixtures/real_tools/**`, `tests/test_real_tools_workflow.py`.
- Exclude `LICENSE`, `.github/review-models.json`.
- Run `pytest tests/test_real_tools_workflow.py`, `pytest`.

## 5. Review the correction · 2027-02-02 – 2027-02-15

Inspect a proposed edit, see the tightest section and reject a conflict without changing the original files.

### MC-76 · Which catalog rule affects the report?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_98aa69975c676a799cc548a23ba2d33a) · Requires MC-74, MC-08†.

Lower one mapped value below its threshold in a test. Show both profiles and fail the altered case with the same rule ID as the catalog. No new rules.

- Edit only `src/matter_commons/fit/dfm_link.py`, `src/matter_commons/fit/report.py`, `tests/test_fit_dfm_link.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_fit_dfm_link.py`, `pytest`.

### MC-77 · What would this change affect?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_d0d1c6f40e052cffacb37c6ee2c040b8) · Requires MC-60, MC-74, MC-70, MC-69.

Propose a change against a stale value. Reject stale or incompatible proposals. Compare ordered impacts for a dimension and a part swap. Do not apply proposals.

- Edit only `src/matter_commons/changes/__init__.py`, `src/matter_commons/changes/proposal.py`, `tests/test_change_proposal.py`, `src/matter_commons/changes/impact.py`, `tests/test_change_impact.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_change_proposal.py`, `pytest tests/test_change_impact.py`, `pytest`.

### MC-78 · Can I reject an edit without losing work?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_feb6194a9b3fbfeef0753bad22c352c6) · Requires MC-77.

Hash the design files before a dry run. Keep bytes on rejection, apply a passing change and verify summary truncation, filtered history and tamper detection. No remote posting.

- Edit only `src/matter_commons/changes/apply.py`, `src/matter_commons/cli.py`, `tests/test_change_apply.py`, `src/matter_commons/changes/markdown.py`, `tests/test_change_markdown.py`, `src/matter_commons/changes/history.py`, `tests/test_change_history.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_change_apply.py`, `pytest tests/test_change_markdown.py`, `pytest tests/test_change_history.py`, `pytest`.

### MC-79 · Is this the catalog revision we reviewed?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_b111e4a98973634c3dc874f89398a09d) · Requires MC-70, MC-61, MC-60, MC-25†.

Reformat a locked record, then change one number. Ignore formatting, catch changed content and identify missing parts, absent ratings and narrow ranges by source. No substitution or purchasing.

- Edit only `src/matter_commons/bom_provenance.py`, `tests/test_bom_provenance.py`, `specs/env-sensor-v1/catalog.lock.json`, `src/matter_commons/catalog_lock.py`, `tests/test_catalog_lock.py`, `src/matter_commons/temperature_rating.py`, `tests/test_temperature_rating.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_bom_provenance.py`, `pytest tests/test_catalog_lock.py`, `pytest tests/test_temperature_rating.py`, `pytest`.

### MC-80 · Which tolerance matters most?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_c1fc89788ef9a0b7f0a251e9400ac449) · Requires MC-68, MC-70, MC-74, MC-73, MC-76.

Double a single tolerance in the ranking fixture. Render two stable SVG sections at the reported location and reconcile ranked contributions with the total. No new pass criteria.

- Edit only `src/matter_commons/fit/section_svg.py`, `src/matter_commons/cli.py`, `tests/test_fit_section_svg.py`, `src/matter_commons/fit/sensitivity.py`, `src/matter_commons/fit/report.py`, `tests/test_fit_sensitivity.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_fit_section_svg.py`, `pytest tests/test_fit_sensitivity.py`, `pytest`.

### MC-81 · Can the brief be satisfied?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_30868cc896167bfa99966352ae48dbd5) · Requires MC-65, MC-68.

Give one parameter disjoint bounds. Return both conflicting IDs, cite each valid bound and list uncovered requirements. No automatic edits.

- Edit only `src/matter_commons/copilot/**`, `src/matter_commons/cli.py`, `specs/env-sensor-v1/brief.json`, `tests/test_copilot_ranges.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_copilot_ranges.py`, `pytest`.

## 6. Rebuild elsewhere · 2027-02-16 – 2027-03-01

Pack a reviewed design, reproduce it in a clean folder and reject a changed file. Repeat with a smaller variant.

### MC-82 · Can I rebuild from a clean folder?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_6e13fc753446a5afcd1ebcfb8be79d45) · Requires MC-69, MC-70, MC-74, MC-76, MC-71, MC-65.

Invalidate the input and check where the build stops. Compare hashes for nine outputs plus their manifest across two directories. Change a parameter and document golden updates. No release publishing.

- Edit only `src/matter_commons/build.py`, `src/matter_commons/cli.py`, `tests/test_build.py`, `tests/golden/**`, `tests/test_build_golden.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_build.py`, `pytest tests/test_build_golden.py`, `pytest`.

### MC-83 · Did the design survive transfer?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_d63644035890a679c2f8d11390e94959) · Requires MC-82.

Tamper with a packed file. Compare two archives, verify extracted hashes and reject the altered file before any write. No executing archive contents.

- Edit only `src/matter_commons/pack.py`, `src/matter_commons/cli.py`, `tests/test_mcpack.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_mcpack.py`, `pytest`.

### MC-84 · Does the same command handle a smaller variant?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_5ff54469ec900c738e4b3cd4d2086119) · Requires MC-82.

Copy the input fixture and reduce the variant dimensions. Build both, compare the changed dimension and detect hard-coded paths. Reconcile golden updates with MC-85. No separate generator.

- Edit only `specs/env-sensor-v1-compact/**`, `specs/env-sensor-v1/**`, `src/matter_commons/**`, `tests/test_build_variant.py`, `tests/golden/**`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_build_variant.py`, `pytest`.

### MC-85 · What still needs human review?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_430e0e1127d280e17ff148955f6c0fc4) · Requires MC-82, MC-65, MC-67.

List every requirement ID before rendering. Check coverage, assumptions, open questions, evidence labels and budgets. Add REVIEW.md to MC-82’s manifest and expected files. No approval or sign-off.

- Edit only `src/matter_commons/review_pack.py`, `src/matter_commons/build.py`, `tests/golden/**`, `tests/test_build.py`, `tests/test_review_pack.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_review_pack.py`, `pytest`.

### MC-86 · Can a newcomer repeat a failing edit?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_733789e4bd9e32f801a3bb28b3aedee9) · Requires MC-82, MC-78, MC-65, MC-60, MC-71, MC-74, MC-79, MC-81, MC-67, MC-61, MC-62, MC-66, MC-80, MC-70, MC-83, MC-84, MC-85, MC-63.

Extract the tutorial commands and run the first one. Execute all non-install steps, compare both fit reports and fail on an undocumented diagnostic. Do not publish timing claims.

- Edit only `docs/tutorial-first-design.md`, `tests/test_tutorial.py`, `docs/diagnostics.md`, `tests/test_diagnostics_doc.py`, `CONTRIBUTING.md`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_tutorial.py`, `pytest tests/test_diagnostics_doc.py`, `pytest`.

### MC-87 · What can the candidate actually do?

[Full brief, revision 4](https://tanduna.com/projects/matter-commons/quests/tsk_10c456b8bb8aeaa420c8eeb46b35a35d) · Requires MC-82, MC-86, MC-83.

Check the package version against the release checklist. Verify 0.1.0 metadata, a dated changelog with limits and a green full suite. Require native evidence before release. No tag, upload or deployment.

- Edit only `pyproject.toml`, `CHANGELOG.md`, `docs/release-checklist.md`, `tests/test_release_files.py`.
- Exclude `LICENSE`, `.github/**`.
- Run `pytest tests/test_release_files.py`, `pytest`.
