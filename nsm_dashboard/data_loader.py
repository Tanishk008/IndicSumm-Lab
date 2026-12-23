"""Centralized, cached, read-only research loading with strict keyed joins."""
from dataclasses import dataclass
from pathlib import Path
import json
import os
import unicodedata

import numpy as np
import pandas as pd
import streamlit as st

APP = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("INDICSUMM_RESEARCH_ROOT", APP.parent)).expanduser().resolve()
KEY = ["language", "id"]
METRICS = {
    "rouge1_f1": "ROUGE-1 F1", "rouge2_f1": "ROUGE-2 F1", "rougel_f1": "ROUGE-L F1",
    "bertscore_precision": "BERTScore precision", "bertscore_recall": "BERTScore recall",
    "bertscore_f1": "BERTScore F1",
}
MODELS = {"gemma": "Gemma 3", "qwen": "Qwen3"}
FILES = {
    "sample": "results/xlsum_sample_200_per_language.csv",
    "gemma": "results/gemma_generations_checkpoint.csv",
    "qwen": "results/qwen_generations_checkpoint.csv",
    "comparison": "results/gemma_qwen_comparison_per_example.csv",
    "aggregates": "results/gemma_qwen_comparison_by_language.csv",
    "lengths": "results/consistent_word_counts_per_example.csv",
    "gemma_eval": "results/gemma_evaluation_per_example.csv",
    "qwen_eval": "results/qwen_evaluation_per_example.csv",
    "bootstrap": "figure3_bootstrap_results.csv",
    "disagreements": "figure4_metric_disagreements.csv",
    "wins": "figure4_win_counts.csv",
}
DEMO_ID = "130912_guinnness_record_bulgarian_swim_sr"


class SourceError(ValueError):
    """Actionable source-integrity error; never silently repair research values."""


def read_csv(path: Path) -> pd.DataFrame:
    if not path.is_file():
        raise SourceError(f"Missing research file: {path}. Restore this artifact or set INDICSUMM_RESEARCH_ROOT.")
    try:
        df = pd.read_csv(path, encoding="utf-8-sig", dtype={"id": "string"}, skip_blank_lines=True)
    except (ValueError, UnicodeError) as exc:
        raise SourceError(f"Cannot read {path.name}: {exc}") from exc
    columns = [str(c).strip().lower() for c in df.columns]
    if len(set(columns)) != len(columns):
        raise SourceError(f"Ambiguous normalized columns in {path.name}")
    df.columns = columns
    if "language" in df:
        df["language"] = df.language.astype("string").str.strip().str.title()
    return df


def require(df, columns, source):
    missing = set(columns) - set(df.columns)
    if missing:
        raise SourceError(f"{source}: missing columns {sorted(missing)}")


def check_keys(df, source):
    require(df, KEY, source)
    if df[KEY].isna().any().any() or df[KEY].astype(str).apply(lambda c: c.str.strip().eq("")).any().any():
        raise SourceError(f"{source}: missing article identity")
    if df.duplicated(KEY).any():
        raise SourceError(f"{source}: duplicate language/article pairs; join refused")


def same_keys(left, right, source):
    check_keys(left, "sample")
    check_keys(right, source)
    if set(map(tuple, left[KEY].values)) != set(map(tuple, right[KEY].values)):
        raise SourceError(f"{source}: article keys differ from sample; unrelated or incomplete samples cannot be merged")


def safe_join(left, right, source):
    same_keys(left, right, source)
    overlap = (set(left) & set(right)) - set(KEY)
    if overlap:
        raise SourceError(f"{source}: ambiguous overlapping columns {sorted(overlap)}")
    return left.merge(right, on=KEY, how="left", validate="one_to_one")


def compare_text(left, right, columns, source):
    same_keys(left, right, source)
    require(right, columns, source)
    pair = left[KEY + columns].merge(right[KEY + columns], on=KEY, validate="one_to_one", suffixes=("_a", "_b"))
    for col in columns:
        if not pair[f"{col}_a"].fillna("").eq(pair[f"{col}_b"].fillna("")).all():
            raise SourceError(f"{source}: {col} differs from original sample/checkpoint")


def count_words(value):
    return len(unicodedata.normalize("NFC", str(value)).strip().split()) if pd.notna(value) else 0


@dataclass
class ResearchData:
    articles: pd.DataFrame
    aggregates: pd.DataFrame
    bootstrap: pd.DataFrame
    disagreements: pd.DataFrame
    wins: pd.DataFrame
    checks: list
    warnings: list


def source_fingerprint(root=ROOT):
    return tuple((name, (root / path).stat().st_mtime_ns if (root / path).exists() else None)
                 for name, path in FILES.items())


@st.cache_data(show_spinner=False)
def load_research(root_string=str(ROOT), fingerprint=None):
    root = Path(root_string)
    sources = {name: read_csv(root / path) for name, path in FILES.items()
               if name not in ("bootstrap", "disagreements", "wins")}
    sample = sources["sample"]
    checks, warnings = [], []

    def checked(name, condition, detail):
        if not condition:
            raise SourceError(f"Integrity check failed: {name}. {detail}")
        checks.append({"Check": name, "Result": "PASS", "Evidence": detail})

    check_keys(sample, FILES["sample"])
    require(sample, ["article", "human_summary"], "sample")
    checked("Paper sample", sample.groupby("language").size().to_dict() == {"Bengali": 200, "Hindi": 200}, "200 Hindi + 200 Bengali; 400 unique language/id pairs")
    for col in ("article", "human_summary"):
        checked(f"Complete {col}", sample[col].notna().all() and sample[col].str.strip().ne("").all(), "400 nonempty original values")
    for col in ("title", "url"):
        if col not in sample:
            sample[col] = ""
            warnings.append(f"Article {col} unavailable in sample; displayed only when present.")
        sample[col] = sample[col].fillna("")
    checked("Distinct source articles", not sample.article.duplicated().any(), "No duplicated full article text in the sampled 400 records")
    nonempty_urls = sample.loc[sample.url.str.strip().ne(""), "url"]
    checked("Distinct source URLs", not nonempty_urls.duplicated().any(), "No duplicated nonempty source URLs in the paper sample")
    articles = sample.copy()
    for model in MODELS:
        source = sources[model]
        compare_text(sample, source, ["article", "human_summary"], FILES[model])
        require(source, [f"{model}_summary", "status"], FILES[model])
        checked(f"{model.title()} saved outputs", source.status.eq("success").all() and source[f"{model}_summary"].notna().all() and source[f"{model}_summary"].str.strip().ne("").all(), "400 successful nonempty checkpoint summaries")
        columns = KEY + [f"{model}_summary"]
        if model == "qwen":
            require(source, ["finish_reason"], FILES[model])
            columns += ["finish_reason"]
        articles = safe_join(articles, source[columns], FILES[model])
    compare_text(articles, sources["qwen"], ["gemma_summary"], "Qwen checkpoint's saved Gemma outputs")
    comparison = sources["comparison"]
    compare_text(articles, comparison, ["human_summary", "gemma_summary", "qwen_summary"], FILES["comparison"])
    metric_cols = [f"{m}_{metric}" for m in MODELS for metric in METRICS]
    require(comparison, metric_cols, FILES["comparison"])
    for col in metric_cols:
        comparison[col] = pd.to_numeric(comparison[col], errors="coerce")
    checked("Evaluation scores", comparison[metric_cols].notna().all().all() and comparison[metric_cols].apply(lambda c: c.between(0, 1).all()).all(), "4,800 paired metric values present, finite and within [0, 1]")
    articles = safe_join(articles, comparison[KEY + metric_cols], FILES["comparison"])
    for model in MODELS:
        evaluation = sources[f"{model}_eval"]
        same_keys(articles, evaluation, f"{model} evaluation")
        pair = articles.merge(evaluation[KEY + list(METRICS)], on=KEY, validate="one_to_one")
        checked(f"{model.title()} metric provenance", all(np.allclose(pair[f"{model}_{m}"], pair[m], rtol=0, atol=1e-12) for m in METRICS), "Paired comparison matches original per-example evaluation")
        extra = [c for c in evaluation if c.startswith("rouge") and c.endswith(("precision", "recall"))]
        articles = safe_join(articles, evaluation[KEY + extra].rename(columns={c: f"{model}_{c}" for c in extra}), f"{model} ROUGE precision/recall")
    lengths = sources["lengths"]
    require(lengths, ["reference_words", "gemma_words", "qwen_words"], FILES["lengths"])
    articles = safe_join(articles, lengths, FILES["lengths"])
    for prefix, textcol in [("reference", "human_summary"), ("gemma", "gemma_summary"), ("qwen", "qwen_summary")]:
        checked(f"{prefix.title()} word counts", articles[f"{prefix}_words"].eq(articles[textcol].map(count_words)).all(), "Authoritative consistent CSV matches NFC + whitespace splitting")
    aggregates = sources["aggregates"]
    require(aggregates, ["language", "model", "n"] + [f"{m}_{s}" for m in METRICS for s in ("mean", "std")], "aggregates")
    checked("Aggregate rows", len(aggregates) == 4 and not aggregates.duplicated(["language", "model"]).any(), "One row per language/model")
    for row in aggregates.itertuples(index=False):
        model = "gemma" if "gemma" in row.model.lower() else "qwen" if "qwen" in row.model.lower() else None
        checked(f"Aggregate identity {row.language}/{row.model}", model is not None and row.language in ("Hindi", "Bengali"), "Known study language and model")
        group = articles[articles.language == row.language]
        ok = len(group) == row.n and all(np.isclose(getattr(row, f"{m}_{s}"), getattr(group[f"{model}_{m}"], s)(), rtol=0, atol=1e-10) for m in METRICS for s in ("mean", "std"))
        checked(f"Aggregate {row.language}/{row.model}", ok, "n, full-precision means and sample standard deviations reconcile")
    r = articles.qwen_rouge1_f1 - articles.gemma_rouge1_f1
    b = articles.qwen_bertscore_f1 - articles.gemma_bertscore_f1
    articles["disagreement_eligible"] = r.ne(0) & b.ne(0) & r.notna() & b.notna()
    articles["metric_disagreement"] = articles.disagreement_eligible & np.sign(r).ne(np.sign(b))
    for language, expected in {"Hindi": (61, 198, 182), "Bengali": (53, 197, 193)}.items():
        g = articles[articles.language == language]
        checked(f"{language} disagreements", (int(g.metric_disagreement.sum()), int(g.disagreement_eligible.sum())) == expected[:2], f"{expected[0]}/{expected[1]} eligible; exact ties excluded")
        checked(f"{language} original Qwen finish reasons", int(g.finish_reason.eq("length").sum()) == expected[2] and g.finish_reason.isin(["length", "stop"]).all(), f"{expected[2]}/200 length; remaining stop")
    optional = {}
    for key in ("bootstrap", "disagreements", "wins"):
        if (root / FILES[key]).exists():
            optional[key] = read_csv(root / FILES[key])
        else:
            optional[key] = pd.DataFrame()
            warnings.append(f"Missing {FILES[key]}; the corresponding saved evidence is unavailable.")
    checked("Demonstration article", articles.id.eq(DEMO_ID).any(), DEMO_ID)
    if not optional["bootstrap"].empty:
        labels = dict(zip(["ROUGE-1", "ROUGE-2", "ROUGE-L", "BERTScore P", "BERTScore R", "BERTScore F1"], METRICS))
        boot = optional["bootstrap"]
        require(boot, ["language", "metric", "n", "mean_difference", "ci_lower", "ci_upper", "excludes_zero"], "bootstrap")
        checked("Bootstrap coverage", len(boot) == 12 and not boot.duplicated(["language", "metric"]).any(), "12 saved language/metric intervals")
        for row in boot.itertuples():
            if row.metric not in labels or row.language not in ("Hindi", "Bengali"):
                raise SourceError("Unknown language/metric in bootstrap source")
            metric = labels[row.metric]
            g = articles[articles.language == row.language]
            checked(f"Bootstrap {row.language}/{row.metric}", row.n == len(g) and np.isclose(row.mean_difference, (g[f"qwen_{metric}"] - g[f"gemma_{metric}"]).mean(), atol=1e-12, rtol=0) and row.ci_lower <= row.mean_difference <= row.ci_upper and bool(row.excludes_zero) == (row.ci_lower > 0 or row.ci_upper < 0), "Original 95% interval; Qwen-minus-Gemma mean reconciles")
    if not optional["disagreements"].empty:
        for row in optional["disagreements"].itertuples():
            g = articles[articles.language == row.language]
            checked(f"Disagreement CSV {row.language}", row.disagreements == g.metric_disagreement.sum() and row.eligible_articles == g.disagreement_eligible.sum() and np.isclose(row.percent, 100 * row.disagreements / row.eligible_articles), "Saved figure-4 counts and percentage reconcile")
    if not optional["wins"].empty:
        labels = {"ROUGE-1": "rouge1_f1", "ROUGE-2": "rouge2_f1", "ROUGE-L": "rougel_f1", "BERTScore F1": "bertscore_f1"}
        for row in optional["wins"].itertuples():
            g = articles[articles.language == row.language]
            delta = g[f"qwen_{labels[row.metric]}"] - g[f"gemma_{labels[row.metric]}"]
            checked(f"Wins {row.language}/{row.metric}", (row.qwen_higher, row.gemma_higher, row.tie, row.n) == (int((delta > 0).sum()), int((delta < 0).sum()), int((delta == 0).sum()), len(g)), "Exact per-article comparisons reconcile")
    return ResearchData(articles, aggregates, optional["bootstrap"], optional["disagreements"], optional["wins"], checks, warnings)


@st.cache_data(show_spinner=False)
def load_mt5():
    return {name: read_csv(APP / "derived_data" / f"mt5_{name}.csv")
            for name in ("splits", "tuning", "results", "quality")}


def paper_path():
    return next(ROOT.glob("How Well Do Small Open-Weight*.pdf"), None)


def figure_manifest():
    path = APP / "derived_data" / "paper_figures.json"
    return json.loads(path.read_text()) if path.exists() else []
