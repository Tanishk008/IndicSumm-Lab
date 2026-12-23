# Implementation and verification plan

1. Inventory and hash every original artifact. Inspect paper, notebook source and saved outputs, generation/evaluation scripts, CSV schemas and figure provenance. Record inconsistencies before choosing sources.
2. Build read-only validated CSV loading; reconcile every keyed join, original summary, metric aggregate, word count, disagreement denominator and finish reason. Extract small notebook tables and original PDF figures without executing notebook code.
3. Implement five Streamlit pages with shared components and consistent Plotly styling. Keep the 400-article paper study and 600-example mT5 experiment separate.
4. Test scientific integrity, malformed/missing data handling, tokenizer behavior, all page renders and explorer interactions. Launch the server and inspect real browser interactions and screenshots.
5. Fix issues, verify original hashes, record test results and limitations, and supply a launcher, installation instructions and three-minute demonstration script.

No model inference, retraining, checkpoint modification or recomputation of model evaluation is required.
