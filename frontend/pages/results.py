import streamlit as st
from frontend.styles import apply_global_styles, verdict_card_html, feature_tags_html
from frontend.config import OCCASIONS
from frontend.api_client import get_api_client
from frontend.navigation import render_sidebar

def render_results_page(client):
    if st.session_state.get('job_result') is None:
        st.title('🖼️ Try-On Result')
        st.info('No recent try-on result found. Start a new session on the Upload page!')
        if st.button('Go to Upload ➜', use_container_width=True):
            st.session_state.current_page = 'Upload'
            st.switch_page("pages/upload.py")
        return

    job = st.session_state.job_result
    result = job.get('result', {})
    
    st.title('🖼️ Your Virtual Try-On')
    
    # Comparison Layout
    st.subheader('Before and After')
    col1, col2, col3 = st.columns([5, 1, 5])
    
    with col1:
        st.caption('Original Photo')
        if st.session_state.get('person_bytes'):
            st.image(st.session_state.person_bytes, use_container_width=True)
            
    with col2:
        st.markdown("<h1 style='text-align: center; color: #1266AE; margin-top: 100px;'>➜</h1>", unsafe_allow_html=True)
        
    with col3:
        st.caption('Virtual Try-On Output')
        img_url = result.get('output_image_url', '')
        img_bytes = client.fetch_image(img_url) if img_url else None
        
        if img_bytes:
            st.image(img_bytes, use_container_width=True)
            st.download_button(
                label="⬇️ Download Result Image",
                data=img_bytes,
                file_name=f"tryon_{st.session_state.get('job_id','0')[:8]}.jpg",
                mime="image/jpeg",
                use_container_width=True
            )
        else:
            st.error("Failed to load result image.")

    st.divider()

    # Suitability Summary
    suit = result.get('suitability', {})
    if suit:
        st.subheader('📊 Suitability Analysis')
        verdict = suit.get('verdict', 'N/A')
        score = suit.get('occasion_score', 0)
        explanation = suit.get('explanation', {})
        features = suit.get('features', {})
        
        m1, m2, m3 = st.columns(3)
        m1.metric('Verdict', verdict)
        m2.metric('Score', f"{score:.0f} / 100")
        m3.metric('Occasion', OCCASIONS.get(st.session_state.get('occasion','casual'), 'casual'))
        
        st.markdown(verdict_card_html(verdict, score, explanation.get('short', '')), unsafe_allow_html=True)
        
        if features:
            st.markdown(feature_tags_html(features), unsafe_allow_html=True)
            
        if st.button('🔬 View Full Technical Breakdown', type='primary', use_container_width=True):
            st.session_state.current_page = 'Analysis'
            st.switch_page("pages/analysis.py")

# STANDALONE TRIGGER
if __name__ == "__main__":
    from frontend.config import APP_TITLE, APP_ICON
    st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout='wide', initial_sidebar_state='expanded')
    from frontend.navigation import render_sidebar
    apply_global_styles()
    render_sidebar()
    c = get_api_client()
    render_results_page(c)
