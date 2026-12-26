from streamlit.testing.v1 import AppTest
from pathlib import Path
import time


def test_python_interface():
    app = AppTest.from_file(Path(__file__).resolve().parents[1] / "app.py", default_timeout=30).run()
    assert not app.exception
    app.sidebar.radio[0].set_value("Projects").run()
    assert not app.exception
    app.text_input[0].set_value("Python UI test")
    app.button[0].click().run()
    assert not app.exception
    assert app.sidebar.radio[0].value == "API Workspace"
    app.sidebar.radio[0].set_value("Data Studio").run()
    assert not app.exception
    app.button[0].click().run()
    assert not app.exception
    assert any("Dataset preview" in s.value for s in app.subheader)
    app.sidebar.radio[0].set_value("Edge Lab").run()
    app.button[0].click().run()
    assert not app.exception
    app.sidebar.radio[0].set_value("Execution Center").run()
    assert not app.exception
    app.multiselect[0].set_value(["DUP-0001"])
    next(b for b in app.button if b.label == "Run selected cases").click().run()
    time.sleep(1)
    app.run()
    assert not app.exception
    for page in ["Coverage Analysis", "AI Insights", "Reports", "Overview"]:
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception, page
