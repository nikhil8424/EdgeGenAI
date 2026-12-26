import streamlit as st
from .common import get, post, latest, table, export_buttons


def coverage(project, artifacts, config):
    root = f"/projects/{project['id']}"
    result = get(root + "/coverage")
    st.subheader("Coverage measurement")
    for col, mode in zip(st.columns(2), ("generated", "executed")):
        with col:
            st.markdown(f"**{mode.title()} coverage**")
            for key in ("constraint", "boundary", "category"):
                value = result[mode][key]
                st.write(f"{key.title()} · {value}%")
                st.progress(min(1.0, value/100))
            st.caption("Categories: " + (", ".join(result[mode]["categories"]) or "None"))
    st.subheader("Untested constraints")
    st.write(result["executed"]["missing"] or "No missing constraints in the inventory.")
    st.subheader("Recommended next tests")
    table([{k: c[k] for k in ("id", "name", "category")} for c in result["recommendations"]])
    st.subheader("Academic comparison experiment")
    include_ai = st.checkbox("Include Gemini suggestions", disabled=not config["gemini_configured"])
    if st.button("Run comparison"):
        post(root + "/experiments", {"seed": 42, "budget": 30, "include_ai": include_ai})
        st.rerun()
    experiment = latest(artifacts, "experiment")
    if experiment:
        data = experiment["data"]
        table([{"method": key, **value} for key, value in data["results"].items()])
        st.write(data["methodology"])
        st.caption(data["limitations"])


def defects(artifacts, config):
    st.caption("Gemini configured" if config["gemini_configured"] else "Gemini not configured")
    rows = [a for a in artifacts if a["kind"] == "defect"]
    if not rows:
        st.info("Run a suite against the seeded demo to collect evidence.")
    for row in rows:
        data = row["data"]
        with st.expander(f"{data['category']} · {data['target']} · {data.get('occurrences', 1)} occurrences"):
            st.write(data["explanation"])
            st.json(data["evidence"])
            if data.get("ai_hypothesis"):
                st.caption("AI hypothesis")
                st.json(data["ai_hypothesis"])
            if st.button("Explain with Gemini", key=f"explain-{row['id']}", disabled=not config["gemini_configured"]):
                post(f"/defects/{row['id']}/explain")
                st.rerun()


def reports(artifacts):
    rows = [a for a in artifacts if a["kind"] in ("dataset", "run", "suite")]
    if not rows:
        st.info("No exportable records yet.")
        return
    index = st.selectbox("Export record", range(len(rows)),
                         format_func=lambda i: f"{rows[i]['kind']} #{rows[i]['id']} · {rows[i]['created'][:19]}")
    row = rows[index]
    formats = ["json"]
    if row["kind"] == "dataset":
        formats.append("csv")
    if row["kind"] == "run":
        formats.append("pdf")
    export_buttons(row, formats)
