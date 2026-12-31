"""
D'Evelyn Student Satisfaction Survey — Dash app.

This app is the "runtime" half of the pipeline. It does NOT read the raw
Excel exports or do any has_na / split / explode logic — all of that
happens once a year in the data-prep notebook. This app reads:

    data/likert_lookup.csv    (shared across years — question wording is stable)
    data/non_grid_lookup.csv  (shared across years)
    data/<year>/final_df.csv  (one subfolder per survey year, e.g. data/2025-2026/)

To add a new year: re-run the notebook, create a new data/<year>/ folder,
drop that year's final_df.csv into it, restart the app. The Year dropdown
picks up new folders automatically — no code changes needed. The lookup
CSVs only need updating if the survey questions themselves change.
"""

import os
import pandas as pd
from dash import Dash, dcc, html, Input, Output

from chart_functions import (
    make_grouped_likert_chart,
    make_grouped_duration_chart,
    make_non_grid_chart,
)

# ---------------------------------------------------------------------------
# 1. Discover and load every year's data, tag each row with its year
# ---------------------------------------------------------------------------
DATA_DIR = "data"

# Toggle for presenting to stakeholders: "buttons" or "dropdown".
# Both sets of CSS rules already live in assets/style.css — only the
# component built below changes. No second stylesheet needed.
GRADE_CONTROL_STYLE = "buttons"

likert_lookup = pd.read_csv(f"{DATA_DIR}/likert_lookup.csv")
non_grid_lookup = pd.read_csv(f"{DATA_DIR}/non_grid_lookup.csv")

# Each subfolder of data/ (e.g. "2025-2026") holds one year's final_df.csv.
# Sorted with the most recent year first, so it's the default selection below.
year_folders = sorted(
    (name for name in os.listdir(DATA_DIR)
     if os.path.isfile(os.path.join(DATA_DIR, name, "final_df.csv"))),
    reverse=True,
)

year_frames = []
for year in year_folders:
    df_year = pd.read_csv(
        f"{DATA_DIR}/{year}/final_df.csv", keep_default_na=False, na_values=[""]
    )
    df_year["Survey Year"] = year  # tag every row so we can filter by year later
    year_frames.append(df_year)

final_df = pd.concat(year_frames, ignore_index=True)

# ---------------------------------------------------------------------------
# 2. Build the combined dropdown options list
#    Each option's `value` is "kind|key" so the callback knows instantly
#    which lookup table and which chart function to use — no guessing,
#    no searching both tables.
# ---------------------------------------------------------------------------
EXCLUDED_NON_GRID_TYPES = {"open_text", "excluded_open_text", "metadata"}

likert_options = [
    {"label": bq, "value": f"likert|{bq}"}
    for bq in sorted(likert_lookup["base_question"].unique())
]

non_grid_options = [
    {"label": row["column_name"], "value": f"nongrid|{row['column_name']}"}
    for _, row in non_grid_lookup.iterrows()
    if row["scale_type"] not in EXCLUDED_NON_GRID_TYPES
]

question_options = likert_options + non_grid_options

# Grade dropdown: "All" (whole school) plus each grade found in the data
grade_options = [{"label": "Whole School", "value": "All"}] + [
    {"label": f"Grade {g}", "value": g}
    for g in sorted(final_df["Grade Level"].unique())
]

# Year dropdown: one option per year-folder discovered above, most recent first.
# A plain Dropdown (not buttons) on purpose — this list only grows over time,
# and a button row would get crowded after several years.
year_options = [{"label": year, "value": year} for year in year_folders]

# Build the grade selector as either a button group or a classic dropdown.
# Both branches use the same id ("grade-dropdown") and expose the same
# "value" prop, so the callback below never needs to know which one is active.
if GRADE_CONTROL_STYLE == "buttons":
    grade_control = dcc.RadioItems(
        id="grade-dropdown",
        options=grade_options,
        value="All",
        className="grade-button-group",
    )
else:
    grade_control = dcc.Dropdown(
        id="grade-dropdown",
        options=grade_options,
        value="All",
        clearable=False,
    )

# ---------------------------------------------------------------------------
# 3. Layout
# ---------------------------------------------------------------------------
app = Dash(__name__)

app.layout = html.Div([
    # Header — forest green, jaguar-spot texture (styled in assets/style.css)
    html.Div(className="app-header", children=[
        html.P("D'Evelyn Jr/Sr High School", className="app-eyebrow"),
        html.H1("Student Satisfaction Survey", className="app-title"),
    ]),

    html.Div(className="app-body", children=[
        # Controls card: year + question + grade, left to right by scope
        # (which year -> which question -> which grade), broadest first
        html.Div(className="controls-card", children=[
            html.Div(className="control-group", children=[
                html.Label("Survey Year", className="control-label"),
                dcc.Dropdown(
                    id="year-dropdown",
                    options=year_options,
                    value=year_options[0]["value"],  # default: most recent year
                    clearable=False,
                ),
            ]),
            html.Div(className="control-group", children=[
                html.Label("Question", className="control-label"),
                dcc.Dropdown(
                    id="question-dropdown",
                    options=question_options,
                    value=question_options[0]["value"],  # default: first question
                    clearable=False,
                ),
            ]),
            html.Div(className="control-group", children=[
                html.Label("Grade Level", className="control-label"),
                grade_control,
            ]),
        ]),

        # Chart card
        html.Div(className="chart-card", children=[
            dcc.Graph(id="survey-chart"),
        ]),
    ]),

    html.Div(className="app-footer", children=[
        "Built for D'Evelyn staff use \u2014 data refreshes by swapping files in data/, no code changes needed.",
    ]),
])


# ---------------------------------------------------------------------------
# 4. Callback: question + grade selection -> chart
# ---------------------------------------------------------------------------
@app.callback(
    Output("survey-chart", "figure"),
    Input("year-dropdown", "value"),
    Input("question-dropdown", "value"),
    Input("grade-dropdown", "value"),
)
def update_chart(selected_year, selected_question, selected_grade):
    # Filter down step by step: year first, then grade (or everyone, if "All")
    df_scope = final_df[final_df["Survey Year"] == selected_year]

    if selected_grade != "All":
        df_scope = df_scope[df_scope["Grade Level"] == selected_grade]

    kind, key = selected_question.split("|", 1)

    if kind == "nongrid":
        fig = make_non_grid_chart(df_scope, non_grid_lookup, key)
    else:  # kind == "likert"
        # Grid questions come in two flavors: agree/disagree scale, or
        # time-duration scale (Q6). Check which one this base_question is.
        scale_type = likert_lookup.loc[
            likert_lookup["base_question"] == key, "scale_type"
        ].iloc[0]
        if scale_type == "time_duration":
            fig = make_grouped_duration_chart(df_scope, likert_lookup, key)
        else:
            fig = make_grouped_likert_chart(df_scope, likert_lookup, key)

    return fig


if __name__ == "__main__":
    app.run(debug=False)
