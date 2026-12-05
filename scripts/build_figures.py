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
    labels=["Left · CW","Left · CCW","Right · CW","Right · CCW"]
    p=[]
    for side,name in enumerate(["MotionMEM","Pooled Wan"]):
        xp=side*346
        p += [text(xp+158,24,name,19,INK,700,"middle")]
        marks={c:[] for c in palette}
        # Remove only neutral frame/title and colour-key swatches, retaining
        # the visible coloured plot marks; no raw coordinates are inferred.
        x0=side*704
        for y in range(12,695):
            row=[]
            for x in range(x0+12,x0+692):
                color=pixels[x,y]
                if 619<=y<=653 and any(low<=x<=low+29 for low in [365,539,731,910]):
                    color=None
                row.append(color if color in palette else None)
            pos=12
            for c,items in groupby(row):
                n=sum(1 for _ in items)
                if c is not None:
                    marks[c].append(f'M{pos} {y}h{n}v1h-{n}z')
                pos+=n
        # Preserve the same scale on both axes, for both panels.
        p.append(f'<g transform="translate({xp+26},26) scale(.39)">')
        for c,d in marks.items():
            assert d
            p.append('<path fill="'+palette[c]+'" d="'+" ".join(d)+'"/>')
        p.append("</g>")
    for i,(c,l) in enumerate(zip(palette.values(),labels)):
        x=35+i*166
        p += [dot(x,310,5.5,c),text(x+12,316,l,16,INK)]
    save("embedding",677,324,"Separate t-SNE embeddings, coloured by direction and turn",p)

def probe():
    p = []
    x0, x1 = 0, 349
    def axis(v): return x0+(x1-x0)*v/100
    rows = list(csv.DictReader((IN/"probes.csv").read_text().splitlines()))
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

if __name__ == "__main__":
    routes()
    window_method()
    embedding()
    probe()
