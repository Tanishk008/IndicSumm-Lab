from html import escape
import random
import pandas as pd
import plotly.express as px
import streamlit as st
from analytics import filter_articles
from components import heading, html, summary_card, COLORS, note, chart
from data_loader import DEMO_ID, METRICS


def demo():
    st.session_state.explorer_language = "Hindi"
    st.session_state.explorer_scope = "Metric disagreement"
    st.session_state.explorer_winner = "All models"
    st.session_state.explorer_search = ""
    st.session_state.article_id = DEMO_ID


def demo_length_limit(articles):
    bn_len = articles[(articles.language == "Bengali") & (articles.finish_reason == "length")]
    st.session_state.explorer_language = "Bengali"
    st.session_state.explorer_scope = "All articles"
    st.session_state.explorer_winner = "All models"
    st.session_state.explorer_search = ""
    if not bn_len.empty:
        st.session_state.article_id = bn_len.iloc[0].id


def move(ids, offset):
    current = st.session_state.get("article_id", ids[0])
    index = ids.index(current) if current in ids else 0
    st.session_state.article_id = ids[(index + offset) % len(ids)]


def random_article(ids):
    choices = [i for i in ids if i != st.session_state.get("article_id")]
    st.session_state.article_id = random.choice(choices or ids)


def render(data):
    heading("Summary Explorer", "Read the source, compare three summaries, and inspect the evaluation signals for each article.")
    with st.container(border=True):
        a, b, c = st.columns([1, 1.4, 2.1])
        language = a.selectbox("Language", ["Hindi", "Bengali"], key="explorer_language")
        scope = b.selectbox("Article group", ["All articles", "Metric disagreement"], key="explorer_scope")
        query = c.text_input("Search title or article ID", key="explorer_search", placeholder="Type in Hindi, Bengali, or an article ID…")
        a, b, c, d = st.columns([1.2, 1.2, 1.2, 1.2])
        winner = a.selectbox("Higher-scoring model", ["All models", "Gemma 3", "Qwen3"], key="explorer_winner")
        metric = b.selectbox("Score used for filter", list(METRICS), format_func=METRICS.get, key="explorer_metric")
        with c:
            st.caption("Conflicting metric case")
            st.button("Open disagreement example", on_click=demo, width="stretch")
        with d:
            st.caption("Output budget reached")
            st.button("Open token-limit example", on_click=demo_length_limit, args=(data.articles,), width="stretch")
        filtered = filter_articles(data.articles, language, scope == "Metric disagreement", winner, metric, query)
        filter_parts = [f"{language}", f"{scope}", f"Winner: {winner}"]
        if query.strip():
            filter_parts.append(f'Search: "{query.strip()}"')
        html(f'<div class="filter-pill">Active view: {escape(" · ".join(filter_parts))} · {len(filtered)} matching</div>')
        if filtered.empty:
            st.info("No articles match these filters. Clear the search or choose All articles / All models.")
            return
        ids = filtered.id.tolist()
        labels = {r.id: f"{r.title or r.id} · {r.id}" for r in filtered.itertuples()}
        if st.session_state.get("article_id") not in ids:
            st.session_state.article_id = DEMO_ID if DEMO_ID in ids else ids[0]
        st.selectbox("Select article · type to search", ids, format_func=labels.get, key="article_id")
        a, b, c, d = st.columns([1, 1, 1.3, 3])
        a.button("← Previous", on_click=move, args=(ids, -1), width="stretch")
        b.button("Next →", on_click=move, args=(ids, 1), width="stretch")
        c.button("Random article", on_click=random_article, args=(ids,), width="stretch")
        d.caption(f"Article {ids.index(st.session_state.article_id)+1} of {len(ids)} matching articles · {language}")
    row = filtered.set_index("id").loc[st.session_state.article_id]
    html(f'<div class="article-title">{escape(row.title or st.session_state.article_id)}</div>')
    st.caption(f"{language} · Article ID: {st.session_state.article_id}")
    if row.url.startswith(("https://", "http://")):
        st.link_button("Read original BBC article ↗", row.url)
    with st.expander("Read the complete source article"):
        html(f'<div class="source-article">{escape(str(row.article))}</div>')
    if row.metric_disagreement:
        r_pref = "Qwen3" if row.qwen_rouge1_f1 > row.gemma_rouge1_f1 else "Gemma 3"
        b_pref = "Qwen3" if row.qwen_bertscore_f1 > row.gemma_bertscore_f1 else "Gemma 3"
        st.info(f"Metric Disagreement Detected — ROUGE-1 favours {r_pref} while BERTScore F1 favours {b_pref}. Lexical overlap and contextual similarity can produce different preferences. Neither verifies factual accuracy.")
    cards = st.columns(3)
    with cards[0]:
        summary_card("Journalist-Written Reference", row.human_summary, row.reference_words, COLORS["Human reference"], "XL-Sum reference", "Human reference · BBC news / XL-Sum")
    for col, model, label in [(cards[1], "gemma", "Gemma 3"), (cards[2], "qwen", "Qwen3")]:
        with col:
            stats = f'ROUGE-1 {row[f"{model}_rouge1_f1"]:.4f} · BERTScore F1 {row[f"{model}_bertscore_f1"]:.4f}'
            if model == "qwen":
                stats += f" · Finish: {row.finish_reason}"
            summary_card(label, row[f"{model}_summary"], row[f"{model}_words"], COLORS[label], "Saved experimental output", stats)
    st.caption("Counts are whitespace-separated words, not model tokens. Original Gemma finish reasons were not recorded.")
    left_col, right_col = st.columns([1.45, 1])
    with left_col:
        st.subheader("Article-level metric comparison")
        rows = []
        for m_key, label in METRICS.items():
            g, q = row[f"gemma_{m_key}"], row[f"qwen_{m_key}"]
            rows.append({"Metric": label, "Gemma 3": g, "Qwen3": q, "Higher score": "Gemma 3" if g > q else "Qwen3" if q > g else "Tie"})
        table = pd.DataFrame(rows)
        def highlight(r):
            result = [""] * len(r)
            if r["Higher score"] != "Tie":
                result[list(r.index).index(r["Higher score"])] = "background-color: #EAF3EF; color: #24664C; font-weight: bold"
            return result
        st.dataframe(table.style.apply(highlight, axis=1).format({"Gemma 3": "{:.4f}", "Qwen3": "{:.4f}"}), hide_index=True, width="stretch")
    with right_col:
        st.subheader("Summary word-count comparison")
        wc_df = pd.DataFrame([
            {"Source": "Human reference", "Words": int(row.reference_words)},
            {"Source": "Gemma 3", "Words": int(row.gemma_words)},
            {"Source": "Qwen3", "Words": int(row.qwen_words)},
        ])
        wc_fig = px.bar(wc_df, x="Words", y="Source", orientation="h", color="Source",
                        color_discrete_map=COLORS, text="Words")
        wc_fig.update_traces(textposition="outside", cliponaxis=False)
        wc_fig.update_layout(showlegend=False)
        wc_fig.update_xaxes(title="Whitespace-separated words", range=[0, max(wc_df["Words"].max() * 1.22, 10)])
        wc_fig.update_yaxes(title=None)
        chart(wc_fig, "explorer_word_counts", 250, legend_top=False)
    note("A higher score means greater similarity to the reference under that metric. It is not proof of factual accuracy or overall summary quality.")
    with st.expander("Additional ROUGE precision and recall"):
        st.dataframe(pd.DataFrame([{"Metric": f"{name} {stat}", "Gemma 3": row[f"gemma_{key}_{stat}"], "Qwen3": row[f"qwen_{key}_{stat}"]}
                                  for key, name in [("rouge1", "ROUGE-1"), ("rouge2", "ROUGE-2"), ("rougel", "ROUGE-L")] for stat in ("precision", "recall")]), hide_index=True, width="stretch")
