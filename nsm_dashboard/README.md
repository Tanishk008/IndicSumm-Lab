# IndicSumm Lab

**Multilingual NLP Research & Evaluation Platform**

A local Streamlit application presenting the team's Hindi/Bengali summarization research. The core application uses saved experimental evidence and works without model weights, GPU, LM Studio, API keys, or Internet access after installation.

## Start the installed application

From the research workspace:

```bash
cd /path/to/researchpaper
nsm_dashboard/.venv/bin/python nsm_dashboard/run.py
```

Open **http://127.0.0.1:8501** (also http://localhost:8501). Leave the terminal running. Press Ctrl+C to stop it. `run.py` sets the working directory automatically and binds to `127.0.0.1:8501`.

## Deploy on Streamlit Community Cloud

- **Repository:** GitHub repository containing this workspace
- **Main file path:** `nsm_dashboard/app.py`
- **Python version:** `3.11`
- **Dependencies:** `requirements.txt` (at repository root; identical to `nsm_dashboard/requirements.txt`)
- **Runtime requirements:** None beyond `requirements.txt` — no GPU, LM Studio, external APIs, or secrets are needed. All relative paths resolve from the repository root automatically.

## Install on another machine

Python 3.11 or newer is recommended. Keep `nsm_dashboard/` beside the original `results/` folder, notebook, PDF and root-level statistical CSVs/figures.

```bash
cd /path/to/researchpaper
python3 -m venv nsm_dashboard/.venv
nsm_dashboard/.venv/bin/python -m pip install -r nsm_dashboard/requirements.txt
nsm_dashboard/.venv/bin/python nsm_dashboard/run.py
```

Windows PowerShell:

```powershell
py -3.11 -m venv nsm_dashboard/.venv
nsm_dashboard/.venv/Scripts/python.exe -m pip install -r nsm_dashboard/requirements.txt
nsm_dashboard/.venv/Scripts/python.exe nsm_dashboard/run.py
```

If the research repository is elsewhere, set `INDICSUMM_RESEARCH_ROOT` to its absolute directory before launching. No datasets are copied. Notebook extracts and PDF image extracts ship with the application.

```bash
INDICSUMM_RESEARCH_ROOT="/path/to/researchpaper" nsm_dashboard/.venv/bin/python nsm_dashboard/run.py
```

If port 8501 is occupied, use `nsm_dashboard/.venv/bin/python nsm_dashboard/run.py --server.port=8502` and open the corresponding URL.

## Five pages

1. **Research Overview**: verified study counts, model comparison, six evidence-backed findings and research workflow.
2. **Summary Explorer**: 400 real articles, Hindi/Bengali selectors, title/ID search, searchable selection, previous/next/random navigation, disagreement and metric-winner filters, complete original/reference/model text, six core metrics, additional ROUGE precision/recall and original Qwen finish reasons. The demonstration button opens the genuine Hindi swimming-record disagreement example.
3. **Research Analytics**: four tabs covering means/SD/counts, wins/ties and paired bootstrap intervals, whitespace word-count distributions and ratios, and original Qwen finish reasons. All charts support hovers and legend interaction.
4. **mT5 Fine-Tuning Lab**: separate historical tuning and recovered held-out results, sample distributions, repetition diagnostics, genuine saved examples and an interactive three-way Unicode tokenization demonstration.
5. **Methodology & Evidence**: full paper identity, methods, prompt source excerpts, limitations, all eight original chart figures, provenance and validation checks (full unpublished manuscript PDF and page previews are restricted pending publication).

## Research integrity

- Original sources are never written by the application. The loader validates unique `(language, id)` pairs and one-to-one joins. IDs stay strings; UTF-8 and UTF-8-SIG are supported.
- All original summaries are reconciled with generation checkpoints. Metrics are reconciled with their original evaluations and aggregate CSVs. Word counts come from `consistent_word_counts_per_example.csv`.
- Ties are excluded from disagreement; bootstrap direction remains Qwen minus Gemma. Length ratios divide language-level means.
- mT5 and paper experiments remain separate. No research scripts or notebook cells are executed, no scores are invented, and no models are loaded.
- Preliminary AI-assisted factuality screening is not treated as human ground truth.

See [source map and audit](docs/research_audit.md), [machine-readable integrity results](docs/validation_results.json), and [three-minute demonstration](docs/faculty_demo.md).

## Validation and tests

```bash
nsm_dashboard/.venv/bin/python -m pip install -r nsm_dashboard/requirements-dev.txt
nsm_dashboard/.venv/bin/python nsm_dashboard/validate.py
nsm_dashboard/.venv/bin/python -m pytest nsm_dashboard/tests -q
```

The integrity validator hashes original files and writes only `docs/validation_results.json`. The original hash manifest describes this supplied workspace; a different checkout may legitimately differ and should be audited separately. Tests include all five page renders, explorer interactions, all analytics filters, Unicode tokenization, source join failures, figure/PDF access and app renders with network connections blocked.

Notebook evidence extraction can be repeated without execution:

```bash
nsm_dashboard/.venv/bin/python nsm_dashboard/extract_evidence.py
```

To preserve paper figures again (requires the development-only PyMuPDF dependency), run `nsm_dashboard/.venv/bin/python nsm_dashboard/extract_paper_evidence.py`. It copies embedded image bytes and renders a first-page preview; it does not modify the PDF.

See [verification record](docs/test_results.md) for the distinction between automated tests and actual browser inspection.

## Source requirements and limitations

All requested paper CSVs, article text, references and original outputs are present. The eight paper figures are either matching original PNGs or unchanged embedded images extracted from the PDF.

- Standalone mT5 prediction exports and model weights are not present locally. The app uses the notebook's saved four-decimal result tables, examples and figures. It does not imply more precision or checkpoint identity than those outputs establish.
- The historical Config B checkpoint was lost; its recovered replacement is separately trained. Baseline/original checkpoint associations remain unresolved in the saved provenance table.
- Original Gemma finish reasons are unavailable. The separate rerun is excluded from the paper's finish-reason comparison.
- The paper does not explicitly designate a mentor. The dashboard lists all six authors and the verified contact, Deepinder Kaur, without inventing a role.
- The paper's Hindi denominator typo is documented; CSV-supported 61/198 is used. Prompt wrappers differ between original generation scripts despite shared task instructions.
- No independent human evaluation, inference timing, throughput, cost or memory benchmark is claimed.
- Live generation is optional and is not required or invoked by the dashboard. New inference is not part of the implemented MVP.

## Structure

```text
nsm_dashboard/
  app.py                 Main app and five-section navigation
  data_loader.py         Cached read-only loading and validation
  analytics.py           Display calculations and tokenizers
  components.py          Shared styling and chart presentation
  views/                 Five application pages
  derived_data/          Small notebook tables and figure provenance
  assets/                Extracted original figures and notebook plots
  docs/                  Audit, validation, test record, demo script
  tests/                 Integrity and interaction tests
  .streamlit/config.toml Local theme, disabled telemetry, loopback server
  run.py                 Portable launcher
```

Implementation references: [Streamlit Plotly charts](https://docs.streamlit.io/develop/api-reference/charts/st.plotly_chart) and [Streamlit AppTest](https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest).
