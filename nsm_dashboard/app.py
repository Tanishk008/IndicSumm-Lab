"""IndicSumm Lab: run with python run.py, or streamlit run app.py."""
import streamlit as st
from components import STYLE, html, footer
from data_loader import SourceError, load_research, source_fingerprint
from views import overview, explorer, analytics_view, finetuning, methodology

st.set_page_config(page_title="IndicSumm Lab · Multilingual NLP Research", page_icon="▤", layout="wide", initial_sidebar_state="expanded")
html(STYLE)
PAGES = {"Research Overview": overview.render, "Summary Explorer": explorer.render,
         "Research Analytics": analytics_view.render, "mT5 Fine-Tuning Lab": finetuning.render,
         "Methodology & Evidence": methodology.render}
with st.sidebar:
    html('<div class="brand"><div class="brand-mark">IS</div><div><div class="brand-name">IndicSumm Lab</div><div class="brand-sub">MULTILINGUAL NLP RESEARCH</div></div></div>')
    st.divider()
    page = st.radio("Research workspace", list(PAGES), key="navigation", label_visibility="collapsed")
    st.divider()
    html(
        '<div class="eyebrow" style="margin-bottom:8px;">Research collection</div>'
        '<div class="sidebar-meta-card">'
        '<div class="sidebar-meta-tag">Paper experiment</div>'
        '<div class="sidebar-meta-title">Gemma 3 &amp; Qwen3</div>'
        '<div class="sidebar-meta-sub">400 articles · Hindi &amp; Bengali</div>'
        '</div>'
        '<div class="sidebar-meta-card">'
        '<div class="sidebar-meta-tag">Training experiment</div>'
        '<div class="sidebar-meta-title">mT5-small</div>'
        '<div class="sidebar-meta-sub">600 held-out test articles</div>'
        '</div>'
    )
    st.caption("KIET · Ghaziabad · Saved artifacts only")
try:
    data = load_research(fingerprint=source_fingerprint())
except (SourceError, OSError) as exc:
    st.error(f"Research data could not be loaded. {exc}")
    st.info("Keep the original results folder beside nsm_dashboard, or set INDICSUMM_RESEARCH_ROOT to the research repository. The dashboard will not substitute sample data or regenerate results.")
    st.stop()
for warning in data.warnings:
    st.warning(warning)
PAGES[page](data)
footer()
