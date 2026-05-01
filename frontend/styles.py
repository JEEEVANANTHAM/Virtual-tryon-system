import streamlit as st
from frontend.config import VERDICT_COLORS, VERDICT_ICONS

def apply_global_styles():
    st.markdown("""<style>
        html, body, [class*='css'] {
            font-family: 'Segoe UI', Arial, sans-serif;
        }
        #MainMenu { visibility: hidden; }
        footer    { visibility: hidden; }
        header    { visibility: hidden; }

        /* Permanent Sidebar Fix */
        [data-testid="collapsedControl"] {
            display: none !important;
        }
        section[data-testid="stSidebar"] {
            min-width: 300px !important;
            max-width: 320px !important;
        }

        .result-image-box {
            border: 2px solid #e0e8f0;
            border-radius: 12px;
            padding: 12px;
            background: #f8fafc;
            text-align: center;
        }
        .verdict-suitable {
            background: linear-gradient(135deg, #e6f7ec, #c8ecd4);
            border-left: 5px solid #12753A;
            border-radius: 8px; padding: 16px; margin: 8px 0;
        }
        .verdict-acceptable {
            background: linear-gradient(135deg, #fff4e0, #ffe4b0);
            border-left: 5px solid #B86000;
            border-radius: 8px; padding: 16px; margin: 8px 0;
        }
        .verdict-avoid {
            background: linear-gradient(135deg, #fce8e4, #f5c8c0);
            border-left: 5px solid #C23208;
            border-radius: 8px; padding: 16px; margin: 8px 0;
        }
        .feature-tag {
            display: inline-block;
            background: #e8f0fe; color: #1a56db;
            border-radius: 20px; padding: 4px 12px;
            font-size: 0.85em; font-weight: 600; margin: 3px;
        }
        .score-bar-container {
            background: #e5e7eb; border-radius: 8px;
            height: 12px; width: 100%; margin: 6px 0;
        }
        .score-bar-fill {
            height: 12px; border-radius: 8px;
        }
    </style>""", unsafe_allow_html=True)

def verdict_card_html(verdict: str, score: float, short_text: str) -> str:
    css_class = {
        'SUITABLE': 'verdict-suitable',
        'ACCEPTABLE': 'verdict-acceptable',
        'AVOID': 'verdict-avoid'
    }.get(verdict, 'verdict-acceptable')
    
    icon = VERDICT_ICONS.get(verdict, '❓')
    color = VERDICT_COLORS.get(verdict, '#718096')
    
    html = f"""
    <div class="{css_class}">
        <div style="font-size: 1.4em; font-weight: 700; display: flex; align-items: center; gap: 10px;">
            <span>{icon}</span>
            <span>{verdict} — {score:.0f}%</span>
        </div>
        <div class="score-bar-container">
            <div class="score-bar-fill" style="width: {score}%; background-color: {color};"></div>
        </div>
        <div style="font-style: italic; color: #4a5568; margin-top: 10px;">
            "{short_text}"
        </div>
    </div>
    """
    return html

def feature_tags_html(features: dict) -> str:
    tags = []
    # Simplified icons
    icons = {'color_dominance': '🎨', 'contrast_level': '◑', 'texture_density': '🧵', 'silhouette_perception': '👤'}
    
    for f_key, f_val in features.items():
        if f_key in icons:
            tags.append(f'<span class="feature-tag">{icons[f_key]} {f_val}</span>')
    
    return f'<div>{" ".join(tags)}</div>'
