# Analysing Self-Supervised Motion Memory Tokens for Vision-Language-Action Policies

University of Michigan · EECS 542 · Fall 2026. Open [index.html](index.html) in a browser. The poster prints on one 40 × 30 inch landscape page with the bottom two inches reserved as blank white space.

## Editing

- Edit the narrative, captions, alt text and result tables in [index.html](index.html). [poster.css](poster.css) controls the screen and print layouts.
- The four-task RoboMME table reports mean success rates over three evaluation seeds. It groups methods by modulation or context injection and lists difficulty tiers down the rows.
- The synthetic RouteStick embedding uses all 2,400 windows. The k-NN and linear probe panels are side-by-side crops of the [eight-way motion classification figure](inputs/motion-classification.png), evaluated on the first 1,000 windows (84 episodes) with five episode-grouped folds. [inputs/probes.csv](inputs/probes.csv) contains accuracies and 95% episode-bootstrap intervals in percent for all four targets and three features. The two t-SNE maps are separate projections. Their marks are traced from the provided rendering at a common scale. The HTML legend to their right uses the four plot colors defined in the figure script.
- Rebuild the sampling comparison and synthetic diagrams with `python3 scripts/build_figures.py` (Pillow). The sampling comparison takes its thumbnails from [the original sampling diagram](figures/motionmem/sparse-frames.svg). The remaining diagrams use the versioned files in [inputs/](inputs/).

## MotionMEM artwork and benchmark data

Hongze Fu, Shaolong Li, Byeongju Woo, Yunhao Luo, Yinpei Dai, Joyce Chai and Nima Fazeli, [MotionMEM](https://arxiv.org/abs/2611.36715v1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The eight SVGs in [figures/motionmem/](figures/motionmem/) reproduce Figures 1–6, with the three panels of Figure 1 stored individually. Motivation displays the original sampling diagram (1a) and the token-budget comparison (1b). Captions and tables are reformatted for the poster. Policy success rates correspond to Table 1. Reconstruction pass rates correspond to Table 4.

The converted figures are included. To regenerate them with Python and Poppler:

```sh
curl -fL https://arxiv.org/src/2611.36715v1 -o motionmem-v1.tar.gz
python3 scripts/import_motionmem.py motionmem-v1.tar.gz
```

## Preview and print

With Playwright and Google Chrome installed, run `node scripts/render.cjs`. It refreshes [the PNG preview](preview/poster.png) and [the print PDF](preview/poster-40x30.pdf). When printing directly from Chrome, enable background graphics, use the CSS page size at 100%, and disable margins and browser headers.
