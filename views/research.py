import streamlit as st
import plotly.graph_objects as go

from src.backend import compare_share_methods
from src.editorial import research_figure
from src.ui import dataset

st.html('<header class="editor-spread"><div><small>Research / San Francisco</small>'
        '<h1>From data to discovery.</h1><p>One city can look different depending on what you count. '
        'Explore how geography and statistical choices shape a result.</p></div>'
        + research_figure() + '</header>')
steps = [("↓", "Collect", "Trace each release to its source."),
         ("≋", "Harmonize", "Match boundaries and periods."),
         ("▧", "Visualize", "Map values in their native units."),
         ("≈", "Analyze", "Compare counts and denominators."),
         ("✓", "Validate", "Check exclusions and uncertainty.")]
st.html('<ol class="method-strip">' + "".join(
    f'<li><span aria-hidden="true">{symbol}</span><strong>{name}</strong><p>{detail}</p></li>'
    for symbol, name, detail in steps) + '</ol>')
st.subheader("How does the county share depend on the weighting?")
_, frame = dataset()
group = st.selectbox("Population measure", ["hispanic", "foreign_born"],
                     format_func={"hispanic": "Hispanic or Latino share", "foreign_born": "Foreign-born share"}.get)
result = compare_share_methods(frame[group], frame.population)
left, right = st.columns(2)
left.metric("Population-weighted share", f"{result['resident_weighted_pct']:.2f}%")
right.metric("Mean tract share", f"{result['mean_tract_pct']:.2f}%")
shares = [result["resident_weighted_pct"], result["mean_tract_pct"]]
chart = go.Figure(go.Bar(
    x=shares, y=["Population-weighted", "Equal weight per tract"], orientation="h",
    marker_color=["#6851AD", "#A99AD8"], hovertemplate="%{y}: %{x:.2f}%<extra></extra>"))
chart.update_layout(height=175, xaxis=dict(range=[0, 100], ticksuffix="%", title="Share of population"),
                    yaxis_autorange="reversed", margin=dict(l=5, r=12, t=5, b=5))
st.plotly_chart(chart, width="stretch")
st.write("The first measure divides the combined group count by the combined population. "
         "The second averages the percentages of individual tracts. Small tracts carry the same weight "
         "as large ones in the second calculation.")
st.caption(f"ACS 2019–2023 five-year estimates · {result['valid_tracts']} populated tracts · "
           f"{result['excluded_tracts']} excluded for missing counts or zero population. "
           "These descriptive estimates carry sampling uncertainty.")
st.page_link("views/people.py", label="Explore these populations on the map →")

st.subheader("Research questions under exploration")
st.write("Where do tree inventory records and public facilities cluster across census tracts? "
         "These candidate questions require compatible boundaries. Facility counts measure locations; "
         "resident travel times require additional evidence.")
st.page_link("views/open_data.py", label="Inspect sources and download the data →")
st.page_link("views/environment.py", label="Explore environmental conditions →")
st.page_link("views/opportunity.py", label="Explore public resources →")
