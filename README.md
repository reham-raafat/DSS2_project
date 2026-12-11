# Branch Location Decision Support System

Web app that helps a retail company choose where to open a new branch. Built for the DSS Project 2026–2027.

**Live app:** https://YOUR-APP-NAME.streamlit.app

**Team:** add names here

## What it does
The user describes the problem, edits the criteria and the candidate locations, and the app ranks the locations with two techniques:

1. **Weighted Decision Matrix** – raw values are rescaled to 1–10 scores, multiplied by the criteria weights and added up.
2. **TOPSIS** – the best location is the one closest to the ideal solution and furthest from the worst one.

Both techniques solve the same problem with the same data, so the results can be compared. Everything recalculates when the input changes.

## App sections
| Tab | Content |
|---|---|
| A. Problem Definition | Company, problem, goal, alternatives and criteria |
| B. Data Input | Editable criteria table (weight, benefit/cost) and locations table |
| C. Apply Techniques | Step-by-step tables and charts for both techniques |
| D. Results & Recommendation | Rankings, charts, comparison, explanation, CSV download |

## Run locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Project structure
```
app.py            Streamlit interface
methods.py        Decision Matrix and TOPSIS calculations
data/             Sample criteria and locations (editable in the app)
.streamlit/       Theme
requirements.txt
```

## Notes
- The sample values are example numbers. Replace them in the app with the team's own data.
- If the two techniques disagree, the app recommends the location with the best average rank.
