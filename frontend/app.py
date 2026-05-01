import streamlit as st
from frontend.config import APP_TITLE, APP_ICON, APP_SUBTITLE
from frontend.styles import apply_global_styles
from frontend.navigation import render_sidebar

# 1. PAGE CONFIG (First call)
st.set_page_config(
    page_title=f"{APP_TITLE} | Dashboard",
    page_icon=APP_ICON,
    layout='wide',
    initial_sidebar_state='collapsed'
)

# 2. APPLY GLOBAL STYLES
apply_global_styles()

# 3. INITIALISE SESSION STATE (Master defaults)
DEFAULTS = {
    'person_bytes': None,
    'person_name': None,
    'cloth_bytes': None,
    'cloth_name': None,
    'occasion': 'casual',
    'job_id': None,
    'job_result': None,
    'analysis_results': {},
    'history': [],
    'current_page': 'Upload',
    'batch_results': None
}

for key, default in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = default

# 4. RENDER SIDEBAR AND GET CLIENT/STATUS
client, api_ok = render_sidebar()

# 5. PAGE ROUTING (Default entry)
# If the user is on app.py, we just show Upload by default
from frontend.pages.upload import render_upload_page
render_upload_page(client, api_ok)
