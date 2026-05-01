import streamlit as st
from frontend.styles import apply_global_styles, verdict_card_html
from frontend.api_client import get_api_client
from frontend.navigation import render_sidebar

def render_history_page(client):
    st.title('📋 Your Fashion Journey')
    st.caption('Archive of all your virtual try-on sessions and suitability analyses.')
    
    # 1. Fetch History
    res = client.get_history(limit=50)
    if not res['success']:
        st.error(f"Failed to load history: {res.get('error')}")
        return

    sessions = res['data'].get('sessions', [])
    
    if not sessions:
        st.info("No try-on history found yet. Head over to the **Upload** page to start your style journey!")
        if st.button('Go to Upload ➜', use_container_width=True):
            st.session_state.current_page = 'Upload'
            st.switch_page("pages/upload.py")
        return

    # 2. Render Gallery Grid
    st.subheader(f'Captured Moments ({len(sessions)})')
    
    for session in sessions:
        with st.container(border=True):
            col1, col2, col3, col4 = st.columns([2, 2, 3, 3])
            
            with col1:
                st.caption(f"👤 {session.get('person_filename', 'Person')}")
                st.image(session['person_img'], use_container_width=True)
            
            with col2:
                st.caption(f"👕 {session.get('cloth_filename', 'Garment')}")
                st.image(session['cloth_img'], use_container_width=True)
                
            with col3:
                st.caption("✨ Result")
                st.image(session['result_img'], use_container_width=True)
                
            with col4:
                # Metadata & Fit Score
                suit = session.get('suitability', {})
                verdict = suit.get('verdict', 'N/A')
                score = session.get('fit_score', 0)
                occ = session.get('occasion', 'casual').capitalize()
                date = session.get('date', 'Unknown')
                time = session.get('time', 'Unknown')
                
                st.markdown(f"### Fit Score: `{score:.1f}%`")
                st.markdown(f"**📅 Date:** {date} | **⏰ Time:** {time}")
                st.markdown(f"**🎭 Occasion:** {occ}")
                st.markdown(f"**📢 Verdict:** {verdict}")
                
                st.divider()
                if st.button(f"View Feedback #{session['job_id'][:4]}", key=f"view_{session['job_id']}", use_container_width=True):
                    st.session_state.job_result = {"result": {"output_image_url": session['result_img'], "suitability": suit}}
                    st.session_state.current_page = 'Results'
                    st.switch_page("pages/results.py")

# STANDALONE TRIGGER
if __name__ == "__main__":
    from frontend.config import APP_TITLE, APP_ICON
    st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout='wide', initial_sidebar_state='expanded')
    apply_global_styles()
    render_sidebar()
    c = get_api_client()
    render_history_page(c)
