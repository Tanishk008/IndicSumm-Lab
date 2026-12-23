"""Small, shared visual primitives. HTML is used for styling, never app logic."""
from html import escape
import streamlit as st

COLORS = {"Gemma 3": "#3B6FD4", "Qwen3": "#E07A38", "Human reference": "#94A3B8",
          "Tie": "#CBD5E1", "Pretrained baseline": "#94A3B8",
          "Original fine-tuned (A)": "#3B6FD4", "Config B (recovered)": "#2A8C6E"}
AUTHORS = "Suryank Batham · Tanishk Gupta · Sneha Yadav · Uday Singh Kushwaha · Deepinder Kaur · Anish Thakur"
INSTITUTION = "Krishna Institute of Engineering & Technology (KIET), Ghaziabad, Delhi-NCR"

STYLE = """
<style>
:root { color-scheme: light; }
.stApp, .stMarkdown, .stTextInput, .stTextArea, .stSelectbox, .stButton, .stDownloadButton, .stDataFrame,
.hero, .kpi, .finding, .summary-card, .source-article, .article-title, .note, .workflow, .footer, .brand {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans Devanagari', 'Noto Sans Bengali', 'Kohinoor Devanagari', 'Kohinoor Bangla', sans-serif;
}
.stApp { background: #F6F8FC; color: #182334; }
.block-container { max-width: 1420px; padding-top: 4.5rem !important; padding-bottom: 2.5rem; }
h1,h2,h3 { color: #183B64; letter-spacing: -.025em; }
h1 { font-size: 2.35rem !important; } h2 { font-size: 1.45rem !important; } h3 { font-size: 1.08rem !important; }
[data-testid="stSidebar"] { background: #FFFFFF; border-right: 1px solid #E2E8F0; }
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { padding-top: 1.1rem; padding-bottom: 1.2rem; }
[data-testid="stSidebar"] hr { margin: 0.75rem 0; border-color: #E8EDF5; }
[data-testid="stSidebar"] .stRadio > div { gap: 4px; }
[data-testid="stSidebar"] .stRadio label {
    padding: .5rem .75rem;
    border-radius: 9px;
    border-left: 3px solid transparent;
    transition: background 0.15s ease, border-color 0.15s ease;
    width: 100%;
    box-sizing: border-box;
}
[data-testid="stSidebar"] .stRadio label:hover { background: #F1F5F9; }
[data-testid="stSidebar"] .stRadio label:has(input:checked) {
    background: #EDF3FA;
    border-left: 3px solid #183B64;
}
[data-testid="stSidebar"] .stRadio label:has(input:checked) p {
    color: #183B64;
    font-weight: 700;
}
[data-testid="stSidebar"] .stRadio label p { font-size: .9rem; color: #475569; margin: 0; }
.sidebar-meta-card { background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 10px; padding: 10px 12px; margin-bottom: 8px; }
.sidebar-meta-tag { font-size: .64rem; font-weight: 700; letter-spacing: .09em; color: #64748B; text-transform: uppercase; margin-bottom: 2px; }
.sidebar-meta-title { font-size: .88rem; font-weight: 700; color: #183B64; line-height: 1.3; }
.sidebar-meta-sub { font-size: .74rem; color: #526783; margin-top: 2px; }
[data-testid="stHeader"] { background: rgba(246,248,252,.94); backdrop-filter: blur(6px); }
[data-testid="stVerticalBlockBorderWrapper"] > div { border-radius: 14px; background: #FFFFFF; }
div[data-testid="stExpander"] { background: #FFFFFF; border-radius: 12px; border: 1px solid #E2E8F0; margin-top: 4px; margin-bottom: 14px; }
div[data-testid="stDataFrame"] { border-radius: 10px; }
.eyebrow { font-size: .72rem; font-weight: 700; letter-spacing: .13em; color: #3B6FD4; text-transform: uppercase; margin-bottom: .55rem; }
.brand { display:flex; align-items:center; gap:11px; padding: 2px 0 6px; }
.brand-mark { display:grid; place-items:center; width:38px; height:38px; background:#183B64; color:white; border-radius:10px; font-weight:750; font-size:16px; flex-shrink:0; }
.brand-name { font-size:1.15rem; font-weight:750; color:#183B64; letter-spacing:-.03em; line-height:1.15; }
.brand-sub { font-size:.63rem; color:#64748B; margin-top:2px; letter-spacing:.06em; }
.hero { background:#FFFFFF; border:1px solid #DCE5F0; border-left:4px solid #183B64; border-radius:16px; padding:26px 30px; margin-bottom:22px; display:flex; justify-content:space-between; align-items:center; gap:24px; box-shadow: 0 2px 6px rgba(24,59,100,0.04); }
.hero h1 { margin:0 0 6px; font-size:2.35rem !important; line-height:1.15; }
.hero h2 { margin:0 0 10px; font-size:1.12rem !important; font-weight:500; color:#3B5575; letter-spacing:0; }
.hero p { margin:0; color:#526783; max-width:740px; font-size:.94rem; line-height:1.62; }
.script-panel { min-width:152px; display:flex; flex-direction:column; justify-content:center; align-items:center; border-left:1px solid #E2E8F0; color:#183B64; padding-left:26px; font-size:1.65rem; line-height:1.85; text-align:center; flex-shrink:0; }
.script-panel small { font-size:.6rem; letter-spacing:.12em; color:#64748B; font-family: sans-serif; margin-top:4px; }
.kpi-grid { display:grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap:14px; margin-bottom:22px; }
.kpi { background:#FFFFFF; border:1px solid #E2E8F0; border-top:3px solid var(--kpi-accent, #183B64); border-radius:13px; padding:16px 18px; display:flex; flex-direction:column; justify-content:space-between; box-shadow: 0 1px 3px rgba(24,59,100,0.03); }
.kpi .value { font-size:1.9rem; font-weight:750; color:#183B64; line-height:1.2; letter-spacing:-.03em; overflow-wrap:anywhere; }
.kpi .label { font-size:.85rem; font-weight:600; color:#334155; margin-top:6px; }
.kpi .detail { font-size:.73rem; color:#64748B; margin-top:4px; line-height:1.4; }
.finding-grid { display:grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap:14px; margin:12px 0 24px; }
.finding { padding:18px 20px; background:#FFFFFF; border:1px solid #E2E8F0; border-radius:13px; border-top:3px solid var(--accent, #3B6FD4); display:flex; flex-direction:column; box-shadow: 0 1px 3px rgba(24,59,100,0.03); }
.finding strong { display:block; font-size:.98rem; color:#183B64; margin-bottom:8px; line-height:1.35; }
.finding p { color:#526783; font-size:.85rem; line-height:1.58; margin:0; }
.workflow { display:flex; flex-wrap:wrap; align-items:stretch; gap:8px; margin:10px 0 18px; }
.workflow .step { flex:1; min-width:120px; background:#FFFFFF; border:1px solid #E2E8F0; border-radius:10px; padding:13px 12px; font-size:.78rem; font-weight:600; color:#183B64; }
.workflow .num { display:block; color:#3B6FD4; font-size:.64rem; letter-spacing:.12em; margin-bottom:6px; }
.summary-card { background:#FFFFFF; border:1px solid #DCE4F0; border-top:4px solid var(--model-color); border-radius:13px; padding:18px 20px; display:flex; flex-direction:column; box-shadow: 0 1px 3px rgba(24,59,100,0.04); }
.summary-card h3 { font-size:1rem !important; margin:0 0 6px; color:#183B64; }
.summary-card .meta { font-size:.73rem; color:#64748B; padding-bottom:10px; border-bottom:1px solid #EEF2F7; }
.summary-card .body { min-height:160px; overflow-wrap:anywhere; word-break:normal; white-space:pre-wrap; line-height:1.9; font-size:1.03rem; color:#1E293B; padding:14px 2px; flex:1; }
.summary-card .stats { border-top:1px solid #E8EDF5; margin-top:6px; padding-top:11px; font-size:.76rem; color:#475569; line-height:1.5; }
.source-article { background:#F8FAFC; border:1px solid #E2E8F0; border-radius:10px; padding:16px 18px; line-height:1.9; font-size:1rem; color:#1E293B; white-space:pre-wrap; overflow-wrap:anywhere; word-break:normal; }
.article-title { font-size:1.5rem; font-weight:650; line-height:1.65; color:#183B64; margin-top:10px; overflow-wrap:anywhere; }
.filter-pill { display:inline-block; background:#EDF3FA; color:#183B64; border:1px solid #D5E2F2; border-radius:999px; padding:4px 12px; font-size:.76rem; font-weight:600; margin-bottom:8px; }
.token-row { display:flex; flex-wrap:wrap; gap:6px; margin:8px 0 12px; }
.token-chip { background:#EDF3FA; border:1px solid #D5E2F2; color:#183B64; border-radius:7px; padding:4px 9px; font-size:.9rem; line-height:1.55; }
.note { background:#EDF3FA; border-left:3px solid #3B6FD4; padding:13px 18px; border-radius:0 10px 10px 0; color:#2C4766; font-size:.85rem; line-height:1.6; margin:10px 0; }
.footer { border-top:1px solid #DFE6F0; margin-top:36px; padding-top:16px; color:#64748B; font-size:.74rem; line-height:1.8; }
.stButton button { border-radius:9px; font-weight:600; }
@media (max-width: 960px) { .finding-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 800px) { .block-container { padding: 4rem 1rem 1.5rem !important; } .hero { padding:20px; flex-direction:column; align-items:flex-start; } .script-panel { display:none; } .hero h1 { font-size:1.95rem !important; } .finding-grid { grid-template-columns: 1fr; } }
</style>
"""


def html(value):
    st.markdown(value, unsafe_allow_html=True)


def heading(title, subtitle, experiment="Paper experiment · 400 matched articles"):
    html(f'<div class="eyebrow">{escape(experiment)}</div>')
    st.title(title)
    st.markdown(subtitle)


def kpis(items):
    accents = ["#183B64", "#3B6FD4", "#2A8C6E", "#E07A38"]
    cards = "".join(
        f'<div class="kpi" style="--kpi-accent:{accents[i % len(accents)]}"><div class="value">{escape(str(value))}</div>'
        f'<div class="label">{escape(label)}</div>'
        f'<div class="detail">{escape(detail)}</div></div>'
        for i, (value, label, detail) in enumerate(items)
    )
    html(f'<div class="kpi-grid">{cards}</div>')


def note(text):
    html(f'<div class="note">{escape(text)}</div>')


def workflow(steps):
    html('<div class="workflow">' + ''.join(f'<div class="step"><span class="num">{i:02d} →</span>{escape(step)}</div>' for i, step in enumerate(steps, 1)) + '</div>')


def chart(fig, key, height=340, legend_top=True):
    has_facets = bool(getattr(fig.layout, "annotations", None))
    legend_y = 1.09 if has_facets else 1.02
    top_margin = (68 if has_facets else 54) if legend_top else 36
    legend = (dict(title="", orientation="h", y=legend_y, yanchor="bottom", x=0, xanchor="left")
              if legend_top else dict(title="", orientation="h", y=-0.22, yanchor="top", x=0, xanchor="left"))
    fig.update_layout(
        height=height,
        margin=dict(l=16, r=20, t=top_margin, b=28 if legend_top else 56),
        font=dict(family="Inter, Arial, Noto Sans Devanagari, Noto Sans Bengali, sans-serif", color="#475569", size=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        legend=legend,
        hoverlabel=dict(bgcolor="white", font_size=12),
        bargap=0.28,
    )
    fig.update_xaxes(showgrid=False, zeroline=False, automargin=True)
    fig.update_yaxes(gridcolor="#EDF1F7", zeroline=False, automargin=True)
    st.plotly_chart(fig, width="stretch", theme=None, key=key, config={"displaylogo": False, "displayModeBar": False})


def navigate(page):
    st.session_state.navigation = page


def summary_card(title, text, words, color, label, stats=""):
    html(f'<div class="summary-card" style="--model-color:{color}"><h3>{escape(title)}</h3><div class="meta">{escape(label)} · {int(words)} words</div><div class="body">{escape(str(text))}</div><div class="stats">{escape(stats)}</div></div>')


def footer():
    html(f'<div class="footer"><strong>IndicSumm Lab</strong> · Multilingual NLP Research & Evaluation Platform<br>{escape(INSTITUTION)} · Hindi & Bengali news summarization research</div>')
