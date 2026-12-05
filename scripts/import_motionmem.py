"""Convert the eight figure panels from the MotionMEM v1 source archive to SVG."""
import argparse
import re
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

FIGURES = {
    "motivation-panel-a": "sparse-frames",
    "budget_longcontext": "memory-budget",
    "length_decay_by_tier": "difficulty",
    "motionmem-two-stage-wanonly": "two-stage",
    "attn_routestick_4task": "attention",
    "steer_routestick_stopcube": "token-swaps",
    "probe_nextmove_4task": "policy-probes",
    "keyevent_examples_rss": "decoded-events",
}


# Trim only the white outer border of the two success plots in the v1 source.
# Coordinates are PDF points and include axis labels, markers and legends.
PLOT_BOUNDS = {
    "memory-budget": (6, 0, 142, 114),
    "difficulty": (6, 0, 142, 114),
}


def trim_plot(svg, bounds):
    x, y, width, height = bounds
    content = svg.read_text()
    header = re.search(r"<svg\b[^>]*>", content).group()
    for attr, value in {"viewBox": f"{x} {y} {width} {height}",
                        "width": f"{width}pt", "height": f"{height}pt"}.items():
        header = re.sub(rf' {attr}="[^"]*"', f' {attr}="{value}"', header)
    svg.write_text(re.sub(r"<svg\b[^>]*>", header, content, count=1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="arXiv:2611.36715v1 TeX source archive")
    parser.add_argument("--pdftocairo", default="pdftocairo", help="Poppler executable")
    args = parser.parse_args()
    out = Path(__file__).resolve().parents[1] / "figures" / "motionmem"
    out.mkdir(parents=True, exist_ok=True)
    with tarfile.open(args.archive) as archive, tempfile.TemporaryDirectory() as temporary:
        for original, name in FIGURES.items():
            pdf = Path(temporary) / f"{name}.pdf"
            with archive.extractfile(f"figures/{original}.pdf") as src, pdf.open("wb") as dest:
                shutil.copyfileobj(src, dest)
            svg = out / f"{name}.svg"
            subprocess.run([args.pdftocairo, "-svg", str(pdf), str(svg)], check=True)
            if name in PLOT_BOUNDS:
                trim_plot(svg, PLOT_BOUNDS[name])


if __name__ == "__main__":
    main()
