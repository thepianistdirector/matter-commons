"""Pack a complete, replayable organizer example into a single offline page."""

import base64
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .organizer import example
from .records import resize, revision
from .studio import calculate


def archive(files):
    buffer = BytesIO()
    with ZipFile(buffer, "w") as output:
        for name, contents in sorted(files.items()):
            entry = ZipInfo(name)
            entry.create_system = 3  # Unix regular file, private to the recipient.
            entry.external_attr = 0o100600 << 16
            output.writestr(entry, contents, compress_type=ZIP_DEFLATED)
    return base64.b64encode(buffer.getvalue()).decode()


def demo():
    first = example()
    proposals = [
        calculate("agent.preview", design=first, proposal={
            "base": revision(first), "insert_width_mm": width, "reason": "More pencil space",
        }) for width in ("79.8", "79.4")
    ]
    correction = proposals[1]
    design = resize(first, correction["diff"]["insert.width"][1],
                    correction["diff"]["insert.source"][1])
    observed = calculate("fit.reconcile", design=design, observation={
        "revision": correction["revision"], "kind": "synthetic", "unit": "mm",
        "opening": "79.5", "insert": "79.7", "uncertainty": "0.05",
        "source": "Synthetic failed fit", "instrument": "Simulated gauge",
    })
    updated = resize(design, observed["proposal"]["insert"]["width"], "Human example accepting 78.9 mm")

    def offer(shop, material, tolerance, setup, price):
        return dict(shop=shop, material=material, available=True, width_tolerance_mm=tolerance,
                    setup_cents=setup, set_cents=price)

    job = dict(design=updated, material="Cork", quantities=[1, 25, 100], offers=[
        {"shop": "North", "available": False, "material": "Cork"},
        offer("West", "PLA", "0.7", 1500, 210),
        offer("East", "PLA", "0.25", 800, 320),
        offer("South", "PETG", "0.3", 3000, 200),
    ])
    quote = calculate("quote.draft", **job)
    packets = {
        o["shop"]: {view: archive(calculate("packet.export", **job, choose=o["shop"], view=view))
                    for view in ("workshop", "cost", "run")}
        for o in quote["options"] if "reason" not in o
    }
    return {
        "steps": [
            *proposals,
            {"gap_mm": observed["observed_gap_mm"], "kind": observed["observation"]["kind"]},
            calculate("fit.check", design=updated),
        ],
        "quote": quote, "packets": packets, "feedback": observed,
        "decisions": {shop: calculate("quote.draft", **job, choose=shop) for shop in packets},
    }


def run(args):
    data = json.dumps(demo(), ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    html = Path(__file__).with_name("workbench.html").read_text(encoding="utf-8")
    try:
        with Path(args.path).open("x", encoding="utf-8", newline="\n") as dest:
            dest.write(html.replace("__DATA__", data))
    except OSError as exc:
        print(f"EXPORT_ERROR: {exc}")
        return 1
    print(f"Open {args.path} offline. All observations and offers are illustrative.")
    return 0
