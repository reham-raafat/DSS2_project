# Branch Location Decision Support System

A web-based Decision Support System (DSS) that helps a retail company choose **where to open a new branch**. Built for the Decision Support Systems course project, 2026–2027.

**Live app:** https://dss2-branch-app.streamlit.app/

**Team:** _(write the team members' names here)_

## Business problem

A retail company (the sample uses *Delta Home Stores*) wants to open a new branch in Greater Cairo and must pick **one** location out of several candidates. Each location has different rent, customer traffic, competition, income level, accessibility and distance to the warehouse, so the best choice is not obvious. The DSS ranks the candidates and recommends one.

## Techniques used

Both techniques solve the same problem with the same data, so their results can be compared.

| # | Technique | Idea |
|---|---|---|
| 1 | **Weighted Decision Matrix** | Raw values are rescaled to a 1–10 score (for Cost criteria the lowest value gets 10), multiplied by the criteria weights and added up. |
| 2 | **TOPSIS** | Values are normalized and weighted. The best location is the one closest to the ideal solution and furthest from the worst one. |

If the two techniques disagree, the app recommends the location with the **best average rank** (TOPSIS rank breaks ties).

## App sections

| Tab | Content |
|---|---|
| A. Problem Definition | Company, problem, goal, alternatives and criteria |
| B. Data Input | Editable criteria table (weight, Benefit/Cost) and editable locations table |
| C. Apply Techniques | Step-by-step tables and charts for both techniques |
| D. Results & Recommendation | Rankings, charts, technique comparison, **sensitivity analysis**, explanation and CSV download |

Everything recalculates when the input changes. The **Reset to sample data** button in the sidebar restores the example data.

## Sensitivity analysis

Tab D tests how stable the recommendation is. Each criterion's weight is decreased and increased by 50% (the other weights are re-normalized) and the app shows who wins in each scenario. If the recommendation changes in many scenarios, the decision depends strongly on the weights and the team should review them.

## Input validation

The app shows a clear error instead of crashing when:

- there are fewer than 2 criteria or 2 locations
- a name is missing or duplicated
- a weight is not a number, is negative, or all weights are zero
- a criterion is not marked Benefit or Cost
- the data table has empty, non-numeric or negative cells

## Run locally

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub (it must be **public**).
2. Go to https://share.streamlit.io and create a new app from the repository.
3. Set the main file to `app.py` and deploy.

Free apps go to sleep after a period of inactivity. Open the link once before a presentation so it is awake.

## Project structure

```
app.py             Streamlit interface
methods.py         Input validation, Decision Matrix, TOPSIS, recommendation, sensitivity analysis
data/              Sample criteria and locations (editable in the app)
.streamlit/        Theme
requirements.txt   Python dependencies
```

## Notes

- The sample values are example numbers. Replace them in the app with the team's own data.
- The Decision Matrix rescales each column between its minimum and maximum, so scores depend on the candidates in the table. TOPSIS uses vector normalization. Because of this the two techniques can rank locations differently, and that is expected.
