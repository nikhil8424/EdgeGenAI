import streamlit as st
from .common import get, post, table, select_artifact, pretty, export_buttons


def scenarios(artifacts):
    suite = select_artifact(artifacts, "suite", "Suite history")
    if not suite:
        st.info("Generate a suite in Edge Lab first.")
        return
    cases = suite["data"]["cases"]
    categories = ["All"] + sorted({c["category"] for c in cases})
    category = st.selectbox("Category", categories)
    table([{"id": c["id"], "name": c["name"], "category": c["category"],
            "expected": c["expected"], "priority": c["priority"]}
           for c in cases if category == "All" or c["category"] == category])


def execution(project, artifacts):
    root = f"/projects/{project['id']}"
    st.subheader("Execution controls")
    suite = select_artifact(artifacts, "suite", "Select suite")
    if suite:
        cases = suite["data"]["cases"]
        if not suite["data"].get("template") or not cases:
            st.info("Execution requires an unchanged local demo template with cases.")
        else:
            ids = [c["id"] for c in cases]
            selected = st.multiselect("Cases to execute", ids, default=ids,
                                      format_func=lambda i: next(c["name"] for c in cases if c["id"] == i))
            flawed = st.checkbox("Use seeded functional defects", value=True)
            if st.button("Run selected cases", type="primary", disabled=not selected):
                post(root + "/runs", {"suite_id": suite["id"], "ids": selected, "flawed": flawed})
                st.rerun()
    else:
        st.info("Generate a suite in Edge Lab first.")
    running = any(a["kind"] == "run" and a["data"]["status"] == "running" for a in artifacts)
    run_history(project["id"], refresh=running)


def run_history(project_id, refresh):
    @st.fragment(run_every=1 if refresh else None)
    def panel():
        items = get(f"/projects/{project_id}/artifacts")
        runs = [a for a in items if a["kind"] == "run"]
        st.subheader("Run history")
        if not runs:
            st.info("No execution runs yet.")
            return
        index = st.selectbox("Inspect run", range(len(runs)),
                             format_func=lambda i: f"#{runs[i]['id']} · {runs[i]['data']['status']}",
                             key="inspect-run")
        run = runs[index]
        data = run["data"]
        st.progress(data["completed"]/max(1, data["total"]),
                    text=f"{data['status']} · {data['completed']} / {data['total']} requests")
        if data["status"] == "running":
            if st.button("Stop run"):
                post(f"/runs/{run['id']}/stop")
                st.rerun()
        results = data["results"]
        if results:
            table([{"case": r["case"]["id"], "name": r["case"]["name"], "passed": r["passed"],
                    "status": r["status"], "milliseconds": r["milliseconds"]} for r in results])
            i = st.selectbox("Inspect result", range(len(results)),
                             format_func=lambda n: results[n]["case"]["name"])
            result = results[i]
            a, b = st.columns(2)
            with a:
                st.markdown("**Request**")
                st.json(result["case"]["payload"])
                st.caption(f"{result['method']} {result['path']} · expected {result['case']['expected']}")
            with b:
                st.markdown(f"**Response · HTTP {result['status']}**")
                st.json(result["response"])
                if result["reason"]:
                    st.warning(result["reason"])
            if st.button("Reproduce this case"):
                post(f"/projects/{project_id}/runs", {"suite_id": data["suite_id"],
                     "ids": [result["case"]["id"]], "flawed": data["flawed"]})
                st.rerun()
    panel()
