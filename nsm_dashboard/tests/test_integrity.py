import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from data_loader import APP, ROOT, DEMO_ID, SourceError, load_research, load_mt5, read_csv, safe_join, figure_manifest
from analytics import filter_articles, default_tokens, legacy_tokens, indic_tokens, length_ratios
from validate import validate


@pytest.fixture(scope="module")
def data():
    return load_research()


def test_original_files_untouched():
    report = validate()
    assert report["passed"], report["original_files"]
    assert not report["original_files"]["changed"]


def test_counts_and_full_precision_metrics(data):
    assert len(data.articles) == 400
    assert data.articles.groupby("language").size().to_dict() == {"Hindi": 200, "Bengali": 200}
    assert len(data.checks) >= 48
    means = data.articles.groupby("language").mean(numeric_only=True)
    expected = {"Hindi": {"gemma_rouge1_f1": .2417, "qwen_rouge1_f1": .2480, "gemma_rougel_f1": .1582, "qwen_rougel_f1": .1694, "gemma_bertscore_f1": .7052, "qwen_bertscore_f1": .7058},
                "Bengali": {"gemma_rouge1_f1": .1458, "qwen_rouge1_f1": .1615, "gemma_rougel_f1": .1048, "qwen_rougel_f1": .1276, "gemma_bertscore_f1": .6957, "qwen_bertscore_f1": .7102}}
    for lang, values in expected.items():
        for key, value in values.items():
            assert round(means.loc[lang, key], 4) == value


def test_disagreements_and_filters(data):
    for lang, count, eligible in [("Hindi", 61, 198), ("Bengali", 53, 197)]:
        filtered = filter_articles(data.articles, lang, True)
        assert len(filtered) == count
        assert data.articles.query("language == @lang").disagreement_eligible.sum() == eligible
        assert (filtered.qwen_rouge1_f1 - filtered.gemma_rouge1_f1).mul(filtered.qwen_bertscore_f1 - filtered.gemma_bertscore_f1).lt(0).all()
    demo = filter_articles(data.articles, "Hindi", query=DEMO_ID)
    assert len(demo) == 1 and bool(demo.iloc[0].metric_disagreement)
    assert filter_articles(data.articles, "Hindi", query="no-matching-article-zzzz").empty
    winner = filter_articles(data.articles, "Bengali", winner="Qwen3", metric="rougel_f1")
    assert len(winner) == 124


def test_word_count_ratios_and_finish_reasons(data):
    ratios = length_ratios(data.articles).set_index(["Language", "Model"]).Ratio
    assert round(ratios.loc[("Hindi", "Gemma 3")], 2) == 2.70
    assert round(ratios.loc[("Bengali", "Qwen3")], 2) == 1.65
    assert data.articles.finish_reason.eq("length").sum() == 375


def test_duplicate_and_unrelated_samples_rejected():
    a = pd.DataFrame({"language": ["Hindi"], "id": ["001"], "value": [1]})
    b = pd.DataFrame({"language": ["Hindi"], "id": ["001"], "score": [.5]})
    assert len(safe_join(a, b, "fixture")) == 1
    with pytest.raises(SourceError, match="duplicate"):
        safe_join(a, pd.concat([b,b]), "fixture")
    with pytest.raises(SourceError, match="differ"):
        safe_join(a, b.assign(id="002"), "fixture")
    with pytest.raises(SourceError, match="missing article identity"):
        safe_join(a, b.assign(id=None), "fixture")


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig"])
def test_unicode_encoding_ids_and_missing_optional_values(tmp_path, encoding):
    file = tmp_path / "sample.csv"
    file.write_text("language,id,title,url\nHindi,001,परीक्षण,\nBengali,002,পরীক্ষা,\n", encoding=encoding)
    df = read_csv(file)
    assert df.id.tolist() == ["001", "002"]
    assert df.title.tolist() == ["परीक्षण", "পরীক্ষা"]
    assert df.url.isna().all()
    with pytest.raises(SourceError, match="Missing research file"):
        read_csv(tmp_path / "missing.csv")


def test_tokenizers_keep_combining_marks_and_separate_numbers():
    assert indic_tokens("यह एक परीक्षण है।") == ["यह", "एक", "परीक्षण", "है"]
    assert indic_tokens("এটি একটি পরীক্ষা।") == ["এটি", "একটি", "পরীক্ষা"]
    assert default_tokens("यह एक परीक्षण है। এটি একটি পরীক্ষা।") == []
    assert legacy_tokens("परीक्षण") == ["पर", "क", "षण"]
    assert indic_tokens("2026 २०२६") == []
    assert indic_tokens("2026 २०२६", include_numbers=True) == ["2026", "२०२६"]
    assert default_tokens("Summary 2026") == ["summary", "2026"]
    assert indic_tokens("") == legacy_tokens("") == default_tokens("") == []


def test_mt5_saved_results_and_provenance():
    mt5 = load_mt5()
    held = mt5["results"].query("split == 'Held-out Test'")
    assert len(held) == 6 and held.n_examples.eq(300).all()
    b = held[held.model.eq("Config B (recovered)")].set_index("language")
    assert b.loc["Hindi", "rougel"] == .1287
    assert b.loc["Bengali", "rougel"] == .0588
    assert b.association_label.eq("REGENERATED_FROM_RECOVERED_CHECKPOINT").all()
    q = mt5["quality"].query("text == 'Config B (recovered)'").set_index("language")
    assert q.loc["Hindi", "share_with_repeated_trigram"] == .4100
    assert q.loc["Bengali", "share_with_repeated_trigram"] == .5833


def test_eight_figure_files_and_no_public_pdf():
    figures = figure_manifest()
    assert [f["number"] for f in figures] == list(range(1, 9))
    for row in figures:
        assert (ROOT / row["path"]).is_file()
    assert not list(ROOT.glob("How Well*.pdf"))
    assert not (APP / "docs" / "paper_extracted.txt").exists()
    assert not (APP / "assets" / "paper_title_page.png").exists()
