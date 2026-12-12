from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

import methods

st.set_page_config(page_title="Branch Location DSS", page_icon="📍", layout="wide")

DATA_DIR = Path(__file__).parent / "data"


def load_defaults():
    crit = pd.read_csv(DATA_DIR / "sample_criteria.csv")
    locs = pd.read_csv(DATA_DIR / "sample_locations.csv")
    return crit, locs


def reset_state():
    crit, locs = load_defaults()
    st.session_state.ver = st.session_state.get("ver", 0) + 1   # new editor keys = fresh editors
    st.session_state.criteria_base = crit
    st.session_state.criteria_latest = crit
    st.session_state.matrix_base = locs
    st.session_state.matrix_latest = locs
    st.session_state.matrix_key = None


def build_matrix(latest, names):
    """Keep the old values for criteria that still exist, new criteria start at 0."""
    out = pd.DataFrame({"Location": latest["Location"].values})
    for n in names:
        out[n] = latest[n].values if n in latest.columns else 0.0
    return out


if "ver" not in st.session_state:
    reset_state()
    st.session_state.company = "Delta Home Stores"
    st.session_state.problem = (
        "The company wants to open a new branch in Greater Cairo and has to choose "
        "one location out of several candidates."
    )
    st.session_state.goal = "Pick the location with the best balance of cost, customers and logistics."

ver = st.session_state.ver

# ---------- sidebar ----------
with st.sidebar:
    st.header("Branch Location DSS")
    st.caption("Decision Matrix + TOPSIS")
    if st.button("Reset to sample data"):
        reset_state()
        st.rerun()
    st.markdown(
        "**How to use**\n\n"
        "1. Describe the problem (A)\n"
        "2. Edit criteria and location data (B)\n"
        "3. See each technique step by step (C)\n"
        "4. Read the recommendation (D)"
    )

st.title("📍 New Branch Location – Decision Support System")

tab_a, tab_b, tab_c, tab_d = st.tabs(
    ["A. Problem Definition", "B. Data Input", "C. Apply Techniques", "D. Results & Recommendation"]
)

# ---------- B. data input (built first so the other tabs see fresh data) ----------
with tab_b:
    st.subheader("Decision criteria")
    st.caption("Weight = importance (any scale, it is normalized later). Cost = lower is better, Benefit = higher is better.")
    crit_edit = st.data_editor(
        st.session_state.criteria_base,
        num_rows="dynamic",
        hide_index=True,
        key=f"crit_{ver}",
        column_config={
            "Criterion": st.column_config.TextColumn("Criterion"),
            "Weight": st.column_config.NumberColumn("Weight", min_value=0.0, step=1.0),
            "Type": st.column_config.SelectboxColumn("Type", options=methods.TYPES, required=True),
        },
    )
    st.session_state.criteria_latest = crit_edit

    names = list(dict.fromkeys(
        str(n).strip() for n in crit_edit["Criterion"].dropna() if str(n).strip()
    ))

    st.subheader("Candidate locations")
    st.caption("One row per location, one column per criterion. Renaming a criterion clears its column.")
    key = f"mat_{ver}_{'|'.join(names)}"
    if st.session_state.matrix_key != key:
        st.session_state.matrix_base = build_matrix(st.session_state.matrix_latest, names)
        st.session_state.matrix_key = key
    mat_edit = st.data_editor(
        st.session_state.matrix_base, num_rows="dynamic", hide_index=True, key=key
    )
    st.session_state.matrix_latest = mat_edit

data, errors = methods.clean_inputs(crit_edit, mat_edit)

# ---------- A. problem definition ----------
with tab_a:
    st.subheader("Business problem")
    st.text_input("Company", key="company")
    st.text_area("Problem description", key="problem")
    st.text_input("Decision goal", key="goal")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Alternatives (locations)**")
        locs_now = [str(x) for x in mat_edit["Location"].dropna() if str(x).strip()]
        st.write(", ".join(locs_now) if locs_now else "None yet")
    with c2:
        st.markdown("**Criteria**")
        for _, row in crit_edit.dropna(how="all").iterrows():
            st.write(f"- {row['Criterion']} ({row['Type']}, weight {row['Weight']})")

if errors:
    for tab in (tab_c, tab_d):
        with tab:
            for e in errors:
                st.error(e)
            st.info("Fix the data in tab B to see the results.")
    st.stop()

values, weights, types = data["values"], data["weights"], data["types"]
dm = methods.decision_matrix(values, weights, types)
tp = methods.topsis(values, weights, types)

# ---------- C. apply techniques ----------
with tab_c:
    st.subheader("Technique 1: Weighted Decision Matrix")
    with st.expander("How it works"):
        st.markdown(
            "1. Each raw value is rescaled to a 1–10 score (for Cost criteria the lowest value gets 10).\n"
            "2. Each score is multiplied by its normalized weight.\n"
            "3. Weighted scores are added up. Highest total wins."
        )
    st.write("Scores (1–10)")
    st.dataframe(dm["scores"].round(2))
    st.write("Weighted scores")
    st.dataframe(dm["weighted"].round(3))

    stack = dm["weighted"].reset_index().melt(id_vars="Location", var_name="Criterion", value_name="Points")
    fig_stack = px.bar(stack, x="Location", y="Points", color="Criterion", template="plotly_dark",
                       title="Where each location gets its points")
    st.plotly_chart(fig_stack)

    st.divider()
    st.subheader("Technique 2: TOPSIS")
    with st.expander("How it works"):
        st.markdown(
            "1. Normalize each column: value / sqrt(sum of squares).\n"
            "2. Multiply by the weights.\n"
            "3. Find the ideal solution (best value per criterion) and the anti-ideal (worst value).\n"
            "4. Measure each location's distance to both.\n"
            "5. Closeness = distance to worst / (distance to best + distance to worst). Highest closeness wins."
        )
    st.write("Normalized matrix")
    st.dataframe(tp["normalized"].round(4))
    st.write("Weighted normalized matrix")
    st.dataframe(tp["weighted"].round(4))
    st.write("Ideal and anti-ideal solutions")
    st.dataframe(tp["ideal"].round(4))
    st.write("Distances and closeness")
    st.dataframe(pd.DataFrame({
        "Distance to ideal": tp["d_best"],
        "Distance to anti-ideal": tp["d_worst"],
        "Closeness": tp["closeness"],
    }).round(4))

# ---------- D. results ----------
with tab_d:
    results = pd.DataFrame({
        "Decision Matrix score": dm["total"],
        "Decision Matrix rank": dm["rank"],
        "TOPSIS closeness": tp["closeness"],
        "TOPSIS rank": tp["rank"],
    })
    results["Average rank"] = (results["Decision Matrix rank"] + results["TOPSIS rank"]) / 2
    results = results.sort_values(["Average rank", "TOPSIS rank"])

    top_dm = dm["total"].idxmax()
    top_tp = tp["closeness"].idxmax()
    # if the two methods disagree, use the best average rank, TOPSIS breaks ties
    final = results.index[0]

    if top_dm == top_tp:
        st.success(f"Recommended location: **{final}** (ranked first by both techniques)")
    else:
        st.warning(
            f"The techniques disagree: Decision Matrix picks **{top_dm}**, TOPSIS picks **{top_tp}**. "
            f"Best overall (lowest average rank): **{final}**."
        )

    k1, k2, k3 = st.columns(3)
    k1.metric("Decision Matrix winner", top_dm, f"{dm['total'].max():.2f} / 10")
    k2.metric("TOPSIS winner", top_tp, f"{tp['closeness'].max():.3f} closeness")
    rank_corr = dm["rank"].corr(tp["rank"])
    rank_text = "n/a" if pd.isna(rank_corr) else f"{rank_corr:.2f}"
    k3.metric("Rank agreement", rank_text, "1 = identical rankings", delta_color="off")

    st.subheader("Ranking of alternatives")
    st.dataframe(results.round(3))

    g1, g2 = st.columns(2)
    with g1:
        d1 = dm["total"].sort_values().reset_index()
        d1.columns = ["Location", "Score"]
        st.plotly_chart(px.bar(d1, x="Score", y="Location", orientation="h", template="plotly_dark",
                               title="Decision Matrix total score"))
    with g2:
        d2 = tp["closeness"].sort_values().reset_index()
        d2.columns = ["Location", "Closeness"]
        st.plotly_chart(px.bar(d2, x="Closeness", y="Location", orientation="h", template="plotly_dark",
                               title="TOPSIS closeness to ideal"))

    w_df = pd.DataFrame({"Criterion": values.columns, "Weight %": weights * 100})
    st.plotly_chart(px.bar(w_df, x="Criterion", y="Weight %", template="plotly_dark",
                           title="Criteria weights (normalized)"))

    st.subheader("Sensitivity analysis")
    st.caption(
        "Each criterion's weight is decreased and increased by 50% (the other weights are "
        "re-normalized). Does the recommendation change?"
    )
    sens = methods.sensitivity(values, weights, types)
    changed = int((sens["Recommendation"] != final).sum())
    if changed == 0:
        st.success(f"The recommendation ({final}) stays the same in all {len(sens)} tested scenarios, so it is stable.")
    else:
        st.warning(
            f"The recommendation changes in {changed} of {len(sens)} scenarios, "
            "so the decision is sensitive to the weights. Check them carefully with the team."
        )
    st.dataframe(sens, hide_index=True)

    st.subheader("Why this location?")
    strengths = dm["weighted"].loc[final].sort_values(ascending=False).head(2).index.tolist()
    weakest = dm["scores"].loc[final].idxmin()
    st.write(
        f"**{final}** has the best combined position across both techniques. "
        f"Its strongest contributions come from **{strengths[0]}** and **{strengths[1]}**. "
        f"Its weakest point is **{weakest}**, so it should be checked before signing the lease."
    )
    if top_dm != top_tp:
        st.write(
            "The two methods score differently: the Decision Matrix adds up scaled scores, so a very good "
            "result on one criterion can cover a weak one. TOPSIS measures the distance to the ideal and "
            "the worst case, so it punishes weak spots more. Reviewing the weights in tab B may help the team decide."
        )

    st.download_button(
        "Download results (CSV)",
        data=results.round(4).to_csv().encode("utf-8"),
        file_name="branch_location_results.csv",
        mime="text/csv",
    )
