"""Generate the poster artwork. Run from any directory with Python 3 and Pillow."""
from pathlib import Path
from xml.sax.saxutils import escape
from itertools import groupby
from base64 import b64encode
from PIL import Image
import csv
import math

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
    # Both paths have the same endpoints. The 6 cm endpoint-to-pillar gap
    # gives maximum excursion gap*tan(angle)/2 (final_share 1.A).
    p = []
    for x in range(40,414,29):
        for y in range(12,160,22):
            p.append(dot(x,y,1.15,"#526c82"))
    p += [path("M56 86 H380","#708597",1,extra='stroke-dasharray="3 5"'),
          rect(208,72,24,28,"#b9cbd1")]
    for angle,stroke in [(60,"#83a7ba"),(70.71,MAIZE)]:
        # Plot y at reduced scale in both dimensions so arcs fit the title band.
        # Only the path geometry and common endpoints are illustrated here.
        rise = math.tan(math.radians(angle))*24
        p += [path(f"M60 86 Q220 {86-2*rise:.2f} 380 86",stroke,3.8),
              path(f"M60 86 Q220 {86+2*rise:.2f} 380 86",stroke,3.8)]
    p += [dot(60,86,6,WHITE),dot(380,86,6,WHITE),
          text(49,112,"A",14,WHITE,700),text(382,112,"B",14,WHITE,700),
          text(220,183,"TWO ROUTES AROUND A PILLAR",13,"#d2dfe4",700,"middle")]
    save("route-study",440,192,"RouteStick path schematic with common endpoints and two start angles",p)

def filmstrip():
    p = []
    for i,t in enumerate([0,16,32]):
        raw=b64encode((IN/f"episode003-{i+1}.png").read_bytes()).decode()
        x = i*171
        p += [f'<image x="{x}" y="0" width="160" height="108" href="data:image/png;base64,{raw}"/>',
              text(x,132,f"FRAME {t:02}",14,MUTED,700)]
    save("route-window",502,137,"Three frames from one synthetic RouteStick move, episode 003",p)

def method():
    # Left-to-right schematic, with training and policy use shown separately.
    p=[]
    for y,tag,items in [(4,"ENCODER TRAINING",["33 frames","Wan VAE","Motion token"]),
                        (91,"POLICY USE",["Sparse frames","Motion tokens","π₀.₅ policy"])]:
        p += [text(0,y+14,tag,15,TEAL,700)]
        for i,(x,label) in enumerate(zip([0,175,350],items)):
            p += [rect(x,y+26,150,43, BLUE if i==2 else LIGHT),
                  text(x+75,y+54,label,18,WHITE if i==2 else INK,600,"middle")]
        p += [text(162,y+55,"+" if y==91 else "→",19,MUTED,600,"middle"),
              text(337,y+55,"→",19,MUTED,600,"middle")]
    save("encoder",500,165,"Motion encoder training and policy memory assembly",p)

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
        p += [rect(xp,0,331,225,"#f8f9f6"),text(xp+13,24,name,17,INK,700)]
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
        p.append(f'<g transform="translate({xp+61},27) scale(.288)">')
        for c,d in marks.items():
            assert d
            p.append('<path fill="'+palette[c]+'" d="'+" ".join(d)+'"/>')
        p.append("</g>")
    for i,(c,l) in enumerate(zip(palette.values(),labels)):
        x=35+i*166
        p += [dot(x,248,5.5,c),text(x+12,254,l,16,INK)]
    save("embedding",677,262,"Separate t-SNE embeddings, coloured by direction and turn",p)

def probe():
    p=[]
    x0,x1=131,595
    def axis(z):return x0+(x1-x0)*z/100
    for v in [0,25,50,75,100]:
        x=axis(v); p += [path(f'M{x} 12V133',RULE,1),text(x,153,str(v),13,MUTED,400,"middle")]
    p += [path(f'M{axis(12.5)} 12 V133',MUTED,1.5,extra='stroke-dasharray="3 4"')]
    rows=list(csv.DictReader((IN/"probes.csv").read_text().splitlines()))
    for i,r in enumerate(rows):
        y=28+43*i
        lo,z,hi=[float(r[k]) for k in ('linear_lo','linear','linear_hi')]
        assert 0<=lo<=z<=hi<=100
        col=TEAL if i==0 else BLUE
        p += [text(0,y+6,r["feature"],18,INK,600),
              rect(x0,y-9,axis(z)-x0,18,"#c6e3dc" if i==0 else "#d4dde3"),
              path(f'M{axis(lo)} {y}H{axis(hi)} M{axis(lo)} {y-5}v10 M{axis(hi)} {y-5}v10',col,2),
              dot(axis(z),y,4.6,col),text(671,y+7,f"{z:.1f}%",20,col,700,"end")]
    p += [text(365,175,"Eight-way classification accuracy (%)",15,MUTED,400,"middle")]
    save("probe",677,182,"Linear probe accuracy with 95% episode-bootstrap intervals",p)

if __name__ == "__main__":
    routes()
    filmstrip()
    method()
    embedding()
    probe()
