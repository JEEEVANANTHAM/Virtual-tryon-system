import streamlit as st
from frontend.config import APP_TITLE, APP_ICON, APP_SUBTITLE
from frontend.api_client import get_api_client
from frontend.header import render_top_header

def render_sidebar():
    # 1. RENDER PREMIUM TOP HEADER FIRST
    render_top_header()
    
    # 2. RENDER THE REST OF THE APP
    client = get_api_client()
    api_ok = client.is_api_available()
    
    with st.sidebar:
        st.title(f"{APP_ICON} {APP_TITLE}")
        st.caption(APP_SUBTITLE)
        
        if api_ok:
            st.success('✅ API Connected')
        else:
            st.error('❌ API Offline — run run_api.py')
        
        st.divider()
        
        nav_items = {
            'Upload': '📤 Upload Images',
            'Results': '🖼️ Try-On Result',
            'Analysis': '📊 Suitability',
            'Batch': '👗 Compare Outfits',
            'History': '📋 History'
        }
        
        for key, label in nav_items.items():
            is_current = st.session_state.get('current_page') == key
            btn_type = 'primary' if is_current else 'secondary'
            
            if st.button(label, key=f"side_nav_{key}", use_container_width=True, type=btn_type):
                st.session_state.current_page = key
                # Unified pathing relative to the app root (frontend/)
                if key == 'Upload': st.switch_page("pages/upload.py")
                elif key == 'Results': st.switch_page("pages/results.py")
                elif key == 'Analysis': st.switch_page("pages/analysis.py")
                elif key == 'Batch': st.switch_page("pages/batch.py")
                elif key == 'History': st.switch_page("pages/history.py")

    return client, api_ok
