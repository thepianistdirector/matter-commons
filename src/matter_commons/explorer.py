"""Write a self-contained, offline review of the bundled example."""

import json
from pathlib import Path

from .organizer import drawing, example, review


def cases():
    for tick in range(780, 811):
        whole, tenth = divmod(tick, 10)
        width = f"{whole}.{tenth}" if tenth else str(whole)
        design = example()
        if width != "79":
            design["insert"].update(width=width, source="Contributor edit")
        result = review(design)
        if result["ok"]:
            result["drawing"] = drawing(result)
        yield result


def run(args):
    data = json.dumps(list(cases()), ensure_ascii=False, sort_keys=True).replace("<", r"\u003c")
    try:
        with Path(args.path).open("x", encoding="utf-8", newline="\n") as page:
            page.write(HTML.replace("__CASES__", data))
    except OSError as exc:
        print(f"EXPORT_ERROR: {exc}")
        return 1
    print(f"Open {args.path} in your browser. No connection required.")
    return 0


HTML = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Desk organizer · Matter Commons</title>
<style>
*{box-sizing:border-box}
body{margin:0;color:#183934;background:#f6f6f0;font:16px/1.5 system-ui,sans-serif}
main{max-width:1060px;margin:auto;padding:32px 24px}
header,.row,nav{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
header{border-bottom:1px solid #cdd8d1;padding-bottom:18px}
small,header,label{font:600 12px/1.6 monospace;letter-spacing:1px;text-transform:uppercase}
h1{font:normal clamp(34px,5vw,56px)/1.04 Georgia,serif;letter-spacing:-.04em;margin:36px 0 12px}
p{margin:0 0 20px}
section{display:grid;grid-template-columns:1.3fr 1fr;gap:22px;margin:28px 0}
article,aside{border:1px solid #cedad4;border-radius:16px;padding:24px;background:white}
article{display:flex;flex-direction:column;justify-content:space-between;background:#e9f0eb}
svg{width:100%;display:block}
output{font-size:23px;font-weight:600}
input{display:block;width:100%;margin:18px 0 4px;accent-color:#136759;height:26px}
button{border:1px solid #bdcec9;background:white;border-radius:8px;padding:10px 12px;
 font:inherit;font-size:14px;cursor:pointer;color:#183934}
button:hover{border-color:#136759}
button[aria-pressed=true],.save{background:#155f53;color:white}
button:disabled{cursor:default;background:#edf0ed;color:#66726e;border-color:#d9dfdb}
nav{justify-content:start;margin:18px 0;gap:6px}
strong{font-size:26px;line-height:1.2}
#answer{background:#daf2e9;border-radius:10px;padding:18px;margin:16px 0}
#answer.bad{background:#ffe5da;color:#842f18}
#math{margin:6px 0;font-variant-numeric:tabular-nums}
#reason{font-size:14px;min-height:42px;margin:0}
footer{font-size:14px;max-width:760px}
@media(max-width:760px){section{grid-template-columns:1fr}main{padding:16px}article,aside{padding:16px}}
</style>
<main>
<header><b>◩ &nbsp; Matter Commons</b><span>01 / Desk organizer</span></header>
<h1>Will the insert still fit?</h1>
<p>Keep the tray fixed. Change the width of the insert. Both pieces can vary by ±0.2 mm.</p>
<section>
<article>
<div class="row"><small>Two pieces · top view</small><small>mm</small></div>
<svg viewBox="0 0 480 310" role="img" aria-label="A removable insert above a tray. Width difference magnified.">
<defs>
 <pattern id="grid" width="16" height="16" patternUnits="userSpaceOnUse">
 <circle cx="2" cy="2" r="1" fill="#c9d8cf"/></pattern>
</defs>
<rect y="15" width="480" height="280" fill="url(#grid)"/>
<g stroke="#4c7665" stroke-dasharray="4 4"><path d="M58 30V278M422 30V278"/></g>
<rect x="38" y="139" width="404" height="121" rx="16" fill="#c8ddd0" stroke="#295e52" stroke-width="2"/>
<rect x="58" y="159" width="364" height="81" rx="7" fill="#f6f6f0" stroke="#295e52"/>
<rect id="piece" y="40" height="72" rx="8" fill="#155f53"/>
<g text-anchor="middle" font-size="16" font-weight="600">
 <text id="max" x="240" y="82" fill="white"></text>
 <text id="opening" x="240" y="206" fill="#183934"></text>
</g>
<path d="M58 274v12m0 -6H422m0 -6v12" stroke="#295e52" fill="none"/>
</svg>
<div><b>Read the dotted lines</b><br>They mark the narrowest opening. The difference in widths is magnified for clarity.</div>
</article>
<aside>
<div class="row"><label for="width">Insert width</label><output id="value" for="width"></output></div>
<input id="width" type="range" min="78" max="81" step="0.1" value="79">
<div class="row"><small>78 mm</small><small>81 mm</small></div>
<nav aria-label="Examples"><button data-tick="10">Start</button><button data-tick="18">Widen</button>
<button data-tick="14">Correct</button></nav>
<div id="answer" aria-live="polite">
<small>FIT-01 / Worst total gap</small><br>
<strong id="status"></strong><div id="math"></div><p id="reason"></p>
</div>
<div class="row"><button id="json" class="save">Save design JSON</button>
<button id="svg">Save drawing SVG</button></div>
</aside>
</section>
<footer><b>Source</b> · Example assumptions along tray-x, with an 80 mm tray opening. The insert width
is a contributor edit when changed. Zero gap passes this width check. Depth, motion and material are unchecked.
All 31 cases were calculated by the Python engine. Reopen a saved file with
<code>matter-commons organizer --design design.json</code>.</footer>
</main>
<script id="cases" type="application/json">__CASES__</script>
<script>
const el = id => document.getElementById(id);
const cases = JSON.parse(el('cases').textContent);
const slider = el('width');
let current;
function update() {
  const index = Math.round(slider.valueAsNumber * 10) - 780;
  current = cases[index];
  const width = current.design.insert.width;
  const wide = (Number(width) + Number(current.design.insert.tolerance)).toFixed(1);
  const length = 364 - Number(current.gap_mm) * 28;
  el('piece').setAttribute('width', length);
  el('piece').setAttribute('x', (480 - length) / 2);
  el('piece').setAttribute('fill', current.ok ? '#155f53' : '#a73a20');
  el('value').textContent = width + ' mm';
  el('max').textContent = 'Insert, max ' + wide + ' mm';
  el('answer').classList.toggle('bad', !current.ok);
  el('status').textContent = (current.ok ? 'Fits' : 'Conflict') + ' · ' + current.gap_mm + ' mm';
  const tray = current.design.tray;
  const narrow = (Number(tray.width) - Number(tray.tolerance)).toFixed(1);
  el('opening').textContent = 'Tray opening, min ' + narrow + ' mm';
  el('math').textContent = narrow + ' mm − ' + wide + ' mm';
  el('reason').textContent = current.ok ? 'The widest insert stays within the opening.' :
    'The insert can be too wide. Reduce its width to ' + current.max_insert_mm + ' mm or less.';
  for (const button of document.querySelectorAll('[data-tick]')) {
    button.setAttribute('aria-pressed', String(Number(button.dataset.tick) === index));
  }
  el('json').disabled = el('svg').disabled = !current.ok;
}
function save(name, type, content) {
  if (!current.ok) return;
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([content], {type}));
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
el('json').onclick = () => save('design.json', 'application/json', JSON.stringify(current.design, null, 2));
el('svg').onclick = () => save('fit.svg', 'image/svg+xml', current.drawing);
slider.oninput = update;
for (const button of document.querySelectorAll('[data-tick]')) {
  button.onclick = () => { slider.value = (780 + Number(button.dataset.tick)) / 10; update(); };
}
update();
</script>
</html>
"""
