# EECS 542 Project Poster

University of Michigan · EECS 542 · Fall 2026. Open [index.html](index.html) in a browser. The poster prints on one 40 × 30 inch landscape page with the bottom two inches reserved as blank white space.

## Editing

- Edit the narrative, captions, alt text and result tables in [index.html](index.html). [poster.css](poster.css) controls the screen and print layouts.
- The four-task RoboMME table reports mean success rates over three evaluation seeds. It groups methods by modulation or context injection and lists difficulty tiers down the rows.
- The synthetic RouteStick embedding uses all 2,400 windows. The k-NN and linear probe panels are side-by-side crops of the [eight-way motion classification figure](inputs/motion-classification.png), evaluated on the first 1,000 windows (84 episodes) with five episode-grouped folds. [inputs/probes.csv](inputs/probes.csv) contains accuracies and 95% episode-bootstrap intervals in percent for all four targets and three features. The two t-SNE maps are separate projections. Their marks are traced from the provided rendering at a common scale. The HTML legend to their right uses the four plot colors defined in the figure script.
- Rebuild the generated diagrams with `python3 scripts/build_figures.py` (Pillow). The source data are in [inputs/](inputs/).

## Preview and print

For printing, submit [the 40 × 30 inch PDF](preview/poster-40x30.pdf) at 100% scale. Use [the PNG preview](preview/poster.png) for screen review.

With Playwright and Google Chrome installed, run `node scripts/render.cjs` to refresh both files. When printing directly from Chrome, enable background graphics, select the CSS page size, and disable margins and browser headers.
