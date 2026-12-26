import json
import streamlit as st
from . import dashboard, generation, testing, insights
from .common import get, post, client, heading, go, pretty, table

PAGES = ["Overview", "Projects", "API Workspace", "Schema Inspector", "Data Studio",
         "Edge Lab", "Test Scenarios", "Execution Center", "Coverage Analysis",
         "AI Insights", "Reports", "Settings"]
DESCRIPTIONS = {
    "Projects": "Manage project workspaces and their history.",
    "API Workspace": "Import and review an application contract.",
    "Schema Inspector": "Inspect, validate and edit the active schema.",
    "Data Studio": "Generate reproducible fictional datasets.",
    "Edge Lab": "Generate functional boundary and validation scenarios.",
    "Test Scenarios": "Review generated executable scenarios.",
    "Execution Center": "Run local functional tests and inspect their evidence.",
    "Coverage Analysis": "Measure coverage and compare generation methods.",
    "AI Insights": "Review observed mismatches and AI hypotheses.",
    "Reports": "Download datasets and execution reports.",
    "Settings": "Inspect local configuration and AI availability.",
}


def render():
    st.set_page_config(page_title="EdgeGen AI", page_icon="◈", layout="wide", initial_sidebar_state="expanded")
    config = get("/config")
    projects = get("/projects")
    if "pending_page" in st.session_state:
        st.session_state["page"] = st.session_state.pop("pending_page")
    if "pending_project" in st.session_state:
        st.session_state["project_id"] = st.session_state.pop("pending_project")
    ids = [0] + [p["id"] for p in projects]
    if st.session_state.get("project_id", 0) not in ids:
        st.session_state["project_id"] = 0
    with st.sidebar:
        st.title("◈ EdgeGen AI")
        st.caption("FUNCTIONAL TESTING PLATFORM")
        st.divider()
        page = st.radio("Workspace navigation", PAGES, key="page")
        st.divider()
        selected = st.selectbox("Active project", ids, key="project_id",
                                format_func=lambda i: next((p["name"] for p in projects if p["id"] == i), "Select a project"))
        st.caption("Local workspace · Academic edition")
    project = next((p for p in projects if p["id"] == selected), None)
    artifacts = get(f"/projects/{selected}/artifacts") if project else []
    if page == "Overview":
        dashboard.render()
        return
    heading(page, DESCRIPTIONS[page])
    try:
        if page == "Projects":
            project_library(projects, config)
        elif page == "Settings":
            st.subheader("Local configuration")
            st.write("Python-only interface and application services")
            st.write("Gemini", "Configured" if config["gemini_configured"] else "Not configured")
            st.info("Set GEMINI_API_KEY in the root .env file and restart to enable Gemini.")
        elif not project:
            st.info("Select a project in the sidebar or create one first.")
            if st.button("Open projects"):
                go("Projects")
        else:
            routes = {
                "API Workspace": lambda: api_workspace(project, artifacts, config),
                "Schema Inspector": lambda: inspector(project, artifacts),
                "Data Studio": lambda: generation.data_studio(project, artifacts),
                "Edge Lab": lambda: generation.edge_lab(project, artifacts, config),
                "Test Scenarios": lambda: testing.scenarios(artifacts),
                "Execution Center": lambda: testing.execution(project, artifacts),
                "Coverage Analysis": lambda: insights.coverage(project, artifacts, config),
                "AI Insights": lambda: insights.defects(artifacts, config),
                "Reports": lambda: insights.reports(artifacts),
            }
            routes[page]()
    except (ValueError, KeyError, TypeError) as exc:
        st.error(str(exc))


def project_library(projects, config):
    st.subheader("Create project")
    with st.form("create-project"):
        name = st.text_input("Project name")
        domains = {t["key"]: t["title"] for t in config["templates"]}
        domain = st.selectbox("Domain", list(domains), format_func=domains.get)
        description = st.text_area("Description")
        submit = st.form_submit_button("Create project", type="primary")
    if submit:
        if not name.strip():
            st.error("Enter a project name.")
        else:
            p = post("/projects", {"name": name.strip(), "domain": domain, "description": description})
            schema = post("/schema/preview", {"kind": "template", "content": domain})[0]
            post(f"/projects/{p['id']}/schema", schema)
            go("API Workspace", p["id"])
    st.subheader("Project library")
    if not projects:
        st.info("No projects yet.")
    for p in projects:
        with st.expander(p["name"] + " · " + p["domain"]):
            st.write(p["description"] or "No description")
            st.caption(p["created"])
            if st.button("Open workspace", key=f"open-{p['id']}"):
                go("API Workspace", p["id"])
            confirm = st.checkbox("Confirm deletion of this project and its history", key=f"confirm-{p['id']}")
            if st.button("Delete project", key=f"delete-{p['id']}", disabled=not confirm):
                client().delete(f"/api/projects/{p['id']}")
                go("Projects", 0)


def api_workspace(project, artifacts, config):
    root = f"/projects/{project['id']}"
    st.subheader("Contract source")
    kind = st.selectbox("Input type", ["template", "openapi", "jsonschema", "sample", "natural"])
    content = ""
    if kind == "template":
        choices = {t["key"]: t["title"] for t in config["templates"]}
        content = st.selectbox("Demo template", list(choices), index=list(choices).index(project["domain"]),
                               format_func=choices.get)
    elif kind == "natural":
        content = st.text_area("Requirements", height=150)
        if not config["gemini_configured"]:
            st.info("Gemini is not configured. Set GEMINI_API_KEY in .env or enter a JSON Schema manually.")
    else:
        upload = st.file_uploader("Upload JSON or YAML", type=["json", "yaml", "yml"])
        content = st.text_area("Contract content", value=upload.getvalue().decode("utf-8-sig") if upload else "", height=200)
    key = f"preview-{project['id']}"
    if st.button("Preview contract", disabled=not content):
        st.session_state[key] = post("/schema/preview", {"kind": kind, "content": content})
    previews = st.session_state.get(key, [])
    if previews:
        index = st.selectbox("Operation", range(len(previews)), format_func=lambda i: previews[i]["title"])
        st.json(previews[index])
        if st.button("Save reviewed schema", type="primary"):
            post(root + "/schema", previews[index])
            del st.session_state[key]
            go("Schema Inspector")
    st.subheader("Schema history")
    table([{"id": a["id"], "title": a["data"]["title"], "version": a["data"]["version"],
            "source": a["data"]["source"], "created": a["created"]} for a in artifacts if a["kind"] == "schema"])


def inspector(project, artifacts):
    from .common import latest
    row = latest(artifacts, "schema")
    if not row:
        st.info("Import a schema first.")
        return
    data = row["data"]
    st.subheader("Field constraints")
    st.caption(f"{data['source']} · {data['version']}")
    schema = data["schema"]
    table([{"field": k, "type": str(v.get("type")), "required": k in schema.get("required", []),
            "constraints": pretty({a: b for a, b in v.items() if a != "type"})}
           for k, v in schema.get("properties", {}).items()])
    text = st.text_area("JSON Schema editor", pretty(schema), height=350, key=f"schema-edit-{row['id']}")
    if st.button("Save new version"):
        post(f"/projects/{project['id']}/schema", {**data, "schema": json.loads(text), "source": "user-configured"})
        st.success("Schema version saved.")
        st.rerun()
    st.subheader("Validate a payload")
    payload = st.text_area("JSON payload", "{}", key="validate-payload")
    if st.button("Validate payload"):
        result = post("/schema/validate", {"schema_definition": json.loads(text), "payload": json.loads(payload)})
        st.json(result)
