# When a predicted fit fails

The musician wants a removable insert for a pencil tray. Run these from the repository root after installing this branch with `python -m pip install -e .`.

```sh
matter-commons studio design.compare examples/studio/compare.json
matter-commons studio fit.reconcile examples/studio/feedback.json
```

The second command deliberately exits 1. A 79.4 mm insert passes the analytical rule by 0.2 mm. A **synthetic** observation of a 79.5 mm opening and 79.7 mm insert gives −0.2 mm. Allowing ±0.05 mm on each reading leaves a total interval of −0.3 to −0.1 mm. It stays negative. An interval crossing zero is inconclusive.

The proposed 78.9 mm width assumes the same combined error on the next revision. It compensates for the 0.3 mm worst observed deficit and restores the original 0.2 mm margin. Decide whether that assumption is justified. Copy the proposed object into a new design file to review with `matter-commons organizer --design design.json`. Keep the old observation with its original revision. A new part needs a new observation.

For a real record use kind `measured` only with actual readings, instrument, source, uncertainty per reading, unit and the SHA-256 revision returned by `fit.check`. These labels are user declarations. The tool cannot verify the instrument. This check covers width alone.

The Python API is `matter_commons.studio.calculate(operation, **inputs)`. The CLI accepts a JSON object by file or stdin (`-`). Use `{"design": ...}` for fit.check. Exit 0 indicates the requested check passed or a comparison includes a passing candidate, 1 a failed or inconclusive check, 2 invalid input. No design is changed.

## Reopen the prototype

`examples/studio/accepted.json` illustrates a person choosing the correction. Run `matter-commons studio prototype.export examples/studio/accepted.json --out prototype` with a fresh destination. Keep design.json and the editable organizer.scad with both STEP solids, the two-part organizer.3mf and dimensions.json. Change the input and regenerate to keep the files in sync. The side-by-side layout is for inspection. STEP files each use a local origin.

The tray and insert are open-ended channels. Depth, height, wall and layout spacing are illustrative assumptions in mm. Only the width has a tolerance check. A closed mesh establishes neither printability on any particular machine nor physical fit.

On Linux with OpenSCAD and FreeCAD Python modules installed, inspect your own trusted export with `PYTHONPATH=/usr/lib/freecad/lib /usr/bin/python3 scripts/check_prototype.py prototype`. It checks solid counts, dimensions, volumes and the inner span halfway along each channel at mid-height. This single section cannot establish clearance along the entire channel. Never run an untrusted CAD script.

## What if the requested material is unavailable?

Run `matter-commons studio quote.draft examples/studio/offers.json`. The unselected comparison exits 1. The shops, availability and costs are invented examples in US cents. North has no stock. West appears inexpensive but its wider variation makes the worst gap −0.3 mm. The checker keeps the larger of each design tolerance and the shop assumption.

East costs 1,120 cents for one set and 8,800 for 25. South costs 3,200 and 8,000 respectively. These are setup plus quantity times the price per set. Freight and tax are unknown. The comparison says nothing about material performance.

To select a scenario for a private draft, add `"choose": "East"` to a copy of the top-level object and rerun. The selected material is explicit. The proposal cannot authorize transmission. No network, quote submission or order path exists.

## Give each reviewer only what they need

```sh
matter-commons studio packet.export examples/studio/workshop.json --out workshop
matter-commons verify-packet workshop
```

A workshop receives the two neutral solids, OpenSCAD, 3MF, BOM, dimensions, editable input, assumed fit and request draft. Review source labels before sharing. The comparison, competitors and prices stay local. The design file holds the original nominal data. The fit file describes the selected shop scenario and can carry wider tolerances.

Change `view` in a copy to `cost` for quantities and selected totals only, or `run` for quantity options and materials without pricing. Each view includes a Markdown guide and versioned SHA-256 manifest. These are offline files for a reviewer with or without MCP. No files are sent. A local comparison with the manifest detects drift. It provides no signature or trust guarantee. Never execute untrusted files.

## Replay in a browser

Run `matter-commons workbench review.html` on this branch and open the file offline. The five steps replay the wrong suggestion, correction, synthetic readings, estimated redesign and offline quotes above. Use **Nest pieces** to inspect the arrangement. Expand the evidence to see the numbers behind each decision.

Select a shop and view before saving a ZIP. The quantity selector compares totals. Each ZIP retains all three quantities. The page contains the full demonstration, so share only the selected ZIP after checking its contents. This is a guided example with precomputed local results. Custom designs and agent replies use [the local API or CLI](agent.md).

## Rebuild as a recipient

Use a trusted copy of this branch on a clean machine. Unpack a workshop ZIP into a new folder named `received` without running its scripts. From outside that folder, run

```sh
matter-commons verify-packet received
matter-commons rebuild-packet received --out rebuilt
```

The first command checks inventory and hashes. The second uses a single verified snapshot. It regenerates all ten workshop files from design.json and the selected material, quantities and shop tolerance in the manifest. It checks every byte, including the quote request, fit report, materials list and guide. Only the six design artifacts are written to a separate folder. An unknown or missing generator version stops replay. Older packets need a fresh export. The received OpenSCAD file is treated as data. If a changed STEP has a matching updated manifest, simple verification may pass while regeneration reports drift and exits 1. A bad invocation exits 2.

The cost and run views exclude the design. The receiver cannot reproduce private pricing or validate a supplier’s capabilities. This replay checks digital artifacts only, cannot authenticate the original design, and does not count as an independent physical build.
