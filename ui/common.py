import json
import pandas as pd
import streamlit as st
from backend.client import LocalClient


@st.cache_resource
def client():
    return LocalClient()


def get(path):
    return client().get("/api" + path)


def post(path, body=None):
    return client().post("/api" + path, body)


def latest(items, kind):
    return next((a for a in items if a["kind"] == kind), None)


def project_path(project):
    return f"/projects/{project['id']}"


def go(page, project_id=None):
    st.session_state["pending_page"] = page
    if project_id is not None:
        st.session_state["pending_project"] = project_id
    st.rerun()


def heading(title, subtitle):
    st.caption("EDGEGEN WORKSPACE")
    st.title(title)
    st.caption(subtitle)


def table(records):
    if records:
        st.dataframe(pd.json_normalize(records), use_container_width=True, hide_index=True)
    else:
        st.info("No records yet.")


def export_buttons(row, formats):
    cols = st.columns(len(formats))
    for col, fmt in zip(cols, formats):
        with col:
            data = client().export(row["id"], fmt)
            st.download_button(f"Download {fmt.upper()}", data,
                               file_name=f"edgegen-{row['id']}.{fmt}",
                               mime={"json": "application/json", "csv": "text/csv", "pdf": "application/pdf"}[fmt],
                               key=f"download-{row['id']}-{fmt}")


def pretty(value):
    return json.dumps(value, indent=2, ensure_ascii=False)


def select_artifact(items, kind, label):
    choices = [a for a in items if a["kind"] == kind]
    if not choices:
        return None
    index = st.selectbox(label, range(len(choices)),
                         format_func=lambda i: f"#{choices[i]['id']} · {choices[i]['created'][:19]}")
    return choices[index]
