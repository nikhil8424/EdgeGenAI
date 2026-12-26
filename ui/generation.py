import streamlit as st
from .common import post, latest, table, export_buttons, pretty, select_artifact


def data_studio(project, artifacts):
    root = f"/projects/{project['id']}"
    st.subheader("Generation controls")
    with st.form("dataset-controls"):
        a, b, c = st.columns(3)
        count = a.selectbox("Dataset size", [10, 50, 100, 500, 1000], index=2)
        seed = b.number_input("Random seed", value=42, step=1)
        mode = c.selectbox("Generation mode", ["realistic", "random"])
        submit = st.form_submit_button("Generate dataset", type="primary")
    if submit:
        post(root + "/datasets", {"count": count, "seed": seed, "mode": mode})
        st.rerun()
    row = select_artifact(artifacts, "dataset", "Dataset history")
    if row:
        data = row["data"]
        st.subheader("Dataset preview")
        st.caption(f"{data['count']} records · seed {data['seed']} · {data['method']} · {data['milliseconds']} ms")
        table(data["records"][:100])
        export_buttons(row, ["json", "csv"])
    else:
        st.info("Generate a dataset to preview and export records.")


def edge_lab(project, artifacts, config):
    st.subheader("Scenario generator")
    with st.form("edge-controls"):
        a, b = st.columns(2)
        modes = ["rules", "mutation", "pairwise", "adaptive"]
        if config["gemini_configured"]:
            modes.append("hybrid")
        mode = a.selectbox("Generation mode", modes)
        seed = b.number_input("Random seed", value=42, step=1)
        submit = st.form_submit_button("Generate scenarios", type="primary")
    if submit:
        post(f"/projects/{project['id']}/suites", {"seed": seed, "mode": mode})
        st.rerun()
    suite = select_artifact(artifacts, "suite", "Suite history")
    if not suite:
        st.info("Generate scenarios to inspect their inputs.")
        return
    cases = suite["data"]["cases"]
    st.subheader(f"Generated scenarios · {len(cases)}")
    if suite["data"].get("stats"):
        st.json(suite["data"]["stats"])
    if cases:
        index = st.selectbox("Inspect scenario", range(len(cases)),
                             format_func=lambda i: f"{cases[i]['id']} · {cases[i]['name']}")
        case = cases[index]
        st.caption(f"{case['category']} · {case['severity']} · Expected {case['expected']}")
        st.write(case["reason"])
        st.json(case["payload"])
        with st.expander("Scenario metadata"):
            st.json(case)
