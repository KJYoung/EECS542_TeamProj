# What does a motion token remember?

EECS 542 · University of Michigan · Fall 2026. Open **index.html** in a browser. The editable English course poster also works offline. The exported one-page poster and a screen preview are in **preview/**.

## Edit

- **index.html** — title, course team, captions, results and references. Credits follow the five names in the course proposal. Fu, Li, Woo et al. are credited separately for the underlying paper.
- **poster.css** — layout, typography and print size. The initial design uses A0 landscape (1189 × 841 mm) for print, a scaled desktop view, and stacked sections on phones. Michigan blue #00274C and maize #FFCB05 follow the [U-M style guide](https://brand.umich.edu/wp-content/uploads/2025/02/250027-U-M-Style-Guide-February2025.pdf#page=18).
- **scripts/build_figures.py** — generates artwork from the checked-in inputs. Requires Python 3 and Pillow. Run `python3 scripts/build_figures.py` after changing a figure or **inputs/probes.csv**. Manually keep the adjacent HTML takeaways and alt text in sync if results change.
- **scripts/project_qr.py** — regenerates the project-page QR code with Pillow and ReportLab. Run only if the URL changes. Update the footer URL too.
- **scripts/render.cjs** — exports **preview/poster-A0.pdf** and **preview/poster.png** using Node.js, Playwright and installed Google Chrome: `node scripts/render.cjs`. To export manually, open the HTML in Chrome, print to PDF at 100%, use the CSS page size (A0 landscape), no margins, no headers/footers, and background graphics enabled.

## Data and figures

**Course-team results.** The provided `final_share/final_share.md` §§1–4 and associated graphics describe synthetic RouteStick. The frozen encoder is epoch 72 EMA. The dataset has 200 episodes and 2,400 labeled windows. The t-SNE uses all 2,400. The 8-way probe uses the first 1,000 windows (84 episodes) with five outer folds grouped by episode. Whiskers are 95% episode-bootstrap intervals. Scalar values in the CSV come from §4. Start-angle and direction values come from its linear-probe table.

**Embedding figure.** Raw coordinates were not supplied. The generator carries forward the visible original colored marks from `final_tsne2_4type.png` into vector paths, matching the original arrangement and substituting a keyed palette. These are traced silhouettes from the supplied render, not estimated coordinates or a fresh t-SNE fit. To regenerate from data in a later revision, replace the embedding figure function with the original coordinates.

**Window strip.** The three included images are clean crops of episode 003 (first tile) at frames 0, 16 and 32 of `synthetic_random12_3x4.mp4`. These actual RGB pixels remain raster inside the scripted SVG; labels, chart axes, diagrams and page type are vector. The hero is a schematic of the path families. The encoder schematic is a new poster-scale drawing of the two stages. The separate example Fig. 2 script mentioned in the accompanying message was not in the supplied share.

**Published policy results.** [Fu et al., arXiv:2611.36715](https://arxiv.org/html/2611.36715v1), Table 1 (four derived tasks, modulation, mean over task averages) and §6 (replacement). The [project page](https://hongzefu.github.io/motionmem/) hosts rollouts. The paper's action readout probe is a different experiment from the synthetic 8-way motion probe on this poster.
