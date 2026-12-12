# Will the insert fit?

Use Python 3.11+ in a fresh environment on Linux or macOS. From the repository root on this branch, run `python -m pip install -e .`. This example runs offline after installation.

## Try it in a browser

Run `matter-commons explore organizer.html` and open the new file locally. Choose **Widen** to see the conflict and **Correct** to recover. The slider compares 31 widths from 78 to 81 mm. The diagram exaggerates the difference and labels both limiting values. Save the corrected design or drawing. Replay a downloaded JSON file with `matter-commons organizer --design design.json`.

The self-contained page carries results from the Python engine and works offline. The CLI accepts other widths and custom tolerances.

## Repeat from the terminal

1. Run `matter-commons organizer`. The example tray has an 80 mm opening. The insert is 79 mm wide. Each width may vary by ±0.2 mm. At their limits the pieces leave 0.6 mm total space.
2. Try `matter-commons organizer --insert 79.8`. The widest insert reaches 80 mm. The opening can be as small as 79.8 mm. Expect `CLEARANCE_CONFLICT`, −0.2 mm and exit 1. The largest nominal width allowed by this rule is 79.6 mm.
3. Run `matter-commons organizer --insert 79.4 --out review`. Expect 0.2 mm. Open `review/fit.svg` in a browser and inspect `review/report.json` for the full input and decision.
4. Send only `design.json` to another folder. Run `matter-commons organizer --design review/design.json --out replay` from the original folder or adjust the input path to its new location. Compare with `diff -r review replay`. Identical input should reproduce all three files. Use a new output name each time.

## File contract

Version 1 stores the tray opening and insert width along a single shared axis, `tray-x`. Each piece has a positive `width`, a smaller nonnegative symmetric `tolerance` and a printable `source` of 1–40 characters. Use decimal strings in mm with up to three places on each side of the point. Label edited inputs with their source. An explicit insert override records “Contributor edit” and leaves the original file alone. To preserve a specific source, edit the JSON copy directly.

FIT-01 requires the narrowest opening minus the widest insert to be at least zero. Add `--json` to inspect diagnostics. Validation failures and conflicts exit 1 without exporting. Existing destinations are refused. The drawing shows a single section. Values are analytical assumptions. Depth, sliding motion, materials, manufacturing and physical performance are unchecked.
