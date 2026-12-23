from html import escape
import streamlit as st
import plotly.express as px
from analytics import metric_summary, length_ratios
from components import AUTHORS, INSTITUTION, COLORS, html, kpis, chart, workflow, navigate
from data_loader import METRICS


def render(data):
    df = data.articles
    html('<div class="eyebrow">Indic NLP research · Study overview</div>')
    html('<div class="hero"><div><h1>IndicSumm Lab</h1><h2>Multilingual News Summarization & Model Evaluation</h2><p>How well do small open-weight models summarize Hindi and Bengali news? Explore real summaries, compare evaluation signals, and trace each finding to the research evidence.</p></div><div class="script-panel">हिन्दी<br>বাংলা<small>TWO LANGUAGES. ONE STUDY.</small></div></div>')
    kpis([(df.language.nunique(), "Languages", "Hindi and Bengali"), (len(df), "Research articles", "200 per language · XL-Sum"),
          (int(df[["gemma_summary", "qwen_summary"]].notna().sum().sum()), "Generated summaries", "Saved experimental outputs"), (256, "Output token limit", "Shared generation budget")])
    with st.expander("Research team & institution"):
        st.write(AUTHORS)
        st.write(INSTITUTION + ", Uttar Pradesh, India")
        st.caption("Paper contact: Deepinder Kaur · deepinder.kaur@kiet.edu. The paper does not explicitly designate a mentor.")
    with st.container(border=True):
        left, right = st.columns([3, 1.2])
        with left:
            st.subheader("Model performance")
            st.caption("Mean reference similarity · 200 matched articles per language")
        metric = right.selectbox("Evaluation metric", list(METRICS), format_func=METRICS.get, key="overview_metric")
        summary = metric_summary(df)
        summary = summary[summary.Metric == METRICS[metric]]
        fig = px.bar(summary, x="Language", y="Mean", color="Model", barmode="group", color_discrete_map=COLORS,
                     text_auto=".4f", hover_data={"Mean": ":.6f", "SD": ":.6f", "Articles": True},
                     category_orders={"Language": ["Hindi", "Bengali"]})
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_yaxes(title=METRICS[metric], range=[0, float(summary["Mean"].max()) * 1.18])
        chart(fig, "overview_performance", 330)
        piv = summary.set_index(["Language", "Model"])["Mean"]
        hi_diff = piv.loc[("Hindi", "Qwen3")] - piv.loc[("Hindi", "Gemma 3")]
        bn_diff = piv.loc[("Bengali", "Qwen3")] - piv.loc[("Bengali", "Gemma 3")]
        st.caption(
            f"{METRICS[metric]} · Hindi: Gemma {piv.loc[('Hindi', 'Gemma 3')]:.4f} vs Qwen {piv.loc[('Hindi', 'Qwen3')]:.4f} (Δ {hi_diff:+.4f}) · "
            f"Bengali: Gemma {piv.loc[('Bengali', 'Gemma 3')]:.4f} vs Qwen {piv.loc[('Bengali', 'Qwen3')]:.4f} (Δ {bn_diff:+.4f})"
        )
    st.button("Explore Research Summaries →", type="primary", on_click=navigate, args=("Summary Explorer",))
    st.subheader("Major research findings")
    means = df.groupby("language")[["gemma_bertscore_f1", "qwen_bertscore_f1"]].mean()
    ratios = length_ratios(df)
    rate = df.finish_reason.eq("length").mean() * 100
    findings = [
        ("A modest ROUGE advantage", "Qwen has higher mean ROUGE-1, ROUGE-2 and ROUGE-L in both languages. This measures lexical overlap with references.", COLORS["Qwen3"]),
        ("Hindi: a BERTScore near-tie", f'F1 is {means.loc["Hindi", "gemma_bertscore_f1"]:.4f} for Gemma and {means.loc["Hindi", "qwen_bertscore_f1"]:.4f} for Qwen. The paired interval crosses zero.', COLORS["Gemma 3"]),
        ("Bengali: higher Qwen F1", f'BERTScore F1 is {means.loc["Bengali", "qwen_bertscore_f1"]:.4f} for Qwen and {means.loc["Bengali", "gemma_bertscore_f1"]:.4f} for Gemma.', COLORS["Qwen3"]),
        ("Both models write longer", f'Gemma averages {ratios[ratios.Model.eq("Gemma 3")].Ratio.min():.2f}–{ratios[ratios.Model.eq("Gemma 3")].Ratio.max():.2f}× reference length; Qwen {ratios[ratios.Model.eq("Qwen3")].Ratio.min():.2f}–{ratios[ratios.Model.eq("Qwen3")].Ratio.max():.2f}×. Ratios compare language-level means.', "#183B64"),
        (f"{rate:.1f}% reach the token limit", f'{df.finish_reason.eq("length").sum()}/400 original Qwen outputs finish with “length”. This alone does not prove an incomplete summary.', "#E07A38"),
        ("Different metrics, different choices", "ROUGE-1 and BERTScore F1 disagree on 61/198 eligible Hindi articles (30.8%) and 53/197 Bengali articles (26.9%). Ties are excluded.", "#6B5CA5"),
    ]
    cards = "".join(
        f'<div class="finding" style="--accent:{accent}"><strong>{escape(title)}</strong><p>{escape(description)}</p></div>'
        for title, description, accent in findings
    )
    html(f'<div class="finding-grid">{cards}</div>')
    st.subheader("From articles to evidence")
    workflow(["XL-Sum dataset", "Article sampling", "Model summarization", "Unicode-aware evaluation", "Statistical analysis", "Research findings"])
    st.caption("The paper comparisons are exploratory and unadjusted for multiple testing. ROUGE and BERTScore do not establish factual accuracy. The separate mT5 experiment is available in the Fine-Tuning Lab.")
