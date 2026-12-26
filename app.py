"""Launch the Python-only EdgeGen interface with python app.py."""
import sys


def launch():
    from streamlit.web import cli
    sys.argv = ["streamlit", "run", __file__, "--server.address=127.0.0.1",
                "--server.port=8501", "--browser.gatherUsageStats=false",
                "--theme.base=dark", "--theme.primaryColor=#8285ff",
                "--theme.backgroundColor=#0c101b", "--theme.secondaryBackgroundColor=#151d2d"]
    raise SystemExit(cli.main())


if __name__ == "__main__":
    from streamlit.runtime.scriptrunner import get_script_run_ctx
    if get_script_run_ctx(suppress_warning=True) is None:
        launch()
    else:
        from ui.workspace import render
        render()
