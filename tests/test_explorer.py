import json
import re

from matter_commons.cli import main
from matter_commons.organizer import review


def test_offline_explorer_uses_the_same_checks(tmp_path):
    page = tmp_path / "review.html"
    assert main(["explore", str(page)]) == 0
    html = page.read_text()
    assert "<script src" not in html
    data = json.loads(re.search(r'<script id="cases" type="application/json">(.*?)</script>', html)[1])
    cases = {entry["design"]["insert"]["width"]: entry for entry in data}
    assert len(cases) == 31
    for case in cases.values():
        expected = review(case["design"])
        assert case["gap_mm"] == expected["gap_mm"]
        assert case["ok"] == expected["ok"]
        assert bool(case.get("drawing")) == case["ok"]
    assert [cases[w]["gap_mm"] for w in ["79", "79.8", "79.4"]] == ["0.6", "-0.2", "0.2"]
    assert main(["explore", str(page)]) == 1
    assert page.read_text() == html


def test_all_slider_steps_survive_low_precision():
    from decimal import localcontext
    from matter_commons.explorer import cases

    with localcontext() as ctx:
        ctx.prec = 2
        steps = list(cases())
    widths = [step["design"]["insert"]["width"] for step in steps]
    assert len(set(widths)) == 31
    assert widths[16] == "79.6" and steps[16]["gap_mm"] == "0"
    assert [step["ok"] for step in steps] == [i <= 16 for i in range(31)]
