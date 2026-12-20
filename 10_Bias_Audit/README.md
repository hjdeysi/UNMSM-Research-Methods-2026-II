# 10 · Bias Audit (Session 12)

Bias audit of an early-warning model that flags, at day 28, students likely to fail or withdraw, using the Open University Learning Analytics Dataset (OULAD). Protected attribute: students from the most deprived 20% of areas (`imd_band` 0–10% and 10–20%). Primary fairness metric: equal opportunity difference, with "flagged, offered tutoring" as the favorable label.

## Reproduce

```bash
pip install "aif360==0.6.1" "fairlearn==0.13.0" "scikit-learn==1.9.1" "pandas<3" matplotlib scipy
python src/ingest.py            # downloads OULAD from UCI and checks its MD5
jupyter nbconvert --to notebook --execute notebooks/bias_audit_oulad.ipynb
```

## Contents

| Path | What it is |
|---|---|
| `Informe_de_auditoria_de_sesgo.pdf` | Bias audit report (Spanish) |
| `Informe_de_auditoria_de_sesgo.docx` | Bias audit report (Spanish), editable Word version |
| `Bias_audit_report.pdf` | Bias audit report (English translation) |
| `Bias_audit_report.docx` | Bias audit report (English translation), editable Word version |
| `src/ingest.py` | Download from UCI (DOI 10.24432/C5KK69, CC BY 4.0) with MD5 check |
| `src/features.py` | Inclusion rules, label, protected attribute and day-28 features |
| `src/make_notebook.py` | Builds and executes the notebook |
| `notebooks/bias_audit_oulad.ipynb` | The audit, executed, with all outputs |
| `results/` | Tables used in the report (CSV) and run information |
| `figures/gaps_before_after.png` | Before/after chart |

Data are not committed (`.gitignore`). Splits: 10 group-shuffle splits by student (seeds 0–9) plus a reference split (seed 42).

## Source

Kuzilek, J., Hlosta, M., & Zdrahal, Z. (2017). Open University Learning Analytics dataset. *Scientific Data, 4*, 170171. https://doi.org/10.1038/sdata.2017.171
