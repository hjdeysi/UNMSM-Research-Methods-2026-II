"""Assemble notebooks/bias_audit_oulad.ipynb from the cells below and execute it."""
from pathlib import Path
import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md(r"""
# Bias Audit: early-warning model for at-risk students (OULAD)

**Course:** Research Methods & Scientific Integrity in AI (C1), Doctoral Program in Deep Technologies, UNMSM. Instructor: Dr. Loveleen Gaur.
**Author:** Deisy Acosta Ticse. Session 12 deliverable.

This notebook follows the structure of `Session12_Workshop_Bias_Audit_v3.ipynb` (config, audit helpers, direction check, label bias, baseline, one mitigation, before/after, 10-split uncertainty, Fairlearn cross-check), applied to the Open University Learning Analytics Dataset instead of COMPAS.

**Audit design (fixed before any outcome-by-group number was inspected):**

| Item | Decision |
|---|---|
| Dataset | OULAD (Kuzilek, Hlosta & Zdrahal, 2017), UCI copy, DOI 10.24432/C5KK69, CC BY 4.0 |
| Task | Predict at day 28 whether a student will fail or withdraw |
| Population | Student x module-presentation rows; rows unregistered by day 28 and rows with missing `imd_band` dropped |
| Features | Enrolment data + VLE clicks up to day 28; no assessment scores |
| Protected attribute | `imd_low` = 1 for the most deprived 20% of areas (`imd_band` 0-10% and 10-20%) |
| Favorable label | `at_risk = 1`: flagged, i.e. **offered tutoring** |
| Primary fairness metric | Equal opportunity difference (TPR of the at-risk class, unprivileged minus privileged) |
| Model | Logistic regression |
| Mitigation | Fairlearn ExponentiatedGradient with `TruePositiveRateParity`, applied to the model **without** the protected attribute; Reweighing run as the alternative considered |
| Uncertainty | 10 group-shuffle splits (70/30) grouped by student, seeds 0-9; paired differences per split |
""")

md("## 1. Setup")
code(r"""
import warnings, json, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
from IPython.display import display
warnings.filterwarnings("ignore")

import sklearn, aif360, fairlearn
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GroupShuffleSplit
from aif360.datasets import BinaryLabelDataset
from aif360.metrics import BinaryLabelDatasetMetric, ClassificationMetric
from aif360.algorithms.preprocessing import Reweighing
from fairlearn.reductions import ExponentiatedGradient, TruePositiveRateParity
from fairlearn.metrics import (MetricFrame, true_positive_rate, false_positive_rate,
                               selection_rate, demographic_parity_ratio)
from sklearn.metrics import accuracy_score

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(ROOT / "src"))
RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)
print("pandas", pd.__version__, "| scikit-learn", sklearn.__version__,
      "| AIF360", aif360.__version__, "| Fairlearn", fairlearn.__version__)
""")

md("""
## 2. Data
`src/ingest.py` downloads the UCI zip and stops if its MD5 differs from the one recorded on 13 Dec 2026. `src/features.py` builds the modelling table; its docstring lists every inclusion rule.
""")
code(r"""
import ingest, features
if not (ROOT / "data" / "raw" / "studentVle.csv").exists():
    ingest.main()
df, build_log = features.build()
for k, v in build_log.items():
    print(f"{k:32s} {v:,}")
print()
print(df.final_result.value_counts().to_string())
""")

md("## 3. Config and audit helpers")
code(r"""
# ============ CONFIG ============
PROTECTED = "imd_low"            # 1 = most deprived 20% of areas
LABEL = "at_risk"                # 1 = Fail or Withdrawn
TEST_FRACTION = 0.30
N_SPLITS = 10
# ================================
privileged_groups   = [{PROTECTED: 0}]   # less deprived 80%
unprivileged_groups = [{PROTECTED: 1}]   # most deprived 20%
GROUP_NAMES = {0: "Less deprived 80% (privileged)", 1: "Most deprived 20% (unprivileged)"}

CATEGORICAL = ["code_module", "code_presentation", "gender", "region",
               "highest_education", "age_band", "disability"]
NUMERIC = ["num_of_prev_attempts", "studied_credits", "date_registration",
           "registration_missing", "no_vle_activity"] + \
          [c for c in df.columns if c.startswith(("clicks_", "active_days", "distinct_sites"))]

X_all = pd.get_dummies(df[CATEGORICAL], drop_first=True, dtype=float).join(df[NUMERIC].astype(float))
X_with = X_all.assign(**{PROTECTED: df[PROTECTED].astype(float)})   # version WITH the attribute
y = df[LABEL].to_numpy()
a = df[PROTECTED].to_numpy()
groups = df["id_student"].to_numpy()
print("Features without attribute:", X_all.shape[1], "| with attribute:", X_with.shape[1])
assert "date_unregistration" not in X_all.columns and "final_result" not in X_all.columns


def bld(labels, prot):
    # Minimal AIF360 dataset: the protected attribute plus a label column.
    frame = pd.DataFrame({PROTECTED: prot.astype(float), LABEL: labels.astype(float)})
    return BinaryLabelDataset(df=frame, label_names=[LABEL], protected_attribute_names=[PROTECTED],
                              favorable_label=1.0, unfavorable_label=0.0)


def audit(y_true, y_pred, prot):
    # Same measurement for every model: AIF360 metrics plus per-group rates.
    cm = ClassificationMetric(bld(y_true, prot), bld(y_pred, prot),
                              unprivileged_groups=unprivileged_groups, privileged_groups=privileged_groups)
    out = {
        "Accuracy": cm.accuracy(),
        "Disparate impact": cm.disparate_impact(),
        "Statistical parity diff": cm.statistical_parity_difference(),
        "Equal opportunity diff": cm.equal_opportunity_difference(),
        "Average odds diff": cm.average_odds_difference(),
        "TPR unprivileged": cm.true_positive_rate(privileged=False),
        "TPR privileged": cm.true_positive_rate(privileged=True),
        "FPR unprivileged": cm.false_positive_rate(privileged=False),
        "FPR privileged": cm.false_positive_rate(privileged=True),
        "Accuracy unprivileged": cm.accuracy(privileged=False),
        "Accuracy privileged": cm.accuracy(privileged=True),
    }
    if not np.isfinite(out["Disparate impact"]):
        print("WARNING: disparate impact is not finite.")
    return out

HEADLINE = ["Accuracy", "Disparate impact", "Statistical parity diff",
            "Equal opportunity diff", "Average odds diff"]

def fourfifths_flag(di):
    return "PASS (>= 0.8)" if di >= 0.8 else "FAIL (< 0.8)"
""")

md("""
## 4. Direction of the favorable outcome
The favorable label is `at_risk = 1` because in this deployment a flag **triggers an offer of tutoring**. Consequences for reading the metrics:
- *Disparate impact* and *statistical parity* compare the share of each group that is offered tutoring. If the deprived group has a higher real risk, a disparate impact above 1 is expected, and the four-fifths rule then passes without showing fairness.
- *Equal opportunity difference* compares, among students who really failed or withdrew, the share each group had flagged. A negative value means deprived students at real risk are missed more often. **This is the primary metric.**
""")
code(r"""
assert ((df[LABEL] == 1) == df.final_result.isin(["Fail", "Withdrawn"])).all()
d = bld(y, a)
assert d.favorable_label == 1.0 and d.unfavorable_label == 0.0
assert set(np.unique(a)) == {0, 1}
print("DIRECTION CONFIRMED")
print("  favorable   = label 1 = Fail or Withdrawn = flagged and offered tutoring")
print("  unfavorable = label 0 = Pass or Distinction = not flagged")
print("  EOD = TPR(most deprived 20%) - TPR(less deprived 80%); negative = deprived at-risk students missed more")
""")

md("## 5. Single reference split (seed 42) and balance check")
code(r"""
def split(seed):
    gss = GroupShuffleSplit(n_splits=1, test_size=TEST_FRACTION, random_state=seed)
    return next(gss.split(X_all, y, groups))

tr, te = split(RANDOM_STATE)
assert not set(groups[tr]) & set(groups[te]), "a student appears in both train and test"
print(f"Train rows {len(tr):,} | test rows {len(te):,} | shared students: 0")
print(f"At-risk share   train {y[tr].mean():.3f} | test {y[te].mean():.3f}")
print(f"Most-deprived share train {a[tr].mean():.3f} | test {a[te].mean():.3f}")
""")

md("""
## 6. Bias already in the labels
No model yet: this is the recorded outcome. Because the favorable label is *at risk*, a disparate impact above 1 here means the deprived group fails or withdraws more often.
""")
code(r"""
def label_bias(idx):
    m = BinaryLabelDatasetMetric(bld(y[idx], a[idx]), unprivileged_groups=unprivileged_groups,
                                 privileged_groups=privileged_groups)
    return {"Base rate unprivileged": m.base_rate(privileged=False),
            "Base rate privileged": m.base_rate(privileged=True),
            "Disparate impact (labels)": m.disparate_impact(),
            "Statistical parity diff (labels)": m.mean_difference()}

label_bias_tbl = pd.DataFrame({"Train (seed 42)": label_bias(tr), "All rows": label_bias(np.arange(len(y)))})
display(label_bias_tbl.round(3))
""")

md("""
## 7. Baseline models
Two baselines, as decided: with and without `imd_low` as an input. The audit then mitigates the **without** version, which is what an institution would deploy.
""")
code(r"""
def fit_lr(X, y_, w=None):
    return LogisticRegression(max_iter=2000, random_state=RANDOM_STATE).fit(X, y_, sample_weight=w)

def run_split(tr, te, seed):
    res = {}
    sc_w = StandardScaler().fit(X_with.iloc[tr]); sc_o = StandardScaler().fit(X_all.iloc[tr])
    Xw_tr, Xw_te = sc_w.transform(X_with.iloc[tr]), sc_w.transform(X_with.iloc[te])
    Xo_tr, Xo_te = sc_o.transform(X_all.iloc[tr]), sc_o.transform(X_all.iloc[te])
    preds = {}
    preds["Baseline with attribute"] = fit_lr(Xw_tr, y[tr]).predict(Xw_te)
    preds["Baseline without attribute"] = fit_lr(Xo_tr, y[tr]).predict(Xo_te)

    eg = ExponentiatedGradient(LogisticRegression(max_iter=2000, random_state=RANDOM_STATE),
                               constraints=TruePositiveRateParity())
    eg.fit(Xo_tr, y[tr], sensitive_features=a[tr])
    preds["Exponentiated Gradient (TPR parity)"] = eg.predict(Xo_te, random_state=seed)

    rw = Reweighing(unprivileged_groups=unprivileged_groups, privileged_groups=privileged_groups)
    w = rw.fit_transform(bld(y[tr], a[tr])).instance_weights
    preds["Reweighing (alternative)"] = fit_lr(Xo_tr, y[tr], w).predict(Xo_te)

    for name, p in preds.items():
        res[name] = audit(y[te], p, a[te])
    n_models = len(eg.predictors_)
    return res, preds, n_models

ref, ref_preds, ref_n_models = run_split(tr, te, RANDOM_STATE)
ref_tbl = pd.DataFrame(ref)
display(ref_tbl.round(3))
print("Exponentiated Gradient mixes", ref_n_models, "logistic regressions (randomized classifier).")
for name in ref:
    print(f"{name:38s} four-fifths: {fourfifths_flag(ref[name]['Disparate impact'])}")
""")

md("""
## 8. Before / after on the reference split
*Before* = baseline without the attribute. *After* = Exponentiated Gradient. A sign flip in a gap is reported as overcorrection.
""")
code(r"""
before, after = ref["Baseline without attribute"], ref["Exponentiated Gradient (TPR parity)"]
compare = pd.DataFrame({"Before": before, "After": after}).loc[HEADLINE]
compare["Change"] = compare["After"] - compare["Before"]
display(compare.round(3))
print(f"Accuracy changed {after['Accuracy'] - before['Accuracy']:+.3f}")
for k in ["Statistical parity diff", "Equal opportunity diff", "Average odds diff"]:
    if np.sign(before[k]) != np.sign(after[k]) and abs(after[k]) > 1e-9:
        print(f"NOTE: {k} crossed zero ({before[k]:+.3f} -> {after[k]:+.3f}): overcorrection.")
""")

md("## 9. Cross-check with Fairlearn (reference split)")
code(r"""
y_hat = ref_preds["Exponentiated Gradient (TPR parity)"]
mf = MetricFrame(metrics={"accuracy": accuracy_score, "selection rate": selection_rate,
                          "TPR": true_positive_rate, "FPR": false_positive_rate},
                 y_true=y[te], y_pred=y_hat, sensitive_features=pd.Series(a[te], name=PROTECTED))
display(mf.by_group.rename(index=GROUP_NAMES).round(3))
fl_eod = mf.by_group.loc[1, "TPR"] - mf.by_group.loc[0, "TPR"]
fl_ratio = demographic_parity_ratio(y[te], y_hat, sensitive_features=a[te])
print(f"Equal opportunity diff  AIF360 {after['Equal opportunity diff']:+.4f} | Fairlearn {fl_eod:+.4f}")
di = after["Disparate impact"]
print(f"Disparate impact        AIF360 {di:.4f} | Fairlearn ratio {fl_ratio:.4f} "
      f"(Fairlearn returns min/max, so it equals {'1/DI' if di > 1 else 'DI'} = {min(di, 1/di):.4f})")
assert abs(fl_eod - after["Equal opportunity diff"]) < 1e-9
assert abs(fl_ratio - min(di, 1 / di)) < 1e-9
""")

md("""
## 10. Is the change real, or is it noise? (10 splits)
For each split the same pipeline is re-run, so changes can be compared **within** a split (paired). Two verdicts are reported:
- **Paired rule (adopted):** the change has the same sign in at least 9 of 10 splits and its 95% t-interval excludes 0. Because the splits reuse the same rows, the interval uses the corrected resampled variance of Nadeau & Bengio (2003); the uncorrected verdict is shown for comparison.
- **Notebook rule:** |mean change| > 2 x SD of the *after* values, as in the workshop notebook.
""")
code(r"""
rows, balance = [], []
for s in range(N_SPLITS):
    tr_s, te_s = split(s)
    assert not set(groups[tr_s]) & set(groups[te_s])
    balance.append({"seed": s, "at-risk train": y[tr_s].mean(), "at-risk test": y[te_s].mean(),
                    "deprived train": a[tr_s].mean(), "deprived test": a[te_s].mean(),
                    "test rows": len(te_s)})
    res_s, _, _ = run_split(tr_s, te_s, s)
    for model, m in res_s.items():
        rows.append({"seed": s, "model": model, **m})
res = pd.DataFrame(rows)
bal = pd.DataFrame(balance).set_index("seed")
display(bal.round(3))
print("Max spread across splits:", (bal.max() - bal.min()).drop("test rows").round(3).to_dict())
""")
code(r"""
summary = res.groupby("model")[HEADLINE + ["TPR unprivileged", "TPR privileged"]].agg(["mean", "std"])
display(summary.round(3).T)

DETAIL = HEADLINE + ["TPR unprivileged", "TPR privileged", "FPR unprivileged", "FPR privileged"]

def paired(after_model, before_model, metrics=DETAIL):
    # Paired change per split. The 10 splits reuse the same rows, so they are not independent:
    # the interval uses the Nadeau & Bengio (2003) corrected variance, (1/n + n_test/n_train) * s^2,
    # instead of s^2 / n. The uncorrected interval is kept only for comparison.
    out = []
    A = res[res.model == after_model].set_index("seed"); B = res[res.model == before_model].set_index("seed")
    n, ratio = N_SPLITS, TEST_FRACTION / (1 - TEST_FRACTION)
    tcrit = stats.t.ppf(0.975, n - 1)
    for k in metrics:
        d = (A[k] - B[k]).to_numpy()
        mean, sd = d.mean(), d.std(ddof=1)
        half_naive = tcrit * sd / np.sqrt(n)
        se_corr = sd * np.sqrt(1 / n + ratio)
        half = tcrit * se_corr
        p_corr = 2 * stats.t.sf(abs(mean) / se_corr, n - 1)
        same_sign = max((d > 0).sum(), (d < 0).sum())
        paired_ok = same_sign >= 9 and (mean - half > 0 or mean + half < 0)
        naive_ok = same_sign >= 9 and (mean - half_naive > 0 or mean + half_naive < 0)
        nb_ok = abs(mean) > 2 * A[k].std(ddof=1)
        out.append({"Metric": k, "Mean change": mean, "SD of change": sd,
                    "95% CI low (corrected)": mean - half, "95% CI high (corrected)": mean + half,
                    "p (corrected)": p_corr, "Same sign (of 10)": int(same_sign),
                    "Paired verdict (corrected, adopted)": "real" if paired_ok else "not distinguishable from noise",
                    "Paired verdict (uncorrected)": "real" if naive_ok else "not distinguishable from noise",
                    "Notebook verdict": "robust" if nb_ok else "not distinguishable from noise"})
    return pd.DataFrame(out).set_index("Metric")

eg_vs_base = paired("Exponentiated Gradient (TPR parity)", "Baseline without attribute")
rw_vs_base = paired("Reweighing (alternative)", "Baseline without attribute")
attr_effect = paired("Baseline without attribute", "Baseline with attribute")
print("A) Exponentiated Gradient vs baseline without attribute"); display(eg_vs_base.round(3))
print("B) Reweighing (alternative) vs baseline without attribute"); display(rw_vs_base.round(3))
print("C) Dropping the attribute (without vs with)"); display(attr_effect.round(3))
""")

md("""
### 10b. Who paid for the fairness gain?
Per split: change in the detection rate (TPR) of each group, how many additional at-risk students of the most deprived group go unflagged, whether the equal opportunity gap crossed zero, and the false positive rate gap (deprived students who passed but were flagged).
""")
code(r"""
who = []
for s in range(N_SPLITS):
    _, te_s = split(s)
    n_dep_risk = int(((a[te_s] == 1) & (y[te_s] == 1)).sum())
    b = res[(res.seed == s) & (res.model == "Baseline without attribute")].iloc[0]
    e = res[(res.seed == s) & (res.model == "Exponentiated Gradient (TPR parity)")].iloc[0]
    who.append({"seed": s,
                "TPR change, deprived": e["TPR unprivileged"] - b["TPR unprivileged"],
                "TPR change, others": e["TPR privileged"] - b["TPR privileged"],
                "Deprived at-risk in test": n_dep_risk,
                "Extra deprived at-risk unflagged": (b["TPR unprivileged"] - e["TPR unprivileged"]) * n_dep_risk,
                "EOD after < 0 (crossed zero)": e["Equal opportunity diff"] < 0,
                "FPR gap before": b["FPR unprivileged"] - b["FPR privileged"],
                "FPR gap after": e["FPR unprivileged"] - e["FPR privileged"]})
who = pd.DataFrame(who).set_index("seed")
display(who.round(3))
print(f"Mean TPR change: deprived {who['TPR change, deprived'].mean():+.3f} "
      f"(negative in {(who['TPR change, deprived'] < 0).sum()} of {N_SPLITS}), "
      f"others {who['TPR change, others'].mean():+.3f}")
print(f"Extra deprived at-risk students unflagged per test set: mean {who['Extra deprived at-risk unflagged'].mean():.1f} "
      f"of {who['Deprived at-risk in test'].mean():.0f}")
print(f"Equal opportunity gap crossed zero after mitigation in {int(who['EOD after < 0 (crossed zero)'].sum())} of {N_SPLITS} splits "
      f"(baseline: {int((res[res.model == 'Baseline without attribute']['Equal opportunity diff'] < 0).sum())})")
print(f"FPR gap (deprived minus others): before {who['FPR gap before'].mean():+.3f} (SD {who['FPR gap before'].std():.3f}), "
      f"after {who['FPR gap after'].mean():+.3f} (SD {who['FPR gap after'].std():.3f})")
""")

md("## 11. Chart for the report")
code(r"""
gaps = ["Statistical parity diff", "Equal opportunity diff", "Average odds diff"]
B = res[res.model == "Baseline without attribute"]; A_ = res[res.model == "Exponentiated Gradient (TPR parity)"]
x = np.arange(len(gaps)); w = 0.38
fig, ax = plt.subplots(figsize=(7.5, 4))
ax.bar(x - w/2, B[gaps].mean(), w, yerr=B[gaps].std(), capsize=4, label="Before (baseline without attribute)",
       color="0.75", edgecolor="black")
ax.bar(x + w/2, A_[gaps].mean(), w, yerr=A_[gaps].std(), capsize=4, label="After (Exponentiated Gradient)",
       color="0.25", edgecolor="black", hatch="//")
ax.axhline(0, color="black", lw=1)
ax.set_xticks(x); ax.set_xticklabels(["Statistical parity\ndifference", "Equal opportunity\ndifference",
                                      "Average odds\ndifference"])
ax.set_ylabel("Unprivileged minus privileged (0 = parity)")
ax.set_title("Group gaps across 10 splits (mean and SD), protected attribute: most deprived 20%", fontsize=10)
ax.legend(frameon=False, fontsize=9); plt.tight_layout()
(ROOT / "figures").mkdir(exist_ok=True)
fig.savefig(ROOT / "figures" / "gaps_before_after.png", dpi=300)
plt.show()
""")

md("## 12. Save results")
code(r"""
out = ROOT / "results"; out.mkdir(exist_ok=True)
label_bias_tbl.to_csv(out / "label_bias.csv")
ref_tbl.to_csv(out / "reference_split_seed42.csv")
compare.to_csv(out / "before_after_seed42.csv")
res.to_csv(out / "ten_splits_all_models.csv", index=False)
bal.to_csv(out / "ten_splits_balance.csv")
summary.to_csv(out / "ten_splits_summary.csv")
eg_vs_base.to_csv(out / "paired_eg_vs_baseline.csv")
rw_vs_base.to_csv(out / "paired_reweighing_vs_baseline.csv")
attr_effect.to_csv(out / "paired_without_vs_with_attribute.csv")
who.to_csv(out / "who_paid_per_split.csv")
json.dump({"build_log": build_log, "eg_models_seed42": int(ref_n_models),
           "versions": {"pandas": pd.__version__, "scikit-learn": sklearn.__version__,
                        "aif360": aif360.__version__, "fairlearn": fairlearn.__version__}},
          open(out / "run_info.json", "w"), indent=2)
print("Saved to results/")
""")

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3"}})
path = ROOT / "notebooks" / "bias_audit_oulad.ipynb"
client = NotebookClient(nb, timeout=1800, kernel_name="python3",
                        resources={"metadata": {"path": str(ROOT / "notebooks")}})
client.execute()
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, path)
print("Executed and saved", path)
