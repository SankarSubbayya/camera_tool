from __future__ import annotations

from pathlib import Path


def main():
    # Launch the Streamlit app programmatically
    from streamlit.web import bootstrap

    app_path = Path(__file__).with_name("streamlit_app.py")
    bootstrap.run(str(app_path), "", [])


if __name__ == "__main__":
    main()




