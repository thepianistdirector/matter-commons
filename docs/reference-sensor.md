# Reading the reference sensor

[MC-ENV-01](../specs/env-sensor-v1/SPEC.md) describes a proposed monitor for temperature, humidity and pressure at an industrial site. It would report readings to another system. No specific installation site has been selected in the [source file](../specs/env-sensor-v1/spec.json).

Use this example to see what a reviewer can learn from a written requirement. A measurable check tells us what to compare. It does not tell us whether a physical device passed. All four physical tests in the reference record are unrun.

## How much space is available?

**REQ-ENV-001** sets the length of the outer case. The drawing and the file need to describe the same envelope.

**REQ-ENV-011** sets the width. A change here can reduce room for the board even when the length stays the same.

**REQ-ENV-012** sets the height. A plan view alone cannot tell a reviewer whether the lid will close.

**REQ-ENV-002** describes the wall thickness. A thicker wall leaves less space inside a case with fixed outer dimensions.

**REQ-ENV-003** sets the gap between board and wall. The important comparison is the largest allowed board inside the smallest allowed opening.

## What must line up?

**REQ-ENV-004** describes the horizontal spacing of the mounting points. The board and case need matching positions.

**REQ-ENV-013** describes the other direction. Matching the horizontal spacing alone can still leave holes out of line.

**REQ-ENV-005** describes the opening for a connector. The opening size and the connector position are separate things to check.

**REQ-ENV-009** reserves space between the board’s copper features and its edges and mounting holes. This gap is different from the space around the board.

## What else should a reviewer ask?

**REQ-ENV-006** sets a power budget and the supply range it covers. A budget is a design limit, distinct from a recorded measurement.

**REQ-ENV-008** describes the data connection and a protection rating. The written target still needs independent evidence.

**REQ-ENV-007** gives the low end of the temperature range. Component and seal records both matter here.

**REQ-ENV-014** gives the high end. A record that covers the cold end can still fall short at the warm end.

**REQ-ENV-010 — Unresolved.** The finish depends on conditions at the eventual site. The record explains why the choice is open. Keep that uncertainty visible when sharing a design.
