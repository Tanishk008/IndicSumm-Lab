"""Deterministic display calculations; no model inference or metric re-evaluation."""
import re
import unicodedata
import pandas as pd
from data_loader import METRICS, MODELS


def metric_summary(df):
    return pd.DataFrame([
        {"Language": language, "Model": label, "Metric": METRICS[metric],
         "Mean": group[f"{model}_{metric}"].mean(), "SD": group[f"{model}_{metric}"].std(ddof=1),
         "Articles": group[f"{model}_{metric}"].count()}
        for language, group in df.groupby("language", sort=False)
        for model, label in MODELS.items() for metric in METRICS
    ])


def length_data(df):
    long = df.melt(id_vars=["language", "id"], value_vars=["reference_words", "gemma_words", "qwen_words"], var_name="Model", value_name="Words")
    long["Model"] = long.Model.map({"reference_words": "Human reference", "gemma_words": "Gemma 3", "qwen_words": "Qwen3"})
    return long.rename(columns={"language": "Language"})


def length_ratios(df):
    means = df.groupby("language")[["reference_words", "gemma_words", "qwen_words"]].mean()
    return pd.DataFrame([{"Language": lang, "Model": label, "Ratio": row[f"{model}_words"] / row.reference_words}
                         for lang, row in means.iterrows() for model, label in MODELS.items()])


def win_counts(df, metric):
    rows = []
    for language, g in df.groupby("language"):
        delta = g[f"qwen_{metric}"] - g[f"gemma_{metric}"]
        for label, n in [("Gemma 3", (delta < 0).sum()), ("Qwen3", (delta > 0).sum()), ("Tie", (delta == 0).sum())]:
            rows.append({"Language": language, "Outcome": label, "Articles": int(n)})
    return pd.DataFrame(rows)


def filter_articles(df, language, disagreement=False, winner="All models", metric="rouge1_f1", query=""):
    result = df[df.language.eq(language)]
    if disagreement:
        result = result[result.metric_disagreement]
    if winner != "All models":
        a, b = ("gemma", "qwen") if winner == "Gemma 3" else ("qwen", "gemma")
        result = result[result[f"{a}_{metric}"] > result[f"{b}_{metric}"]]
    if query.strip():
        result = result[result.title.str.contains(query.strip(), case=False, regex=False, na=False) | result.id.str.contains(query.strip(), case=False, regex=False, na=False)]
    return result


def indic_tokens(text, include_numbers=False):
    """Cell 30's exact letters+marks loop; paper adds Unicode numbers explicitly."""
    text = unicodedata.normalize("NFC", str(text)).lower()
    categories = ("L", "M", "N") if include_numbers else ("L", "M")
    tokens, current = [], []
    for ch in text:
        if unicodedata.category(ch)[0] in categories:
            current.append(ch)
        elif current:
            tokens.append("".join(current))
            current = []
    if current:
        tokens.append("".join(current))
    return tokens


def default_tokens(text):
    # rouge_score.tokenize, with use_stemmer=False as in notebook cell 30.
    text = re.sub(r"[^a-z0-9]+", " ", str(text).lower())
    return [x for x in re.split(r"\s+", text) if re.match(r"^[a-z0-9]+$", x)]


def legacy_tokens(text):
    return re.findall(r"[^\W_]+", str(text).lower(), flags=re.UNICODE)
