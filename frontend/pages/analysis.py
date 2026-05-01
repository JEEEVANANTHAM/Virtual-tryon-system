import streamlit as st
import plotly.graph_objects as go
from frontend.styles import apply_global_styles, verdict_card_html, feature_tags_html
from frontend.config import OCCASIONS
from frontend.api_client import get_api_client
from frontend.navigation import render_sidebar

def make_radar_chart(scores: dict) -> go.Figure:
    occasions = [OCCASIONS[k].replace('😊 ','').replace('💼 ','').replace('🤝 ','').replace('🎉 ','').replace('🌿 ','') for k in scores.keys()]
    values = list(scores.values())
    occasions_closed = occasions + [occasions[0]]
    values_closed = values + [values[0]]
    
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values_closed, theta=occasions_closed, fill='toself',
        name='Score', line=dict(color='#1266AE', width=2),
        fillcolor='rgba(18, 102, 174, 0.2)'
    ))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])), height=450, showlegend=False)
    return fig

def render_analysis_page(client):
    if st.session_state.get('job_result') is None:
        st.title('📊 Suitability Analysis')
        st.info('Please run a try-on session first to view technical analysis.')
        return

    job = st.session_state.job_result
    result = job.get('result', {})
    suit = result.get('suitability', {})
    
    st.title('📊 Technical Suitability Analytics')
    
    verdict = suit.get('verdict', 'N/A')
    score = suit.get('occasion_score', 0)
    explanation = suit.get('explanation', {})
    st.markdown(verdict_card_html(verdict, score, explanation.get('short', '')), unsafe_allow_html=True)

    features = suit.get('features', {})
    if features:
        st.subheader('🔬 Computer Vision Breakdown')
        st.markdown(feature_tags_html(features), unsafe_allow_html=True)

    st.divider()

    st.subheader('🎯 Cross-Occasion Comparison')
    if not st.session_state.get('analysis_results'):
        img_url = result.get('output_image_url', '')
        img_bytes = client.fetch_image(img_url) if img_url else None
        
        if img_bytes:
            with st.status('⏳ Executing multi-occasion analysis...', expanded=True) as status:
                results_map = {}
                for i, occ in enumerate(OCCASIONS.keys()):
                    r = client.analyze_image(img_bytes, 'result.jpg', occ)
                    if r['success']: results_map[occ] = r['data']
                st.session_state.analysis_results = results_map
                status.update(label="✅ Analysis Complete!", state="complete", expanded=False)

    if st.session_state.get('analysis_results'):
        scores = {occ: data.get('occasion_score', 0) for occ, data in st.session_state.analysis_results.items()}
        st.plotly_chart(make_radar_chart(scores), use_container_width=True)

# STANDALONE TRIGGER
if __name__ == "__main__":
    from frontend.config import APP_TITLE, APP_ICON
    st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout='wide', initial_sidebar_state='expanded')
    from frontend.navigation import render_sidebar
    apply_global_styles()
    render_sidebar()
    c = get_api_client()
    render_analysis_page(c)
