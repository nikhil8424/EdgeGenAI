import plotly.graph_objects as go
import pandas as pd
import streamlit as st
from .common import get, go as navigate


def render():
    st.caption("INTELLIGENT FUNCTIONAL TESTING")
    st.title("EdgeGen AI")
    st.markdown("**Generate. Stress-Test. Discover.**")
    st.caption("Your local workspace for synthetic data and adaptive functional testing.")
    if st.button("Create project", type="primary"):
        navigate("Projects")
    stats = get("/overview")
    st.subheader("Workspace overview")
    metrics = [("Projects", "projects"), ("Synthetic records", "records"),
               ("Generated cases", "cases"), ("Tests executed", "executed"),
               ("Passed", "passed"), ("Failed", "failed"), ("Potential defects", "defects"),
               ("Constraint coverage", "constraint_coverage")]
    for group in (metrics[:4], metrics[4:]):
        for col, (label, key) in zip(st.columns(4), group):
            col.metric(label, f"{stats[key]}%" if key.endswith("coverage") else stats[key])
    left, right = st.columns(2)
    with left:
        st.subheader("Execution outcomes")
        if stats["executed"]:
            fig = go.Figure(go.Pie(labels=["Passed", "Failed"], values=[stats["passed"], stats["failed"]],
                                   hole=.68, marker_colors=["#42c9a0", "#f16c83"]))
            fig.update_layout(template="plotly_dark", height=280, margin=dict(t=10, b=10, l=10, r=10))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Run a suite to populate execution outcomes.")
    with right:
        st.subheader("Edge-case distribution")
        if stats["categories"]:
            st.bar_chart(pd.Series(stats["categories"], name="Requests"))
        else:
            st.info("Executed categories will appear here.")
    st.subheader("Coverage breakdown")
    for key in ("constraint", "boundary", "category"):
        value = stats[key + "_coverage"]
        st.write(f"{key.title()} · {value}%")
        st.progress(min(1.0, value/100))
    if stats["timeline"]:
        st.subheader("Execution timeline")
        frame = pd.DataFrame(stats["timeline"])[["id", "passed", "failed"]].set_index("id")
        st.line_chart(frame, x_label="Run", y_label="Requests")
    if stats["endpoints"]:
        st.subheader("Endpoint activity")
        st.bar_chart(pd.Series(stats["endpoints"], name="Requests"))
