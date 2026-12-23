# Verification record

## Completed

- Python 3.11.9; isolated `nsm_dashboard/.venv` environment.
- Runtime imports and bytecode compilation successful.
- `pytest nsm_dashboard/tests -q`: **14 passed** (6.61 seconds on the recorded run).
- `python nsm_dashboard/validate.py`: **50 data-integrity checks passed**.
- SHA-256 verification: **81/81 original research files unchanged**.
- Real Streamlit server launched on **http://127.0.0.1:8501**.
- HTTP `/_stcore/health` returned **ok**.
- All five pages rendered through Streamlit AppTest with no app exceptions.
- AppTest covered overview-to-explorer navigation, Hindi/Bengali selection, ID search, empty search results, previous/next/random navigation, disagreement filtering, metric winner filtering and the genuine demonstration preset.
- Analytics rendered all four tabs and all charts, with Hindi, Bengali and combined filters and each win metric.
- Tokenization tests covered both Indic scripts, combining marks, digits, empty input and the distinction between mT5 and paper tokenizers.
- Methodology renders nine image elements (eight figures plus paper preview) and ten download controls (paper, eight figures and audit).
- All five pages render with socket connections blocked; no inference or external network access is needed by Python app code.
- Original figure contact sheet visually inspected; all eight paper figure identities agree with the paper's numbered figures.

## Browser and visual verification

Pending browser access. The in-app browser host is unavailable. Native Chrome/Safari access timed out, and a subsequent explicit retry reported “Computer Use permissions are not granted.” These are environment/tool access failures, not browser-test passes. AppTest is not a substitute for visual inspection.

No app screenshot or actual browser interaction is claimed until this section is updated with completed evidence.

## Research limitations

See `research_audit.md` for source conflicts and missing research artifacts. All required paper datasets are available; standalone mT5 exports/weights and original Gemma finish reasons are absent. mT5 saved notebook outputs remain usable. Independent human judgments and inference benchmarks are not available.
