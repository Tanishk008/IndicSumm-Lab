# Research audit and source map

All original files are read-only. `source_manifest.json` records their pre-development SHA-256 hashes. Application code and extracted evidence live exclusively in `nsm_dashboard/`.

## Paper experiment (400 articles)

| Component | Authoritative source | Schema / usage |
|---|---|---|
| Article identity, title, URL, article, reference | `results/xlsum_sample_200_per_language.csv` | 400 rows; language + string id is the key; article, human_summary, title, url |
| Gemma saved output | `results/gemma_generations_checkpoint.csv` | Original 400 records; leading blank line is ignored by CSV parser; status/error retained for validation |
| Qwen saved output and finish reason | `results/qwen_generations_checkpoint.csv` | 400 rows; qwen_summary, finish_reason; original Gemma text also present |
| Explorer and metric charts | `results/gemma_qwen_comparison_per_example.csv` | 400 paired rows; 6 metrics per model; reconcile summaries against checkpoints |
| Precision/recall detail and cross-check | `results/{gemma,qwen}_evaluation_per_example.csv` | ROUGE precision/recall/F1 plus BERTScore P/R/F1 |
| Aggregate means and SD | `results/gemma_qwen_comparison_by_language.csv` | 4 language/model rows; reconcile mean, sample SD and n with per-example values |
| Length charts | `results/consistent_word_counts_per_example.csv` | reference_words, gemma_words, qwen_words; NFC + whitespace splitting |
| Paired bootstrap | `figure3_bootstrap_results.csv` | 12 rows, n, mean_difference, ci_lower, ci_upper, excludes_zero; Qwen minus Gemma; 10,000 resamples, seed 42 |
| Disagreements | `figure4_metric_disagreements.csv` | Hindi 61/198; Bengali 53/197; ties excluded |
| Metric wins and ties | `figure4_win_counts.csv` | 8 language/metric rows; exact comparisons, no tolerance-based tie redefinition |
| Methodology, identity, original figures | supplied research PDF | 12 pages, 8 figures, 6 named authors |

Full test datasets are present (Hindi 8,847; Bengali 1,012; combined 9,859) and are not copied or loaded by the dashboard. Sampling script selects 200 per language with seed 42. Generation scripts use local LM Studio, temperature 0.2, max_tokens 256. Evaluation scripts use NFC letters+marks+numbers ROUGE without stemming and multilingual BERTScore. No research scripts are executed.

## mT5 experiment (separate)

Source: `MSE2_Research_Notebook_REPAIRED_v3 (1).ipynb`. Cell indexes below are zero-based JSON cell positions, not historical execution counts.

- Cell 15 saved table: training 500+500; validation 100+100; test 300+300.
- Cell 22 saved historical tuning table: finite FP32/512-token runs A-1 through D-1. Selection uses validation loss; legacy ROUGE columns excluded.
- Cell 61 saved recomputation table: all three models, both languages, both splits, provenance associations. Use held-out rows. Saved table precision is four decimals; raw prediction CSV exports and local weights are absent.
- Cell 67: held-out repetition and output diagnostics, including repeated trigrams.
- Cells 40 and 69: genuine printed reference/prediction examples, available without raw prediction files.
- Cell 30: exact Indic letters+marks tokenizer and legacy regex. Default tokenizer uses ROUGE's unstemmmed ASCII behavior.
- Cell 71: 17 saved plots can be preserved as supplementary notebook figures.

## Conflicts and limitations

1. Paper discussion page 10 says Hindi 61/197; page 8 and CSV support **61/198**, used by UI.
2. Length ratios in Table 3 are **ratio of language-level means**, not mean per-article ratios. Old token/length columns are not used.
3. Original Gemma finish reasons are unavailable. `gemma_generations_with_finish_reason.csv` is a separate rerun and must not be substituted.
4. Historical Config B weights are lost/unresolved. Recovered Config B is separately trained; historical validation loss 4.281831 is not attributed to it. Recovered loss 3.8521 is user-reported/unverified in the notebook and excluded.
5. Baseline/original mT5 associations are UNRESOLVED in cell 61; Config B is labelled REGENERATED_FROM_RECOVERED_CHECKPOINT. Later reproduction cell 76 contains progress output but no conclusive saved match table. Preserve these limits.
6. The paper lists Deepinder Kaur as a coauthor and supplies her contact email, but does not explicitly designate a mentor. UI displays the full byline and contact, and states that mentor designation is not specified instead of inventing a role.
7. Preliminary AI-assisted factuality sheets (100 samples) are not independent human annotations. They are excluded from core outcome claims.
8. Alternative bootstrap/legacy evaluation and preliminary figures are preserved but not mixed into the paper's chosen figure-3 statistics.
9. Paper describes a shared task prompt; actual Gemma/Qwen scripts differ in language rendering and article/summary wrapper text. UI documents equivalent task instructions, not byte-identical prompts. Seed 42 is the sampling/bootstrap seed; the generation requests do not explicitly set an inference seed.

## Figures

Prefer matching originals: paper figure 3 = `results/figure3_paired_bootstrap_differences.png`; figure 4 = `figure4_per_article_wins.png`; figure 5 = `figure5_summary_length_boxplots.png`; figure 7 = `figure7_summary_length_histograms.png`. Figures 1, 2, 6 and 8 are extracted from the PDF. Other repository PNGs are preliminary or separate plots and are not relabelled as paper figures.

## Absent artifacts

Standalone mT5 per-example prediction exports and weights are absent locally; the notebook's saved tables, examples and images remain usable. No original Gemma finish reasons, validated human ratings, inference timing, throughput, cost or memory benchmarks are available. All required paper CSVs and the demonstration article are expected to be checked by the validator.
