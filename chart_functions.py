"""
Chart-building functions for the D'Evelyn Student Satisfaction Survey app.

These were originally developed and tested in devlyn-eda-1.ipynb.
This file is the "runtime" copy — the Dash app imports from here.

If you improve a chart function, update it here (the app will pick it up
immediately) and optionally copy the change back into the notebook.
"""

import plotly.graph_objects as go

BELONGING_MAP = {
    1: "strongly disagree",
    2: "disagree",
    3: "neutral",
    4: "agree",
    5: "strongly agree",
}

LIKERT_ORDER = ["strongly disagree", "disagree", "neutral", "agree", "strongly agree"]
DURATION_ORDER = [
    "less than 15 minutes", "15-30 minutes", "30-45 minutes",
    "45 minutes-1 hour", "1-2 hours", "2 or more hours",
]


def wrap_title(text, max_length=99):
    """Break a long title into multiple lines (joined with <br>) so it
    doesn't run off the edge of the chart."""
    words = text.split()
    lines = []
    current_line = ""
    for word in words:
        if len(current_line) + len(word) + 1 > max_length:
            lines.append(current_line)
            current_line = word
        else:
            current_line = current_line + " " + word
    lines.append(current_line)
    return "<br>".join(lines)


def make_likert_chart(df, column, title, row_label=None):
    """Diverging stacked bar for a single agree/disagree column."""
    scale_only = df[column][df[column] != "N/A"]
    na_count = (df[column] == "N/A").sum()
    skip_count = df[column].isnull().sum()

    pct = scale_only.value_counts(normalize=True) * 100
    pct.index = pct.index.str.lower()
    pct = pct.reindex(LIKERT_ORDER).fillna(0)

    sd, d, n, a, sa = (pct["strongly disagree"], pct["disagree"], pct["neutral"],
                       pct["agree"], pct["strongly agree"])
    n_half = n / 2

    segments = {
        "strongly disagree": {"base": -(n_half + d + sd), "width": sd},
        "disagree": {"base": -(n_half + d), "width": d},
        "neutral (left)": {"base": -n_half, "width": n_half},
        "neutral (right)": {"base": 0, "width": n_half},
        "agree": {"base": n_half, "width": a},
        "strongly agree": {"base": n_half + a, "width": sa},
    }
    colors = {
        "agree": "green", "strongly agree": "darkgreen",
        "neutral (left)": "yellow", "neutral (right)": "yellow",
        "disagree": "red", "strongly disagree": "darkred",
    }

    fig = go.Figure()
    for name, seg in segments.items():
        fig.add_trace(go.Bar(
            y=[row_label], x=[seg["width"]], base=[seg["base"]],
            orientation="h", name=name, marker_color=colors[name],
        ))

    fig.update_layout(barmode="overlay")
    fig.update_layout(title_text=wrap_title(title) + f"<br>N/A count: {na_count},  Skip count: {skip_count}")
    fig.update_xaxes(title_text="Percentage of Respondents")
    return fig


def make_grouped_likert_chart(df, likert_lookup, base_question):
    """All subjects under one base_question, stacked as separate rows
    on the same diverging chart."""
    rows = likert_lookup[likert_lookup["base_question"] == base_question]
    combined_fig = go.Figure()
    is_first = True

    for _, row in rows.iterrows():
        column = row["column_name"]
        sub_item = row["sub_item"]
        small_fig = make_likert_chart(df, column, base_question, row_label=sub_item)
        for trace in small_fig.data:
            if not is_first:
                trace.update(showlegend=False)
        combined_fig.add_traces(small_fig.data)
        is_first = False

    combined_fig.update_layout(barmode="overlay")
    combined_fig.update_layout(title_text=wrap_title(base_question))
    combined_fig.update_xaxes(title_text="Percentage of Respondents")
    return combined_fig


def make_duration_chart(df, column, title, row_label=None):
    """Stacked bar for a single time-duration column (e.g. homework time)."""
    na_count = (df[column] == "N/A").sum()
    skip_count = df[column].isnull().sum()

    scale_only = df[column][df[column] != "N/A"]
    pct = scale_only.value_counts(normalize=True) * 100
    pct = pct.reindex(DURATION_ORDER).fillna(0)

    label = row_label if row_label else "Response"
    colors = ["#fee5d9", "#fcbba1", "#fc9272", "#fb6a4a", "#de2d26", "#a50f15"]

    fig = go.Figure()
    for bucket, color in zip(DURATION_ORDER, colors):
        fig.add_trace(go.Bar(
            y=[label], x=[pct[bucket]], orientation="h",
            name=bucket, marker_color=color,
        ))

    fig.update_layout(barmode="stack")
    fig.update_layout(title_text=wrap_title(title) + f"<br>N/A count: {na_count}, Skip count: {skip_count}")
    fig.update_xaxes(title_text="Percentage of Respondents")
    return fig


def make_grouped_duration_chart(df, likert_lookup, base_question):
    """All subjects under a time-duration base_question, stacked as rows."""
    rows = likert_lookup[likert_lookup["base_question"] == base_question]
    combined_fig = go.Figure()
    is_first = True

    for _, row in rows.iterrows():
        column = row["column_name"]
        sub_item = row["sub_item"]
        small_fig = make_duration_chart(df, column, base_question, row_label=sub_item)
        for trace in small_fig.data:
            if not is_first:
                trace.update(showlegend=False)
        combined_fig.add_traces(small_fig.data)
        is_first = False

    combined_fig.update_layout(barmode="stack")
    combined_fig.update_layout(title_text=wrap_title(base_question))
    combined_fig.update_xaxes(title_text="Percentage of Respondents")
    return combined_fig


def make_multiselect_chart(df, column, title):
    """Horizontal bar of option frequencies for a checkbox-style question."""
    na_count = (df[column] == "N/A").sum()
    skip_count = df[column].isnull().sum()

    scale_only = df[column][df[column] != "N/A"].dropna()
    total_respondents = len(scale_only)

    exploded = scale_only.str.split(",").explode().str.lstrip()
    counts = exploded.value_counts()
    pct = (counts / total_respondents) * 100

    fig = go.Figure(go.Bar(x=pct.values, y=pct.index, orientation="h"))
    fig.update_layout(title_text=wrap_title(title) + f"<br>N/A count: {na_count}, Skip count: {skip_count}")
    fig.update_xaxes(title_text="Percentage of Respondents")
    return fig


def make_belonging_chart(df, column, title, row_label=None):
    """Diverging chart for the 1-5 numeric belonging-scale question."""
    df_temp = df.copy()
    df_temp[column] = df_temp[column].map(BELONGING_MAP)

    na_count = 0  # this column never uses the literal string "N/A"
    skip_count = df_temp[column].isnull().sum()

    scale_only = df_temp[column].dropna()
    pct = scale_only.value_counts(normalize=True) * 100
    pct = pct.reindex(LIKERT_ORDER).fillna(0)

    sd, d, n, a, sa = (pct["strongly disagree"], pct["disagree"], pct["neutral"],
                       pct["agree"], pct["strongly agree"])
    n_half = n / 2

    segments = {
        "strongly disagree": {"base": -(n_half + d + sd), "width": sd},
        "disagree": {"base": -(n_half + d), "width": d},
        "neutral (left)": {"base": -n_half, "width": n_half},
        "neutral (right)": {"base": 0, "width": n_half},
        "agree": {"base": n_half, "width": a},
        "strongly agree": {"base": n_half + a, "width": sa},
    }
    colors = {
        "agree": "green", "strongly agree": "darkgreen",
        "neutral (left)": "yellow", "neutral (right)": "yellow",
        "disagree": "red", "strongly disagree": "darkred",
    }

    label = row_label if row_label else title
    fig = go.Figure()
    for name, seg in segments.items():
        fig.add_trace(go.Bar(
            y=[label], x=[seg["width"]], base=[seg["base"]],
            orientation="h", name=name, marker_color=colors[name],
        ))

    fig.update_layout(barmode="overlay")
    fig.update_layout(title_text=wrap_title(title) + f"<br>N/A count: {na_count}, Skip count: {skip_count}")
    fig.update_xaxes(title_text="Percentage of Respondents")
    return fig


def make_non_grid_chart(df, non_grid_lookup, column_name):
    """Dispatcher for single-column (non-grid) questions: picks the right
    chart function based on this column's scale_type."""
    row = non_grid_lookup[non_grid_lookup["column_name"] == column_name]
    if row.empty:
        return None
    scale_type = row["scale_type"].iloc[0]

    if scale_type in ["open_text", "excluded_open_text", "metadata"]:
        return None
    elif scale_type == "belonging_scale":
        return make_belonging_chart(df, column_name, column_name)
    elif scale_type in ["single_select", "multi_select"]:
        return make_multiselect_chart(df, column_name, column_name)
    return None
