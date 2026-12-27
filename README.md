# Fundamentals Explained

The page that opens three engineering laboratories in the browser: https://cassiomura.github.io/

- [Numerical Fundamentals](https://cassiomura.github.io/numerical-fundamentals-web/): numerical methods
- [CAE Fundamentals](https://cassiomura.github.io/cae-fundamentals-web/): finite elements
- [Statistical Fundamentals](https://cassiomura.github.io/statistical-fundamentals-web/): statistics for optimization

`index.html` is the whole site, one file with no outside request. It is written from `source/`; never edit it by hand:

| Command | What it does |
|---|---|
| `python source/build.py` | writes `index.html` from the template, the figures and the fonts |
| `python source/figures.py <CAE> <Numerical> <Statistical> source/figures` | computes the figures again with the code of each project (paths of the three clones) |
| `node source/check.js <folder>` | compares the page's formulas with that code and tries the page (needs Playwright) |

`Numerical-Fundamentals/index.html` is written by hand: it takes the old address of that laboratory to the new one, chapter included.

All rights reserved: see `LICENSE`. The Selawik fonts keep their own licence, `source/fonts/OFL.txt`.
