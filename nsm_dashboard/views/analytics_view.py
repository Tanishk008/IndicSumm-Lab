import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from analytics import metric_summary, length_data, length_ratios, win_counts
from components import heading, chart, COLORS, kpis, note
from data_loader import METRICS


def render(data):
    heading("Research Analytics", "Follow the evidence across model scores, metric disagreement, summary length, and generation behaviour.")
    language = st.selectbox("Language scope", ["Both languages", "Hindi", "Bengali"], key="analytics_language")
    df = data.articles if language == "Both languages" else data.articles[data.articles.language == language]
    tabs = st.tabs(["Model performance", "Disagreement & statistics", "Summary length", "Generation analysis"])
    with tabs[0]:
        st.subheader("Lexical overlap and contextual similarity")
        st.caption("Means on matched articles. Hover for sample standard deviations and counts; SD is descriptive spread, not a confidence interval.")
        summary = metric_summary(df)
        for family, title in [("ROUGE", "ROUGE F1"), ("BERTScore", "BERTScore precision, recall & F1")]:
            subset = summary[summary.Metric.str.startswith(family)]
            fig = px.bar(subset, x="Metric", y="Mean", color="Model", facet_col="Language", barmode="group",
                         color_discrete_map=COLORS, text_auto=".4f", hover_data={"Mean": ":.6f", "SD": ":.6f", "Articles": True})
            fig.for_each_annotation(lambda a: a.update(text=a.text.replace("Language=", "")))
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_yaxes(range=[0, float(subset["Mean"].max()) * 1.18], title=title)
            chart(fig, f"performance_{family}", 360)
        st.subheader("Aggregate results")
        st.dataframe(summary, hide_index=True, width="stretch", column_config={"Mean": st.column_config.NumberColumn(format="%.6f"), "SD": st.column_config.NumberColumn(format="%.6f")})
        st.download_button("Download displayed aggregate results", summary.to_csv(index=False).encode("utf-8-sig"), "paper_aggregates.csv", "text/csv")
        st.caption("Derived means, SD (ddof=1), and n are reconciled against gemma_qwen_comparison_by_language.csv. No scoring model is run.")
    with tabs[1]:
        metric = st.selectbox("Article-level win metric", list(METRICS), format_func=METRICS.get, key="win_metric")
        wins = win_counts(df, metric)
        a, b = st.columns([1.2, 1])
        with a:
            st.subheader("Higher scores & ties")
            fig = px.bar(wins, x="Articles", y="Language", color="Outcome", orientation="h", text="Articles", color_discrete_map=COLORS)
            fig.update_traces(insidetextanchor="middle", constraintext="both")
            chart(fig, "metric_wins", 290)
        with b:
            st.subheader("When metrics disagree")
            disagree = df.groupby("language").agg(Disagreements=("metric_disagreement", "sum"), Eligible=("disagreement_eligible", "sum")).reset_index()
            disagree["Percent"] = 100 * disagree.Disagreements / disagree.Eligible
            fig = px.bar(disagree, x="language", y="Percent", text_auto=".1f", color_discrete_sequence=["#6B5CA5"], hover_data=["Disagreements", "Eligible"])
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_xaxes(title=None)
            fig.update_yaxes(title="Eligible articles (%)", range=[0, 42])
            chart(fig, "metric_disagreements", 290, legend_top=False)
            st.dataframe(disagree.rename(columns={"language": "Language"}), hide_index=True, width="stretch")
        st.caption("Disagreement always compares ROUGE-1 F1 with BERTScore F1. Articles tied in either metric are excluded; changing the win metric does not change this definition.")
        st.subheader("Paired bootstrap confidence intervals")
        if data.bootstrap.empty:
            st.warning("The original bootstrap CSV is unavailable. Confidence intervals are not estimated by this dashboard.")
        else:
            boot = data.bootstrap.copy()
            if language != "Both languages":
                boot = boot[boot.language == language]
            x_min = min(float(boot.ci_lower.min()) - 0.008, -0.025)
            x_max = max(float(boot.ci_upper.max()) + 0.008, 0.055)
            for col, (lang, g) in zip(st.columns(boot.language.nunique()), boot.groupby("language", sort=False)):
                with col:
                    st.markdown(f"**{lang}**")
                    fig = go.Figure()
                    for excludes, label, symbol in [(True, "Excludes zero", "circle"), (False, "Crosses zero", "circle-open")]:
                        sub = g[g.excludes_zero.eq(excludes)]
                        fig.add_trace(go.Scatter(x=sub.mean_difference, y=sub.metric, mode="markers", name=label,
                            marker=dict(size=10, symbol=symbol, color="#183B64"),
                            error_x=dict(type="data", symmetric=False, array=sub.ci_upper-sub.mean_difference,
                                         arrayminus=sub.mean_difference-sub.ci_lower, color="#8197B4", thickness=2),
                            customdata=sub[["ci_lower", "ci_upper", "n"]].values,
                            hovertemplate="%{y}<br>Qwen − Gemma: %{x:.5f}<br>95% CI: [%{customdata[0]:.5f}, %{customdata[1]:.5f}]<br>n = %{customdata[2]}<extra></extra>"))
                    fig.add_vline(x=0, line_width=1, line_dash="dash", line_color="#64748B")
                    fig.update_layout(xaxis_title="Qwen − Gemma (mean score difference)")
                    fig.update_xaxes(range=[x_min, x_max])
                    chart(fig, f"bootstrap_{lang}", 340)
            with st.expander("Exact saved bootstrap values"):
                st.dataframe(boot, hide_index=True, width="stretch")
        note("95% percentile intervals use the original 10,000 paired bootstrap resamples (seed 42). Paper comparisons are exploratory and unadjusted for multiple testing. Intervals describe this sample, not universal model superiority.")
    with tabs[2]:
        st.subheader("How much do the models write?")
        st.caption("Source: consistent_word_counts_per_example.csv · NFC-normalized, whitespace-separated words. These are not model-token counts.")
        long = length_data(df)
        means = long.groupby(["Language", "Model"], sort=False).Words.agg(["mean", "std", "count"]).reset_index()
        a, b = st.columns(2)
        with a:
            fig = px.bar(means, x="Language", y="mean", color="Model", barmode="group", color_discrete_map=COLORS, text_auto=".2f", hover_data=["std", "count"])
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_yaxes(title="Mean whitespace-separated words", range=[0, float(means["mean"].max()) * 1.18])
            chart(fig, "length_means", 340)
        with b:
            ratios = length_ratios(df)
            fig = px.bar(ratios, x="Language", y="Ratio", color="Model", barmode="group", text_auto=".2f", color_discrete_map=COLORS)
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.add_hline(y=1, line_dash="dash", line_color="#94A3B8")
            fig.update_yaxes(title="Mean model length / mean reference length", range=[0, float(ratios["Ratio"].max()) * 1.18])
            chart(fig, "length_ratios", 340)
        st.caption("The reference-length ratio divides the mean model word count by the mean reference word count within each language; it is not the mean of article-level ratios.")
        fig = px.histogram(long, x="Words", color="Model", facet_col="Language", barmode="overlay", opacity=.65, nbins=30, color_discrete_map=COLORS)
        fig.for_each_annotation(lambda a: a.update(text=a.text.replace("Language=", "")))
        fig.update_yaxes(title="Articles")
        chart(fig, "length_histogram", 350)
        fig = px.box(long, x="Model", y="Words", color="Model", facet_col="Language", color_discrete_map=COLORS, points="outliers")
        fig.update_traces(boxmean=True)
        fig.for_each_annotation(lambda a: a.update(text=a.text.replace("Language=", "")))
        chart(fig, "length_boxplot", 350)
        with st.expander("Length statistics and source data"):
            st.dataframe(means, hide_index=True, width="stretch")
            st.download_button("Download displayed word counts", df[["language", "id", "reference_words", "gemma_words", "qwen_words"]].to_csv(index=False).encode("utf-8-sig"), "consistent_word_counts.csv", "text/csv")
    with tabs[3]:
        st.subheader("Original Qwen generation finish reasons")
        n_length = int(df.finish_reason.eq("length").sum())
        kpis([(f"{n_length}/{len(df)}", "Token-limit finishes", "Original checkpoint"), (f"{100*n_length/len(df):.2f}%", "Reached output budget", "Configured maximum: 256 tokens"), (int(df.finish_reason.eq("stop").sum()), "Stop finishes", "Original checkpoint")])
        finishes = df.groupby(["language", "finish_reason"]).size().rename("Articles").reset_index()
        finishes["Percent"] = finishes.Articles / finishes.groupby("language").Articles.transform("sum") * 100
        a, b = st.columns(2)
        for col, measure, label in [(a, "Articles", "Article count"), (b, "Percent", "Within-language percentage")]:
            with col:
                fig = px.bar(finishes, x="language", y=measure, color="finish_reason", text_auto=".1f" if measure == "Percent" else True,
                             color_discrete_map={"length": "#E07A38", "stop": "#94A3B8"}, hover_data=["Articles", "Percent"])
                fig.update_traces(insidetextanchor="middle", constraintext="both")
                fig.update_xaxes(title="Language")
                fig.update_yaxes(title=label)
                chart(fig, f"finishes_{measure}", 340)
        note("“length” means generation reached the configured output-token limit. It does not independently prove that the summary is incomplete. Original Gemma finish reasons are unavailable; finish reasons from its separate rerun are not used.")
        st.caption("No inference timing, throughput, cost, or memory-efficiency measurements were recorded for this comparison.")
