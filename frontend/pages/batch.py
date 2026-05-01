import streamlit as st
import os
from pathlib import Path
from frontend.config import OCCASIONS, VALID_OCCASIONS
from frontend.api_client import get_api_client
from frontend.styles import apply_global_styles, verdict_card_html
from frontend.navigation import render_sidebar

def render_batch_page(client, api_ok):
    st.title('👗 Compare Multiple Outfits')
    
    if not api_ok:
        st.error('❌ API is offline.')
        return
        
    data_path = Path('data')
    person_dir = data_path / 'person'
    cloth_dir = data_path / 'cloth'
    
    person_files = [f.name for f in person_dir.glob('*.j*')] if person_dir.exists() else []
    cloth_files = [f.name for f in cloth_dir.glob('*.j*')] if cloth_dir.exists() else []
    
    if not person_files or not cloth_files:
        st.info("No saved images found in the data/ directory. Upload images first!")
        return

    st.subheader('Batch Configuration')
    col1, col2 = st.columns(2)
    
    with col1:
        sel_person = st.selectbox('👤 Choose Person Photo', options=person_files)
    with col2:
        occ = st.selectbox('🎯 Choose Occasion', options=VALID_OCCASIONS, format_func=lambda k: OCCASIONS[k])
        
    sel_cloths = st.multiselect('👗 Select Garments (Max 6)', options=cloth_files, max_selections=6)
    
    if st.button('🚀 Process Batch', disabled=len(sel_cloths) < 2, type='primary', use_container_width=True):
        res = client.submit_batch(sel_person, sel_cloths, occ)
        if res['success']:
            job_id = res['data']['job_id']
            pb = st.progress(0)
            status = st.empty()
            final = client.poll_until_complete(job_id, pb, status)
            if final['success']:
                st.session_state.batch_results = final['data'].get('result', {}).get('batch_results', [])
                st.success('✅ Batch Complete!')
                st.rerun()

    if st.session_state.get('batch_results'):
        st.divider()
        st.header('📊 Comparison Grid')
        cols = st.columns(3)
        for i, item in enumerate(st.session_state.batch_results):
            with cols[i % 3]:
                url = item.get('output_image_url', '')
                bytes_img = client.fetch_image(url) if url else None
                if bytes_img:
                    st.image(bytes_img, use_container_width=True)
                    suit = item.get('suitability', {})
                    if suit:
                        st.markdown(verdict_card_html(suit['verdict'], suit['occasion_score'], suit['explanation'].get('short','')), unsafe_allow_html=True)

# STANDALONE TRIGGER
if __name__ == "__main__":
    from frontend.config import APP_TITLE, APP_ICON
    st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout='wide', initial_sidebar_state='expanded')
    from frontend.navigation import render_sidebar
    apply_global_styles()
    render_sidebar()
    c, api_ok = get_api_client(), True # Mock for standalone
    render_batch_page(c, api_ok)
