import streamlit as st
import sys
from pathlib import Path
# Fix paths for local package imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from PIL import Image
import io
from frontend.config import ALLOWED_TYPES, MAX_FILE_SIZE_MB, OCCASIONS, VALID_OCCASIONS
from frontend.api_client import APIClient, get_api_client
from frontend.styles import apply_global_styles

def validate_upload(uploaded_file):
    if uploaded_file is None:
        return (False, 'No file uploaded')
    ext = uploaded_file.name.split('.')[-1].lower()
    if ext not in ALLOWED_TYPES:
        return (False, f"File type {ext} not allowed. Please use {', '.join(ALLOWED_TYPES)}")
    size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        return (False, f"File too large ({size_mb:.1f}MB). Max is {MAX_FILE_SIZE_MB}MB.")
    return (True, '')

def render_upload_page(client: APIClient, api_ok: bool):
    st.title('📤 Upload Images')
    
    if not api_ok:
        st.error('❌ API is currently offline. Please run "python run_api.py" to enable try-ons.')
        st.stop()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader('👤 Person Photo')
        st.caption('Full body, front-facing, plain background')
        person_file = st.file_uploader('Choose person photo', type=ALLOWED_TYPES, key='person_uploader')
        if person_file:
            valid, err = validate_upload(person_file)
            if valid:
                person_file.seek(0)
                st.session_state.person_bytes = person_file.read()
                st.session_state.person_name = person_file.name
                img = Image.open(io.BytesIO(st.session_state.person_bytes))
                st.image(img, caption='Person Preview', use_container_width=True)
                st.success(f'✅ {person_file.name} loaded')
            else:
                st.error(f'❌ {err}')
                st.session_state.person_bytes = None

    with col2:
        st.subheader('👗 Cloth Image')
        st.caption('Flat lay garment on plain background')
        
        # --- NEW: BROWSE DATASET FEATURE ---
        import os
        dataset_path = os.path.join('data', 'cloth')
        if os.path.exists(dataset_path):
            with st.expander("🖼️ Choose from Dataset Wardrobe"):
                cloth_files = [f for f in os.listdir(dataset_path) if f.lower().endswith(tuple(ALLOWED_TYPES))]
                if cloth_files:
                    selected_sample = st.selectbox('Select a cloth from collection', ['-- Choose --'] + cloth_files, key='dataset_selector')
                    if selected_sample != '-- Choose --':
                        sample_path = os.path.join(dataset_path, selected_sample)
                        with open(sample_path, 'rb') as f:
                            st.session_state.cloth_bytes = f.read()
                            st.session_state.cloth_name = selected_sample
                        st.info(f"✨ Picked {selected_sample} from wardrobe")
                else:
                    st.warning("No sample cloths found in data/cloth")

        st.markdown('<div style="text-align: center; margin: 10px 0; color: #94a3b8;">— or upload your own —</div>', unsafe_allow_html=True)
        
        cloth_file = st.file_uploader('Choose cloth image', type=ALLOWED_TYPES, key='cloth_uploader')
        if cloth_file:
            valid, err = validate_upload(cloth_file)
            if valid:
                cloth_file.seek(0)
                st.session_state.cloth_bytes = cloth_file.read()
                st.session_state.cloth_name = cloth_file.name
                st.success(f'✅ {cloth_file.name} loaded')
            else:
                st.error(f'❌ {err}')
                st.session_state.cloth_bytes = None

        # PREVIEW BOX
        if st.session_state.get('cloth_bytes'):
            img = Image.open(io.BytesIO(st.session_state.cloth_bytes))
            st.image(img, caption=f"Selected: {st.session_state.get('cloth_name')}", use_container_width=True)

    st.divider()

    st.subheader('🎯 Choose Occasion')
    st.session_state.occasion = st.selectbox(
        'Select target occasion for suitability analysis',
        options=VALID_OCCASIONS,
        format_func=lambda k: OCCASIONS[k],
        index=VALID_OCCASIONS.index(st.session_state.get('occasion', 'casual'))
    )

    both_uploaded = (st.session_state.get('person_bytes') is not None and 
                     st.session_state.get('cloth_bytes') is not None)

    if not both_uploaded:
        st.info('⬆️ Upload both images above to enable the Try-On engine.')

    if st.button('🚀 Start Virtual Try-On', disabled=not both_uploaded, type='primary', use_container_width=True):
        _run_tryon_logic(client)

def _run_tryon_logic(client: APIClient):
    with st.spinner('Preparing submission...'):
        res = client.submit_tryon(
            st.session_state.person_bytes, st.session_state.person_name,
            st.session_state.cloth_bytes, st.session_state.cloth_name,
            st.session_state.occasion
        )

    if not res['success']:
        st.error(f"❌ Submission Failed: {res['error']}")
        return

    job_id = res['data']['job_id']
    st.session_state.job_id = job_id
    st.info(f"📋 Job created successfully: {job_id[:16]}...")

    st.subheader('⏳ AI Engine Processing...')
    pb = st.progress(0)
    st_text = st.empty()

    final = client.poll_until_complete(job_id, pb, st_text)

    if final['success']:
        st.session_state.job_result = final['data']
        # Update history
        suit = final['data'].get('result', {}).get('suitability', {})
        st.session_state.history = st.session_state.get('history', [])
        st.session_state.history.append({
            'job_id': job_id,
            'occasion': st.session_state.occasion,
            'verdict': suit.get('verdict', 'N/A'),
            'score': suit.get('occasion_score', 0)
        })
        st.success('✅ Try-On Complete! Redirecting to results...')
        st.session_state.current_page = 'Results'
        st.rerun()
    else:
        st.error(f"❌ Processing Failed: {final['error']}")

# STANDALONE EXECUTION TRIGGER
if __name__ == "__main__":
    from frontend.config import APP_TITLE, APP_ICON
    st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout='wide', initial_sidebar_state='expanded')
    from frontend.navigation import render_sidebar
    apply_global_styles()
    render_sidebar()
    c = get_api_client()
    render_upload_page(c, c.is_api_available())
