"""Decision techniques used by the DSS: Weighted Decision Matrix and TOPSIS."""
import numpy as np
import pandas as pd

TYPES = ["Benefit", "Cost"]


def clean_inputs(criteria, matrix):
    """Check the user's tables and return clean numbers, or a list of errors."""
    errors = []

    crit = criteria.dropna(how="all").copy()
    crit["Criterion"] = crit["Criterion"].astype(str).str.strip().replace({"None": "", "nan": ""})
    if len(crit) < 2:
        errors.append("Add at least 2 criteria.")
    if (crit["Criterion"] == "").any():
        errors.append("Every criterion needs a name.")
    if crit["Criterion"].duplicated().any():
        errors.append("Criteria names must be different from each other.")
    weights = pd.to_numeric(crit["Weight"], errors="coerce")
    if weights.isna().any() or (weights < 0).any():
        errors.append("Weights must be numbers that are zero or higher.")
    elif weights.sum() == 0:
        errors.append("At least one weight must be above zero.")
    if not crit["Type"].isin(TYPES).all():
        errors.append("Each criterion must be Benefit or Cost.")

    mat = matrix.dropna(how="all").copy()
    mat["Location"] = mat["Location"].astype(str).str.strip().replace({"None": "", "nan": ""})
    if len(mat) < 2:
        errors.append("Add at least 2 locations.")
    if (mat["Location"] == "").any():
        errors.append("Every location needs a name.")
    if mat["Location"].duplicated().any():
        errors.append("Location names must be different from each other.")

    if errors:
        return None, errors

    names = list(crit["Criterion"])
    values = mat[names].apply(pd.to_numeric, errors="coerce")
    if values.isna().any().any():
        return None, ["The data table has empty or non-numeric cells."]
    if (values < 0).any().any():
        return None, ["Negative values are not allowed. Use zero or higher numbers in the data table."]
    values.index = mat["Location"]

    w = weights.to_numpy(dtype=float)
    return {
        "values": values.astype(float),
        "weights": w / w.sum(),          # weights always add up to 1
        "types": list(crit["Type"]),
    }, []


def decision_matrix(values, weights, types):
    """Technique 1: weighted scoring. Raw values -> 1..10 score -> weighted sum."""
    scores = pd.DataFrame(index=values.index, columns=values.columns, dtype=float)
    for col, t in zip(values.columns, types):
        lo, hi = values[col].min(), values[col].max()
        if hi == lo:
            scores[col] = 5.5                      # all equal, no difference to score
        elif t == "Benefit":
            scores[col] = (values[col] - lo) / (hi - lo) * 9 + 1
        else:                                      # cost: lower value gets the higher score
            scores[col] = (hi - values[col]) / (hi - lo) * 9 + 1
    weighted = scores * weights
    total = weighted.sum(axis=1)
    return {"scores": scores, "weighted": weighted, "total": total,
            "rank": total.rank(ascending=False, method="min").astype(int)}


def topsis(values, weights, types):
    """Technique 2: TOPSIS. Closest to the ideal and furthest from the worst wins."""
    x = values.to_numpy(dtype=float)
    norm = np.sqrt((x ** 2).sum(axis=0))
    norm[norm == 0] = 1
    r = x / norm                                   # step 1: vector normalization
    v = r * weights                                # step 2: apply weights

    benefit = np.array([t == "Benefit" for t in types])
    best = np.where(benefit, v.max(axis=0), v.min(axis=0))     # step 3: ideal solution
    worst = np.where(benefit, v.min(axis=0), v.max(axis=0))    # anti-ideal solution

    d_best = np.sqrt(((v - best) ** 2).sum(axis=1))            # step 4: distances
    d_worst = np.sqrt(((v - worst) ** 2).sum(axis=1))
    total = d_best + d_worst
    closeness = np.divide(d_worst, total, out=np.zeros_like(total), where=total != 0)  # step 5

    idx, cols = values.index, values.columns
    closeness = pd.Series(closeness, index=idx)
    return {
        "normalized": pd.DataFrame(r, index=idx, columns=cols),
        "weighted": pd.DataFrame(v, index=idx, columns=cols),
        "ideal": pd.DataFrame([best, worst], index=["Ideal (best)", "Anti-ideal (worst)"], columns=cols),
        "d_best": pd.Series(d_best, index=idx),
        "d_worst": pd.Series(d_worst, index=idx),
        "closeness": closeness,
        "rank": closeness.rank(ascending=False, method="min").astype(int),
    }


def recommend(dm, tp):
    """Final choice: best average rank of the two techniques, TOPSIS rank breaks ties."""
    table = pd.DataFrame({"avg": (dm["rank"] + tp["rank"]) / 2, "topsis": tp["rank"]})
    return table.sort_values(["avg", "topsis"]).index[0]


def sensitivity(values, weights, types, change=0.5):
    """Change each weight by -change and +change (others re-normalized) and see who wins."""
    rows = []
    pct = int(change * 100)
    for i, name in enumerate(values.columns):
        for label, factor in ((f"-{pct}%", 1 - change), (f"+{pct}%", 1 + change)):
            w = weights.copy()
            w[i] = w[i] * factor
            w = w / w.sum()
            dm = decision_matrix(values, w, types)
            tp = topsis(values, w, types)
            rows.append({
                "Criterion": name,
                "Weight change": label,
                "Decision Matrix winner": dm["total"].idxmax(),
                "TOPSIS winner": tp["closeness"].idxmax(),
                "Recommendation": recommend(dm, tp),
            })
    return pd.DataFrame(rows)
