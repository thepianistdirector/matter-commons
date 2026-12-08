# Industrial Environmental Sensor Reference (`MC-ENV-01`, rev `1.0.0`)

Machine-readable source of truth: [`spec.json`](spec.json).

## Purpose

Reference industrial temperature/humidity/pressure telemetry node used to prove Matter Commons v0.1 end-to-end: formal specification, units/tolerances and design lineage, parametric enclosure CAD generation, KiCad PCB/BOM export, and automated board-to-case fit verification.

## Mechanical & Electrical Baseline

- **Enclosure:** CNC 6061-T6 aluminum, `96.0 x 64.0 x 34.0 mm` (±0.15 mm), `3.0 mm` nominal walls, 4x M3 bosses on `74.0 x 44.0 mm` pitch, `Ø16.2 mm` M12-A 4-pin bulkhead cutout.
- **PCB:** 4-layer FR-4, `84.0 x 52.0 x 1.6 mm`, 4x `Ø3.2 mm` mounting holes on `74.0 x 44.0 mm` pitch, `>= 2.0 mm` worst-case wall clearance (`3.0 mm` nominal), `>= 0.5 mm` copper-to-edge clearance.
- **Power & I/O:** `18–30 VDC` (`24 VDC` nominal), `<= 1.5 W`, isolated RS-485 Modbus RTU, `-20 °C` to `+70 °C` operating range.

## Unresolved Requirements

- **`REQ-ENV-010`:** Conformal coating chemistry and hard-anodize finish depend on site-specific corrosive exposure and remain explicitly unresolved pending deploying-engineer selection.

## Scope Boundary (Regulated Certification Excluded)

This reference design explicitly **excludes regulated certification and safety-critical compliance signoff** (UL, CE, FDA, ATEX, IEC 61508). Formal certification remains the responsibility of licensed engineers and accredited testing laboratories.

## Required Physical Verification (`not_run`)

Simulation and automated fit/DFM checks do not substitute for physical testing. Before production claims, a built prototype must pass:

1. **`PT-01`** — CMM/caliper dimensional & M3 assembly fit verification.
2. **`PT-02`** — IP65 dust and water jet ingress verification.
3. **`PT-03`** — `-20 °C` to `+70 °C` thermal soak and accuracy bench test.
4. **`PT-04`** — `18–30 VDC` power rail and RS-485 communication bench test.

## Validation

```bash
matter-commons validate-spec specs/env-sensor-v1/spec.json
```
