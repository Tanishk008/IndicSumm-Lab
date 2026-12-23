# Three-minute faculty demonstration

Before starting: open http://127.0.0.1:8501, keep the terminal running, use a desktop browser at normal zoom, and begin on Research Overview. No Internet or model server is required.

## 0:00–0:30 · The research question

“IndicSumm Lab presents our multilingual news summarization research. The paper compares two small open-weight models on 200 Hindi and 200 Bengali XL-Sum articles. These are the 800 original saved summaries, generated with a 256-token output budget. The dashboard lets us inspect the evidence behind aggregate results.”

Point to the KPIs and compare the model bars. “Qwen has modestly higher mean ROUGE in both languages. Hindi BERTScore F1 is nearly tied; Bengali favours Qwen. These metrics compare with references and do not prove factual accuracy.”

## 0:30–1:20 · Explore a genuine disagreement

Click **Explore Research Summaries**, then **Open disagreement example**.

“This is an actual Hindi article from our test sample. The first card is the journalist-written reference, followed by the original Gemma and Qwen outputs. The word counts use the same whitespace rule for all three.”

Expand the source article and point to **Metric Disagreement Detected** and the comparison table. “Lexical overlap and contextual similarity can prefer different summaries for the same article. We exclude ties when counting disagreements.”

Switch language to Bengali, then show **Next** or **Random article**. “All 400 articles can be searched and explored without generating anything live.”

## 1:20–1:55 · Evidence and generation conditions

Open **Research Analytics → Disagreement & statistics**. “Disagreement is 61 of 198 eligible Hindi articles and 53 of 197 Bengali articles. The saved bootstrap intervals preserve Qwen minus Gemma. Hollow points cross zero; these comparisons are exploratory and unadjusted for multiple testing.”

Open **Generation analysis**. “375 of 400 original Qwen outputs reached the token limit. That alone does not prove an incomplete summary. Original Gemma finish reasons were not recorded.”

## 1:55–2:35 · Earlier fine-tuning research

Open **mT5 Fine-Tuning Lab**. “This is a separate experiment: 1,000 training, 200 validation and 600 held-out test samples. Historical Config B had the lowest validation loss. Its checkpoint was lost, so the recovered checkpoint is explicitly labelled as separately trained.”

Point to held-out ROUGE-L. “Recovered Config B improves lexical overlap, but repeated trigrams occur in 41.0% of Hindi and 58.3% of Bengali outputs.”

Open **Unicode tokenization lab**. “The default tokenizer removes Indic text; the legacy regex splits words at combining marks. Our mT5 tokenizer preserves letters and marks. The paper's separate tokenizer also retains numbers.”

## 2:35–3:00 · Traceability and limitations

Open **Methodology & Evidence → Original figure gallery**. Expand a figure and point to the PDF download.

“The original paper, figures and source-file checks are available here. We preserve saved results rather than rerunning expensive experiments. The research establishes reference-similarity patterns and generation behaviour; independent human factuality evaluation remains future work.”

If asked about a mentor: the supplied paper names six authors and gives Deepinder Kaur's contact, but does not explicitly identify a mentor; the dashboard does not infer that role.
