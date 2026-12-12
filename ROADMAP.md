# Roadmap · December 2026 to November 2027

Start with two pieces on a desk. By 2036, anyone should be able to describe a product, compare editable designs, hold a working prototype and repair it years after the original supplier disappears. A maker and a company should be able to use the same open studio. The first test is whether someone else can explain and correct a fit failure. The reference sensor tests the whole chain from enclosure and electronics to sourcing and measured feedback. These are targets. Main validates a specification. The organizer is in review.

[Follow the six organizer demos](docs/studio.md) alongside the published sensor work. The Q1 delivery windows stay anchored to December 2026. The independent pilot closes on 30 November 2027.

The first audience is a designer and a reviewer sharing a file. Senior mechanical and electronics engineers can use the existing reference to test whether the same reasoning survives multiple tools. One click is a future interaction goal. Purchasing and manufacturing handoffs require explicit human approval. Regulated certification and safety-critical sign-off are excluded.

## Historical target and proposed delivery

The [December 8 owner decisions](AGENTS.md) set an eight-week to ten-minute design-cycle target and included direct purchasing and manufacturing integration in Q3. No timing benchmark has established that reduction. The revised Q3 proposal is an offline pilot. It prepares drafts and tests approval checks. Live integration remains a longer-term goal subject to explicit human authorization for each submission or expense.

## Q1 · Dec 2026–Feb 2027 · Explain a fit conflict and export the evidence

A contributor widens the organizer insert and shares a corrected drawing. For MC-ENV-01, trace the enclosure, board and parts list to the same revision.

- Reproduce total gaps of 0.6, −0.2 and 0.2 mm for the organizer.
- Trace every critical dimension to a requirement or assumption and reject an orphan.
- Rebuild editable OpenSCAD, FreeCAD and KiCad sources and a parts list twice. Match hashes and isolate four seeded faults.
- Propose two editable organizer variants from a need. Reject one wrong suggestion, keep the human correction and export native parameters, STEP, 3MF and a materials CSV.

### Six demos · [Review all 31 quests](docs/quests.md)

1. **Trace a number** (2026-12-08 to 2026-12-21). Compare a tray and insert. Find the input, unit, tolerance, frame and source behind the gap. Read the remaining open decision in the reference file.
2. **Follow an edit** (2026-12-22 to 2027-01-04). Trace a value to its source, expose an orphan and recover the same outline from an editable file.
3. **Open the files** (2027-01-05 to 2027-01-18). Change a named dimension and compare two editable model exports with a matching board and parts list.
4. **Find the conflict** (2027-01-19 to 2027-02-01). Break one fit check at a time. Locate each fault by ID and distinguish native tool results from parser tests.
5. **Review the correction** (2027-02-02 to 2027-02-15). Inspect a proposed edit, see the tightest section and reject a conflict without changing the original files.
6. **Rebuild elsewhere** (2027-02-16 to 2027-03-01). Pack a reviewed design, reproduce it in a clean folder and reject a changed file. Repeat with a smaller variant.

The last window crosses into March by one day. The organizer is a separate demonstration. The published contracts keep their reference inputs.

## Q2 · Mar–May 2027 · Turn a short brief into a reviewable proposal

An engineer reviews a proposed change to the sensor and sees its effect on the enclosure, board and parts list before accepting it.

- By 31 May, open the editable enclosure and KiCad board in their native tools and reconcile every board reference with the parts list.
- Run the manufacturing rules and four computed fit checks on the reference and compact variant. Reject an incompatible edit without changing the source files.
- Have three newcomers reproduce the example using only the guide.
- Compare motion and assembly assumptions for a folding music stand. Check the same proposal through two independent clients and preserve the editable electronics.

## Q3 · Jun–Aug 2027 · Review sources and costs offline

A reviewer traces the sensor parts list to dated sourcing evidence and compares two offline manufacturing options.

- By 31 August, give each line a dated source and lifecycle status or an explicit gap. Flag missing licenses, stale data and changed catalog entries.
- Compare two offline quote examples against the same revision. Show which manufacturing rules differ and identify any unsupported process.
- Block unsigned or modified payloads in tests. Keep all outbound actions disabled.
- Switch agents mid-revision, reject a stale change and recover offline. Recheck a substitute when a quoted material becomes unavailable.

## Q4 · Sep–Nov 2027 · Reopen a design on another machine

An independent team reopens the sensor package and checks a computed clearance against separately recorded physical evidence.

- By 31 October, compare one predicted clearance with a measured value from the same prototype revision. Record units, method, uncertainty and source. Keep missing evidence marked unmeasured.
- Record any discrepancy as a proposed tolerance change. Preserve the original prediction and rerun the fit report before accepting a revision.
- By 30 November, rebuild the versioned .mcpack on two clean machines, compare hashes and reproduce one seeded fault. Reject tampering before extraction.
- Seek two independent physical sensor builds. Have an outside contributor extend the workflow and report the evidence for each build separately.

## Beyond the quarter plan

- **2029** · Two independent workshops reproduce equivalent products with local substitutions and document the differences.
- **2031** · Transfer a product line to a new supplier and recover a compatible replacement after a part disappears.
- **2036** · A musician can take a folding stand from a backpack constraint to a working object, share the sources and reopen them years later for repair. A company can use the same records across a supply chain.

### 12 months

By 30 November 2027, an independent team should be able to rebuild the MC-ENV-01 environmental sensor files from a pinned package, reproduce a fit conflict and compare the prediction with a documented prototype observation.

- Keep the organizer and card holder as portability examples. Use the sensor to test the full workflow.
- Have three independent reviewers reproduce the sensor hashes and the same deliberate failure on two clean machines.
- Record tool versions, commands, raw results and any discrepancy between predicted and measured fit.
- Two independent builds must each report revision, predicted fit, measured fit, uncertainty and discrepancies. Record shortfalls even when the files reproduce.

A matching hash establishes file reproducibility. Physical validation requires a separate measurement record. Without one, the pilot remains open even if the rebuild passes.

### 3 years

Let a community compare predictions with observations.

- Publish ten benign examples with predictions and separately sourced observations.
- Compare five design families with a common conformance suite.
- Require every unsupported operation to produce a named diagnostic.

### 5 years

Make designs portable across independent tools and teams.

- Two independently maintained readers open the same public fixtures.
- Three teams reproduce a third party’s design history and flag altered evidence.
- Publish version migrations with tests that preserve units and attribution.

## Milestone index

The [original issue map](tanduna/quests.json) uses these anchors. Check [progress](PROGRESS.md) before picking work.

## M1 · Inputs and lineage · Q1

MC-01 supplies the reference. MC-25, MC-51 and MC-60–66 connect its record, explanations, evidence and source IDs.

## M2 · Editable files and rule catalogs · Q1–Q2

MC-64 and MC-68–71 supply editable files. MC-08, MC-75 and MC-76 cover the rule catalog, native checks and manufacturing report.

## M3 · Fit and change review · Q1

MC-72–74 compute fit. MC-77, MC-78 and MC-80 explain and review edits. MC-85 gathers evidence for review.

## M4 · Proposal generation · Q2

MC-67 and MC-81 cover the Q1 budget and range checks. The broader MC-11 and MC-09 goals still need the Q2 sensor pilot.

## M5 · Human review of sourcing · Q3

MC-61 and MC-79 supply catalog provenance. MC-10 tracks the later sourcing handoff. The Q3 comparison stays offline.

## M6 · Portable evidence · Q4

MC-82–87 cover builds, transfer, variants, review and release preparation. MC-83 covers only the archive portion of MC-12. The measured comparison and independent rebuild remain separate targets.
