"""Typeset the edited manuscript against the release results with ReportLab 4.4.9."""

import json, csv
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as C
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

for f, path in [("I", "400Regular"), ("B", "700Bold")]:
    pm.registerFont(TTFont(f, "docs/fonts/Inter_" + path + ".ttf"))
c = Canvas("dist/GridSense_Report.pdf", pagesize=(595, 842))
c.setTitle("GridSense AI | When oil sensors disagree")
c.setAuthor("GridSense AI • AI-assisted technical study")
ink = "#132e40"
green = "#2f5fa7"
grey = "#495f70"
pale = "#e4efff"
s = json.loads(Path("dist/results.json").read_text())


def text(x, y, t, size=10, f="I", color=ink):
    c.setFont(f, size)
    c.setFillColor(C(color))
    c.drawString(x, y, t)


def box(x, y, w, h, color):
    c.setFillColor(C(color))
    c.rect(x, y, w, h, fill=1, stroke=0)


def table(head, rows, widths):
    global y
    y -= 5
    for j, r in enumerate([head] + rows):
        box(44, y - 18, 507, 23, ink if not j else ("#eef4f6" if j % 2 else "#f8fafb"))
        x = 53
        for a, w in zip(r, widths):
            text(
                x,
                y - 10,
                str(a),
                9.2,
                "B" if not j or x == 53 else "I",
                "#ffffff" if not j else ink,
            )
            x += w
        y -= 23
    y -= 10


def insert(name):
    global y
    if name == "offsets":
        table(["Input shift","Flags","Heat MAE","Checked MAE","Coverage"],[
        ["Unchanged","18","0.527","0.526","93.5%"],
        ["Top +1 °C","301","0.913","0.869","86.4%"],
        ["Top +2 °C","1,057","1.535","0.800","80.9%"],
        ["Top −2 °C","881","1.333","0.854","79.2%"],
        ["Top +3 °C","1,352","2.212","0.645","90.2%"],
        ["Top ramp","321","0.976","0.821","84.6%"],
        ["Both +2 °C","39","1.535","1.564","42.0%"]],[130,65,90,115,90])
    if name == "uncertainty":
        table(["Method","Coverage","Mean width °C","Score °C"],[
        ["Fixed October","93.46%","2.816","3.637"],
        ["Rolling 168","89.80%","2.419","3.784"]],[155,110,130,90])
    if name == "headline":
        for i, (v, label) in enumerate(
            [
                ("0.707 °C", "Selected ridge MAE"),
                ("0.527 °C", "Heat balance MAE"),
                ("85.6%", "Interval coverage"),
            ]
        ):
            x = 44 + 172 * i
            box(x, y - 78, 163, 73, ink if i == 0 else pale)
            text(x + 11, y - 40, v, 21, "B", "#ffffff" if i == 0 else green)
            text(x + 11, y - 61, label, 9.6, "I", "#ffffff" if not i else ink)
        y -= 100
    if name == "dataset":
        table(
            ["Measured channel", "Min", "Median", "Max"],
            [
                ["Top oil (°C)", "3.83", "23.20", "38.86"],
                ["Ambient (°C)", "−19.58", "9.02", "25.97"],
                ["Current (A)", "8.41", "27.59", "75.10"],
            ],
            [191, 100, 100, 100],
        )
    if name == "split":
        table(
            ["Period", "Purpose", "Complete windows"],
            [
                ["January – August", "Fit", "5,688"],
                ["September", "Select", "708"],
                ["October", "Calibrate", "732"],
                ["November – December", "Evaluate", "1,392"],
            ],
            [195, 130, 160],
        )
    if name == "ranking":
        text(
            44,
            y,
            "Absolute error in °C    /    Shorter bars indicate less error",
            10,
            "B",
            grey,
        )
        y -= 23
        text(171, y, "September", 9, "B", grey)
        text(366, y, "November – December", 9, "B", green)
        y -= 21
        for k in s["test"]:
            text(44, y, k, 9.8, "B")
            for a, key, col in [(171, "validation", "#8ca2b1"), (366, "test", green)]:
                v = s[key][k]["mae"]
                box(a, y, 131 * v, 9, col)
                text(a + 133, y, f"{v:.3f}", 9, "B", col if key == "test" else grey)
            y -= 21
        y -= 2
    if name == "paired":
        table(
            ["Paired MAE difference", "Mean °C", "95% interval °C"],
            [
                ["Trend − persistence", "−0.015", "[−0.100, +0.071]"],
                ["Thermal − trend", "−0.018", "[−0.026, −0.010]"],
                ["Heat − persistence (exploratory)", "−0.195", "[−0.261, −0.131]"],
            ],
            [237, 97, 160],
        )
    if name == "stress":
        table(
            ["Input", "Accepted", "Trend MAE °C", "Coverage"],
            [
                [
                    k.replace(" C", " °C"),
                    v["accepted"],
                    f"{v['Trend ridge']:.3f}" if v["accepted"] else "—",
                    f"{100*v['coverage']:.1f}%" if v["accepted"] else "—",
                ]
                for k, v in s["stress"].items()
            ],
            [155, 90, 130, 119],
        )
    if name == "trace":
        d = list(csv.DictReader(open("docs/forecasts.csv")))[-28:-3]
        text(
            44, y, "Top oil in °C    /    30–31 December, by target hour", 10, "B", grey
        )
        y -= 12

        def Y(v):
            return y - 140 + (float(v) - 10) * 11

        for j in [10, 13, 16, 19, 22]:
            box(70, Y(j), 476, 0.6, "#cedee4")
            text(44, Y(j) - 4, str(j), 9, "I", grey)
        for k, col in [("Trend ridge", green), ("measured", ink)]:
            c.setStrokeColor(C(col))
            c.setLineWidth(2)
            for i in range(24):
                c.line(70 + i * 19.8, Y(d[i][k]), 70 + (i + 1) * 19.8, Y(d[i + 1][k]))
            c.setFillColor(C(col))
            c.circle(545, Y(d[-1][k]), 3, fill=1, stroke=0)
        y -= 157
        for i, h in enumerate(["20:00", "02:00", "08:00", "14:00", "20:00"]):
            text(57 + 117 * i, y, h, 9, "I", grey)
        y -= 22
        text(69, y, "Measured oil", 10, "B", ink)
        text(182, y, "Rolling six-hour forecast", 10, "B", green)
        y -= 22


for i, page in enumerate(Path("docs/report.md").read_text().split("---\n"), 1):
    box(0, 833, 595, 9, green)
    text(44, 790, "GRIDSENSE   /   AI", 11, "B", green)
    text(367, 790, "TRANSFORMER RESEARCH     /     02", 9, "B", grey)
    box(44, 773, 507, 0.8, "#cbdce1")
    y = 729
    for line in page.strip().splitlines():
        if line.startswith("# "):
            text(44, y, line[2:], 32 if i == 1 else 26, "B")
            y -= 34
        elif line.startswith("## "):
            y -= 7
            text(44, y, line[3:], 14, "B", green)
            y -= 21
        elif line.startswith("@"):
            insert(line[1:])
        elif line.startswith("! "):
            box(44, y - 10, 507, 32, pale)
            text(53, y + 1, line[2:], 11.3, "B", green)
            y -= 30
        else:
            sz = 9.6 if i == 11 else 10.6
            for row in simpleSplit(line, "I", sz, 505):
                text(44, y, row, sz)
                y -= sz * 1.48
            y -= 10
    print(i, round(y))
    box(44, 52, 507, 0.8, "#cbdce1")
    text(
        44,
        32,
        "GridSense AI     /     Technical report     /     December 2026",
        9,
        "I",
        grey,
    )
    text(512, 32, f"{i:02}   /   11", 9, "B", green)
    c.showPage()
c.save()
