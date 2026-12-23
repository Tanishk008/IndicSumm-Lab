from pathlib import Path
import json
import socket
import pytest
from streamlit.testing.v1 import AppTest
from data_loader import APP, DEMO_ID, METRICS


def app():
    return AppTest.from_file(str(APP / "app.py"), default_timeout=30).run()


def no_errors(at):
    assert not at.exception, [e.message for e in at.exception]
    assert not at.error, [e.value for e in at.error]


def button(at, label):
    return next(b for b in at.button if b.label == label)


def test_five_pages_render_without_network(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Dashboard attempted a network connection")
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    at = app()
    no_errors(at)
    assert at.radio(key="navigation").options == ["Research Overview", "Summary Explorer", "Research Analytics", "mT5 Fine-Tuning Lab", "Methodology & Evidence"]
    for page in at.radio(key="navigation").options:
        at.radio(key="navigation").set_value(page).run()
        no_errors(at)


def test_explorer_navigation_search_and_filters():
    at = app()
    button(at, "Explore Research Summaries →").click().run()
    no_errors(at)
    assert at.radio(key="navigation").value == "Summary Explorer"
    assert at.selectbox(key="article_id").value == DEMO_ID
    first = at.selectbox(key="article_id").value
    button(at, "Next →").click().run()
    assert at.selectbox(key="article_id").value != first
    button(at, "← Previous").click().run()
    assert at.selectbox(key="article_id").value == first
    button(at, "Random article").click().run()
    assert at.selectbox(key="article_id").value != first
    at.selectbox(key="explorer_language").set_value("Bengali").run()
    no_errors(at)
    assert len(at.selectbox(key="article_id").options) == 200
    at.selectbox(key="explorer_scope").set_value("Metric disagreement").run()
    assert len(at.selectbox(key="article_id").options) == 53
    at.text_input(key="explorer_search").set_value("no-match-zzzz").run()
    no_errors(at)
    assert any("No articles match" in x.value for x in at.info)
    button(at, "Open disagreement example").click().run()
    assert at.selectbox(key="article_id").value == DEMO_ID
    assert at.selectbox(key="explorer_language").value == "Hindi"
    assert len(at.selectbox(key="article_id").options) == 61
    at.text_input(key="explorer_search").set_value(DEMO_ID).run()
    assert len(at.selectbox(key="article_id").options) == 1
    button(at, "Next →").click().run()
    assert at.selectbox(key="article_id").value == DEMO_ID
    at.text_input(key="explorer_search").set_value("").run()
    at.selectbox(key="explorer_winner").set_value("Qwen3").run()
    no_errors(at)
    assert len(at.selectbox(key="article_id").options) < 61


def test_analytics_filters_and_all_tabs():
    at = app()
    at.radio(key="navigation").set_value("Research Analytics").run()
    assert [tab.label for tab in at.tabs] == ["Model performance", "Disagreement & statistics", "Summary length", "Generation analysis"]
    for lang in ["Hindi", "Bengali", "Both languages"]:
        at.selectbox(key="analytics_language").set_value(lang).run()
        no_errors(at)
        assert len(at.get("plotly_chart")) >= 11
    for metric in METRICS:
        at.selectbox(key="win_metric").set_value(metric).run()
        no_errors(at)


def test_tokenizer_and_methodology_downloads():
    at = app()
    at.radio(key="navigation").set_value("mT5 Fine-Tuning Lab").run()
    at.text_area(key="tokenizer_input").set_value("এটি একটি পরীক্ষা। 2026").run()
    no_errors(at)
    assert "পরীক্ষা" in json.loads(at.json[2].value)
    at.text_area(key="tokenizer_input").set_value("").run()
    no_errors(at)
    at.radio(key="navigation").set_value("Methodology & Evidence").run()
    no_errors(at)
    assert any("unpublished" in x.value.lower() for x in at.info)
    assert len(at.get("download_button")) == 9  # eight figures, audit (no PDF)
    assert len(at.get("image")) == 8  # eight figures only (no paper page preview)
