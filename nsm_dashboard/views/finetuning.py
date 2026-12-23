from pathlib import Path
from html import escape
import pandas as pd
import plotly.express as px
import streamlit as st
from analytics import default_tokens, legacy_tokens, indic_tokens
from components import heading, html, kpis, workflow, chart, COLORS, note
from data_loader import APP, load_mt5, SourceError


def render(data=None):
    heading("mT5 Fine-Tuning Lab", "Trace the earlier training experiment, its recovered evidence, and the tokenizer correction that makes Indic evaluation meaningful.", "Separate experiment · mT5-small · 600 held-out articles")
    try:
        tables = load_mt5()
    except SourceError as exc:
        st.error(str(exc))
        st.info("Run python nsm_dashboard/extract_evidence.py to extract saved notebook tables. This does not train models.")
        return
    splits = tables["splits"]
    kpis([(int(splits.loc[splits.split.eq(split), "total"].iloc[0]), label, detail) for split, label, detail in [("train", "Training samples", "500 Hindi + 500 Bengali"), ("validation", "Validation samples", "100 Hindi + 100 Bengali"), ("test", "Held-out test samples", "300 Hindi + 300 Bengali")]])
    st.caption("XL-Sum · pinned dataset revision in notebook · sampling seed 42. This experiment has different samples, models, generation settings and evaluation conditions from the 400-article paper study.")
    workflow(["Dataset", "Preprocessing", "Tokenization", "mT5-small", "Configurations A–D", "Model selection", "Held-out evaluation"])
    tabs = st.tabs(["Training & held-out results", "Repetition & examples", "Unicode tokenization lab"])
    with tabs[0]:
        st.subheader("Historical hyperparameter comparison")
        tuning = tables["tuning"]
        tuning = tuning[tuning.run.isin(["A-1", "B-1", "C-1", "D-1"])][["config", "learning rate", "epochs", "validation loss"]]
        a, b = st.columns([1, 1])
        with a:
            st.dataframe(tuning.rename(columns=str.title), hide_index=True, width="stretch", column_config={"Learning Rate": st.column_config.NumberColumn(format="%.5f"), "Validation Loss": st.column_config.NumberColumn(format="%.6f")})
            st.caption("Recorded FP32 runs · 512 input tokens · effective batch size 8 · weight decay 0.01. Config B selected by lowest validation loss.")
        with b:
            fig = px.bar(tuning, x="config", y="validation loss", color="config", text_auto=".4f", color_discrete_map={"A": "#94A3B8", "B": "#2A8C6E", "C": "#AAB9D7", "D": "#AAB9D7"})
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_yaxes(range=[0, float(tuning["validation loss"].max()) * 1.18], title="Validation loss")
            fig.update_layout(showlegend=False)
            chart(fig, "historical_loss", 280, legend_top=False)
        note("Historical Config B's checkpoint was lost. The recovered Config B was trained separately; it is not claimed to be identical. The historical loss above is not a measurement of the recovered checkpoint. Invalid FP16 and legacy-tokenizer ROUGE results are excluded from the charts.")
        st.subheader("Held-out test · recomputed Unicode-aware ROUGE")
        metric = st.selectbox("mT5 evaluation metric", ["rougel", "rouge1", "rouge2"], format_func={"rougel": "ROUGE-L F1", "rouge1": "ROUGE-1 F1", "rouge2": "ROUGE-2 F1"}.get)
        results = tables["results"]
        test = results[results.split == "Held-out Test"].copy()
        fig = px.bar(test, x="language", y=metric, color="model", barmode="group", color_discrete_map=COLORS, text_auto=".4f", hover_data=["n_examples", "association_label"])
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_yaxes(title="Mean ROUGE F1", range=[0, float(test[metric].max()) * 1.18])
        fig.update_xaxes(title="Language")
        chart(fig, "mt5_results", 370)
        st.dataframe(test[["language", "model", "n_examples", "rouge1", "rouge2", "rougel", "association_label"]], hide_index=True, width="stretch")
        st.caption("Source: repaired notebook, saved cell 61 (Section 23.1). Scores retain the four-decimal precision of the saved table. Baseline/original checkpoint associations remain UNRESOLVED in that table; Config B is REGENERATED_FROM_RECOVERED_CHECKPOINT. No predictions are regenerated here.")
        with st.expander("Dataset distribution and provenance"):
            st.dataframe(splits, hide_index=True, width="stretch")
            st.write("The full standalone prediction exports and model weights referenced by the notebook are not present locally. The dashboard preserves its saved recomputed tables, printed examples and figures. Later notebook progress logs do not establish a completed checkpoint identity match.")
            st.write("Training inputs were capped at 512 tokens and targets at 96 tokens. mT5 evaluation keeps Unicode letters and marks; paper evaluation also retains numbers. The two result sets must not be pooled.")
    with tabs[1]:
        st.subheader("Improved overlap still comes with repetition")
        quality = tables["quality"]
        b = quality[quality.text.eq("Config B (recovered)")].set_index("language")
        kpis([(f'{100*b.loc[lang, "share_with_repeated_trigram"]:.1f}%', f"{lang} repeated trigrams", "Share of recovered Config B outputs") for lang in ("Hindi", "Bengali")])
        q = quality[quality.text.isin(["Human reference", "Config B (recovered)"])].copy()
        q["Percent"] = q.share_with_repeated_trigram * 100
        fig = px.bar(q, x="language", y="Percent", color="text", barmode="group", color_discrete_map=COLORS, text_auto=".1f")
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_yaxes(title="Outputs containing a repeated trigram (%)", range=[0, float(q["Percent"].max()) * 1.18])
        chart(fig, "mt5_repetition", 330)
        st.caption("A repeated trigram is a three-token sequence appearing more than once in the same output. Notebook cell 67 uses the mT5 letters-plus-marks tokenizer. Human-reference rates are shown for context.")
        st.subheader("Genuine saved examples")
        examples = APP / "derived_data" / "mt5_examples_cell69.txt"
        if examples.exists():
            text = examples.read_text(encoding="utf-8")
            # Preserve original printed selections and labels; strip only export metadata.
            for block in text.split("\n\n"):
                if block.startswith("[Hindi") or block.startswith("[Bengali"):
                    title, _, body = block.partition("\n")
                    with st.expander(title.strip("[]"), expanded="rajasthan" in title):
                        html(f'<div class="source-article">{escape(body)}</div>')
            st.caption("Verbatim saved cell 69 output. Examples were selected in the notebook, including large gains; they are illustrative, not a representative quality assessment.")
        with st.expander("All saved example excerpts (validation and test)"):
            p = APP / "derived_data" / "mt5_examples_cell40.txt"
            if p.exists():
                html(f'<div class="source-article">{escape(p.read_text(encoding="utf-8"))}</div>')
        note("Higher lexical overlap does not establish factuality, coherence or fluency. The pretrained baseline often emits very short outputs, and the recovered model frequently repeats text. Read these limitations alongside its ROUGE gains.")
    with tabs[2]:
        st.subheader("Why tokenization changes Indic evaluation")
        text = st.text_area("Enter Hindi or Bengali text", "यह एक परीक्षण है। এটি একটি পরীক্ষা। २०२६ 2026", height=105, key="tokenizer_input")
        tokens = [("Default ROUGE-style", default_tokens(text), "Unstemmed ASCII letters and digits only."),
                  ("Legacy word-breaking", legacy_tokens(text), "Python [^\\W_]+ splits at Indic combining marks."),
                  ("Unicode-aware Indic", indic_tokens(text), "mT5: NFC + maximal runs of letters and combining marks.")]
        for col, (title, items, description) in zip(st.columns(3), tokens):
            with col:
                with st.container(border=True):
                    st.subheader(title)
                    st.caption(f"{len(items)} tokens · {description}")
                    chips = "".join(f'<span class="token-chip">{escape(tok)}</span>' for tok in items) or '<span class="token-chip">∅ (0 tokens)</span>'
                    html(f'<div class="token-row">{chips}</div>')
                    st.json(items, expanded=False)
        paper_toks = indic_tokens(text, include_numbers=True)
        tok_counts = pd.DataFrame([
            {"Tokenizer": title, "Tokens": len(items)} for title, items, _ in tokens
        ] + [{"Tokenizer": "Paper Unicode (+numbers)", "Tokens": len(paper_toks)}])
        tok_fig = px.bar(tok_counts, x="Tokenizer", y="Tokens", text="Tokens", color="Tokenizer",
                         color_discrete_sequence=["#94A3B8", "#E07A38", "#2A8C6E", "#3B6FD4"])
        tok_fig.update_traces(textposition="outside", cliponaxis=False)
        tok_fig.update_layout(showlegend=False)
        tok_fig.update_yaxes(title="Extracted token count", range=[0, max(int(tok_counts["Tokens"].max()) * 1.25, 5)])
        chart(tok_fig, "tokenizer_counts", 250, legend_top=False)
        note("Indic vowel signs and other combining marks are part of a written word. The legacy regex treats those marks as boundaries, so परीक्षण breaks into पर, क, षण. The repaired tokenizer keeps the word intact. The default ASCII tokenizer drops the Indic text altogether.")
        with st.expander("Paper tokenizer · numbers retained", expanded=True):
            st.write(paper_toks)
            st.caption("The paper's tokenizer keeps letters + marks + numbers. The mT5 tokenizer keeps letters + marks only. This demonstration does not recompute ROUGE scores or alter either experiment.")
        st.caption("Implementation source: repaired notebook cell 30; paper implementation: 05_evaluate_gemma.py / 05_evaluate_qwen.py. Default behaviour reproduces rouge_score's use_stemmer=False tokenizer.")
