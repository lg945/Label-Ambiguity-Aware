# P1 — Label-Ambiguity-Aware Multi-View Ensemble Screening (analysis code & LAA-SF20 config)

Repository accompanying the manuscript *"A Label-Ambiguity-Aware Multi-View Ensemble Framework
for Subthreshold Depression Screening in College Students"* (target journal: CMPB).

Per the manuscript's **Data and Code Availability** statement, this repository releases:

1. **Analysis code** — the Python pipeline under `analysis/` (feature engineering, multi-view
   stacking ensemble, calibration, SHAP attribution, subgroup robustness, short-form design,
   external-validation mapping) and the document-generation scripts under `scripts/`.
2. **LAA-SF20 item configuration** — the 20-item short-form (`LAA-SF20`) selected by
   nested-CV forward stepwise selection, specified in
   `analysis/out/shortform_final_summary.json` together with the per-outer-fold selection
   frequencies (`analysis/out/shortform_forward_freq.csv`,
   `analysis/out/shortform_item_freq.csv`).

## What is NOT here (by design)
- The raw dataset (`data/`) contains sensitive mental-health information collected under
  ethical approval and is **not publicly deposited**; it is available from the corresponding
  author upon reasonable request, subject to Ethics Committee approval.
- Rendered figures (`analysis/figures/`, 88 MB) are regenerable from the scripts and are omitted.
- Word submissions (`paper/*.docx`) are generated from the Markdown sources in `paper/`.

## Reproduce
```bash
python analysis/shortform_final.py      # regenerates LAA-SF20 config
python scripts/gen_docx_en.py           # rebuilds P1_en.docx from P1_en.md
```

Environment: Python 3.11+ with `pandas`, `numpy`, `scikit-learn`, `statsmodels`,
`python-docx`, `matplotlib`, `shap`.
