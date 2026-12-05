"""Generate the poster artwork. Run from any directory with Python 3 and Pillow."""
from pathlib import Path
from xml.sax.saxutils import escape
from itertools import groupby
import math
from PIL import Image
import csv

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "inputs"
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)
BLUE, MAIZE, WHITE = "#00274c", "#ffcb05", "#ffffff"
INK, MUTED, RULE = "#102d43", "#486072", "#c3cfd2"
TEAL, LIGHT = "#007b78", "#eff4f3"

def text(x, y, s, size=18, color=INK, weight=400, align="start"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{align}">{escape(str(s))}</text>'

def path(d, stroke, width=2, fill="none", extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'

def rect(x,y,w,h,fill):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'

def dot(x,y,r,fill):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'

def save(name,w,h,title,parts):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Arial, Helvetica, sans-serif" role="img"><title>{escape(title)}</title>\n'
    (OUT / (name + ".svg")).write_text(svg + "\n".join(parts) + "\n</svg>\n")

def routes():
    # Each quadratic curve starts at the given angle to the horizontal.
    # Reflecting it about the row exchanges clockwise and counterclockwise.
    parts = []
    for center, sign, label in [(126,-1,"Clockwise"), (380,1,"Counterclockwise")]:
        parts.append(text(center,22,label,19,BLUE,700,"middle"))
        gap = 76
        y = 165 if sign == -1 else 48
        left, right = center-gap, center+gap
        parts.append(path(f"M{left} {y}H{right}", RULE, 1, extra='stroke-dasharray="3 4"'))
        parts.append(rect(center-6,y-7,12,14,"#85919a"))
        for angle,extra in [(70.71,""),(60,'stroke-dasharray="7 4"')]:
            rise = gap*math.tan(math.radians(angle))
            parts.append(path(f"M{left} {y} Q{center} {y+sign*rise:.1f} {right} {y}",BLUE,2.5,extra=extra))
            apex=y+sign*rise/2
            parts.append(path(f"M{center-5} {apex-3.6:.1f} l7 3.6 -7 3.6z","none",0,BLUE))
        parts.extend([dot(left,y,4.2,BLUE),dot(right,y,4.2,BLUE)])
    parts.extend([path("M74 194h34",BLUE,2.5),text(117,200,"70.71°",17),
                  path("M230 194h34",BLUE,2.5,extra='stroke-dasharray="7 4"'),text(273,200,"60°",17),
                  rect(359,188,10,13,"#85919a"),text(377,200,"Pillar",17)])
    save("route-study",506,210,"Two rightward routes at two start angles",parts)

def window_method():
    # Each anchor starts a 33-frame window: one initial latent, then a
    # latent per four frames. The upper branch is the pretraining objective;
    # the lower branch uses the same frozen token in the course experiment.
    parts = []
    def arrow(d, x, y):
        parts.extend([path(d, MUTED, 1.7), path(f"M{x-5} {y-3.6} L{x} {y} L{x-5} {y+3.6}", MUTED, 1.7)])
    parts.extend([text(6,26,"Video window",19,INK,700),
                  text(6,105,"33 RGB frames",17,MUTED)])
    for i in range(9):
        parts.append(rect(7+i*11,49,8,26,BLUE if i==0 else "#97aabb"))
    arrow("M113 62H156",156,62)
    parts.extend([text(167,26,"Wan video VAE",19,INK,700),
                  text(167,105,"9 latent steps",17,MUTED)])
    for i in range(9):
        parts.append(rect(168+i*12,54,9,16,MAIZE if i==0 else "#58778a"))
    arrow("M287 62H323",323,62)
    parts.extend([text(336,26,"Motion encoder",19,INK,700),
                  rect(336,42,167,39,"#e3eaed"),
                  text(419,67,"Causal Transformer",16,BLUE,600,"middle"),
                  text(336,105,"Reads steps in order",17,MUTED)])
    arrow("M510 62H543",543,62)
    parts.extend([rect(552,41,115,42,BLUE),text(609,67,"1 token",20,WHITE,700,"middle"),
                  text(609,105,"768 values",17,MUTED,400,"middle")])
    parts.append(path("M667 62H697 M697 30V92",MUTED,1.7))
    for y in (30,92):
        arrow(f"M697 {y}H724",724,y)
    parts.extend([text(736,25,"Training · decoder",17,BLUE,700),
                  text(736,47,"Anchor + token → later latents",16,INK),
                  text(736,88,"Evaluation · linear probe",17,BLUE,700),
                  text(736,110,"Frozen token → motion label",16,INK)])
    save("window-method",990,122,"From a 33-frame window to a motion token",parts)

def embedding():
    # The share supplies a rendered comparison, not coordinates. Carry its
    # original coloured marks forward as SVG silhouettes; never invent points.
    rgb = Image.open(IN/"tsne-source.png").convert("RGB")
    assert rgb.size==(1408,704), "Expected the supplied two-panel plot"
    pixels=rgb.load()
    palette={(31,119,180):"#2f65a7",(44,160,44):"#00827d",
             (214,39,40):"#ad4436",(255,127,14):"#dc8b16"}
    # Source-pixel bounds shared by both maps. Keep all data marks and
    # crop the neutral frame, original titles and original legend below.
    left, top, right, bottom = 25, 82, 679, 596
    width, height = right - left, bottom - top
    gap, padding, heading = 22, 4, 62
    parts = []
    for side, name in enumerate(("MotionMEM", "Pooled Wan")):
        x_offset = padding + side * (width + gap)
        parts.append(text(x_offset + width / 2, 43, name, 48, INK, 700, "middle"))
        marks = {color: [] for color in palette}
        for y in range(top, bottom):
            row = (pixels[side * 704 + x, y] for x in range(left, right))
            x = left
            for color, run in groupby(row):
                length = sum(1 for _ in run)
                if color in marks:
                    marks[color].append(f"M{x} {y}h{length}v1h-{length}z")
                x += length
        parts.append(f'<g transform="translate({x_offset - left},{heading - top})">')
        for color, runs in marks.items():
            parts.append(f'<path fill="{palette[color]}" d="{" ".join(runs)}"/>')
        parts.append("</g>")
    save("embedding", 2 * (width + padding) + gap, height + heading + padding,
         "MotionMEM and pooled Wan t-SNE maps of the same motion windows", parts)


def probe():
    p = []
    x0, x1 = 0, 349
    def axis(v): return x0+(x1-x0)*v/100
    rows = [row for row in csv.DictReader((IN/"probes.csv").read_text().splitlines())
            if row["target"] == "Eight-way"]
    for i,row in enumerate(rows):
        y = 22+i*54
        lo,z,hi = [float(row[k]) for k in ("linear_lo","linear","linear_hi")]
        assert 0<=lo<=z<=hi<=100
        p += [text(0,y,row["feature"],17,INK,600),text(x1,y,f"{z:.1f}%",17,INK,600,"end"),
              rect(0,y+7,axis(z),11,"#99afbb" if i else "#537687"),
              path(f"M{axis(lo)} {y+12.5}H{axis(hi)} M{axis(lo)} {y+8}v9 M{axis(hi)} {y+8}v9",INK,1.8),
              path(f"M{axis(12.5)} {y+4}v18",INK,1.4,extra='stroke-dasharray="3 2"')]
    p += [path(f"M0 160H{x1}",RULE,1),text(0,180,"0",15,MUTED),
          text(x1/2,180,"Accuracy (%)",15,MUTED,400,"middle"),text(x1,180,"100",15,MUTED,400,"end")]
    save("probe",350,184,"Eight-way linear probe with 95% episode-bootstrap intervals",p)

def probe_charts():
    # The paired panels share axis bounds, colors and the ordering of features.
    colors = {"MotionMEM": "#216a9b", "Pooled Wan": "#c7671c", "DINOv2": "#368055"}
    targets = ("Eight-way", "Direction", "Turn", "Start angle")
    with (IN / "probes.csv").open() as stream:
        rows = {(row["target"], row["feature"]): row for row in csv.DictReader(stream)}
    x0, x1 = 59, 240
    def axis(percent):
        return x0 + (x1 - x0) * percent / 100

    for field, title in (("knn", "20-neighbor accuracy"), ("linear", "Linear probe accuracy")):
        parts = []
        for tick in (0, 50, 100):
            x = axis(tick)
            parts.extend([path(f"M{x} 17V185", RULE, .8), text(x, 12, str(tick), 12, MUTED, align="middle")])
        for group, target in enumerate(targets):
            top = 20 + 43 * group
            parts.append(text(0, top + 20, target, 11.6, INK, 600))
            for band, (feature, color) in enumerate(colors.items()):
                row = rows[target, feature]
                value, low, high = (float(row[key]) for key in (field, field + "_lo", field + "_hi"))
                assert 0 <= low <= value <= high <= 100
                y = top + 12 * band
                lower, upper = axis(low), axis(high)
                parts.append(f"<g><title>{feature}, {target}: {value:.1f}% (95% CI {low:.1f}–{high:.1f})</title>")
                parts.append(rect(x0, y, axis(value) - x0, 8, color))
                parts.append(path(f"M{lower} {y+4}H{upper} M{lower} {y+1}v6 M{upper} {y+1}v6", INK, 1.05))
                parts.append(text(277, y+8, f"{value:.1f}", 11.8, INK, align="end"))
                parts.append("</g>")
        save("probe-" + field, 280, 186, title + " on four synthetic RouteStick targets", parts)


if __name__ == "__main__":
    routes()
    window_method()
    embedding()
    probe()
    probe_charts()
