from pathlib import Path
import ast
import mimetypes
import pandas as pd
import streamlit as st
from components import heading, AUTHORS, INSTITUTION, note
from data_loader import ROOT, APP, paper_path, figure_manifest, FILES

TITLE = "How Well Do Small Open-Weight Language Models Summarise Hindi and Bengali News? An Exploratory Study of Gemma-3-Instruct-4B and Qwen3-4B-2507 Using XL-Sum References"


def render(data):
    heading("Methodology & Evidence", "Inspect the study design, original paper figures, and the sources behind the dashboard.", "Research record · Sources & limitations")
    with st.container(border=True):
        st.subheader(TITLE)
        st.write(AUTHORS)
        st.caption(INSTITUTION + ", Uttar Pradesh, India")
        st.caption("Paper contact: Deepinder Kaur · deepinder.kaur@kiet.edu. Mentor designation is not specified in the supplied paper.")
        a, b = st.columns([1, 2])
        pdf = paper_path()
        if pdf:
            a.download_button("Download research paper (PDF)", pdf.read_bytes(), pdf.name, "application/pdf", type="primary")
        else:
            st.warning("The original research paper PDF is not available at the configured research root.")
        b.link_button("View original GitHub repository ↗", "https://github.com/SuryankB/researchpaper")
    tabs = st.tabs(["Study design", "Original figure gallery", "Source provenance"])
    with tabs[0]:
        st.subheader("Research questions")
        st.write("Compare reference similarity across Hindi and Bengali; examine length and generation behaviour under a shared output budget; and identify when lexical and contextual metrics favour different models.")
        a, b = st.columns(2)
        with a:
            st.markdown("**Dataset and selection**")
            st.write("XL-Sum contains BBC articles paired with journalist-written lead summaries. The paper uses 200 articles sampled from each language's test split, with sampling seed 42. The same 400 article identities are used for both models. Each article has one reference and one saved output per model.")
        with b:
            st.markdown("**Local generation**")
            st.write("The recorded experiment ran through LM Studio on Windows with an NVIDIA RTX 3050 (4 GB VRAM) and 16 GB RAM. Temperature was 0.2 and the maximum output budget was 256 model tokens. These hardware details describe the original experiment; this dashboard only reads saved artifacts.")
        st.dataframe(pd.DataFrame([
            {"Model": "Gemma-3-Instruct-4B", "Format": "GGUF", "Quantization": "Q4_K_S", "File size (paper)": "2.21 GB", "Source in LM Studio": "lm-kit"},
            {"Model": "Qwen3-4B-2507", "Format": "GGUF", "Quantization": "Q4_K_M", "File size (paper)": "2.33 GB", "Source in LM Studio": "qwen3-4b-2507"},
        ]), hide_index=True, width="stretch")
        with st.expander("Prompt design and exact generation-script evidence"):
            st.write("Both scripts request 1–3 sentences in the article's language, supported facts only, preservation of names, numbers, events and attribution, and no heading or explanation. Their language labels and article wrappers differ; they share the task instructions but are not byte-identical prompts.")
            for file, target in [("03_generate_gemma.py", "make_prompt"), ("04_generate_qwen.py", "PROMPT_TEMPLATE")]:
                path = ROOT / file
                if path.exists():
                    source = path.read_text(encoding="utf-8")
                    tree = ast.parse(source)
                    for node in tree.body:
                        if (isinstance(node, ast.FunctionDef) and node.name == target) or (isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == target for t in node.targets)):
                            st.caption(file)
                            st.code(ast.get_source_segment(source, node), language="python")
            st.caption("Seed 42 is documented for sampling and bootstrap analysis. The saved generation scripts do not explicitly pass an inference seed.")
        st.subheader("How to interpret the metrics")
        terms = {
            "Abstractive summarization": "Creates new sentences that convey the article's main information, rather than only selecting existing sentences.",
            "ROUGE-1": "Measures unigram overlap with the reference; precision captures overlap relative to generated tokens, recall relative to reference tokens, and F1 balances them.",
            "ROUGE-2": "Measures two-token sequence overlap with the reference.",
            "ROUGE-L": "Uses the longest common subsequence to capture ordered overlap while allowing gaps.",
            "BERTScore": "Matches contextual token representations from bert-base-multilingual-cased (hi / bn), reporting precision, recall and F1. It measures reference similarity, not claim verification.",
            "Metric disagreement": "ROUGE-1 F1 and BERTScore F1 strictly favour different models for the same article. Ties in either metric are excluded from the denominator.",
            "Bootstrap confidence intervals": "Resample paired article-level score differences 10,000 times with seed 42 and take the 2.5th and 97.5th percentiles. Differences are Qwen minus Gemma. Paper comparisons are exploratory and unadjusted for multiple testing.",
        }
        for title, definition in terms.items():
            with st.expander(title):
                st.write(definition)
        st.caption("Paper ROUGE: NFC normalization, lowercase, letters + marks + numbers retained, no stemming. Paper lengths: NFC normalization and whitespace splitting. The mT5 scorer uses letters + marks only.")
        st.subheader("Limitations and next steps")
        st.write("This is a two-language, single-sample, single-generation study with 400 articles. Different tokenizers and quantization schemes complicate comparisons under a fixed 256-token budget. A single reference cannot represent every valid summary. Original Gemma finish reasons and systematic inference benchmarks are missing.")
        note("No independent human evaluation was conducted. Repository factuality and coverage sheets are preliminary AI-assisted screening, not validated human judgments or ground truth. ROUGE and BERTScore do not establish factual accuracy.")
        st.write("Future work: larger and repeated samples, varied output budgets and prompts, systematic generation diagnostics, and independent human assessment of factual consistency, coverage and readability.")
        with st.expander("View the paper's first page"):
            preview = APP / "assets" / "paper_title_page.png"
            if preview.exists():
                st.image(str(preview), width="stretch")
            st.caption("Preserved first-page preview. Download the PDF above to read all 12 pages.")
    with tabs[1]:
        st.subheader("Eight original paper figures")
        st.caption("Original repository PNGs are preferred where they match the paper. Remaining figures are preserved embedded images extracted from the original PDF; no charts are redrawn here.")
        figures = figure_manifest()
        for f in figures:
            # Extracted assets stay with app; repository PNGs follow configurable root.
            path = APP / Path(f["path"]).relative_to("nsm_dashboard") if f["path"].startswith("nsm_dashboard/") else ROOT / f["path"]
            with st.expander(f'Figure {f["number"]} · {f["title"]}', expanded=f["number"] == 1):
                if path.exists():
                    st.image(str(path), width="stretch")
                    st.caption(f'{f["provenance"]} · Paper page {f["page"]} · {f["path"]}')
                    st.download_button(f'Download figure {f["number"]}', path.read_bytes(), path.name, mimetypes.guess_type(path.name)[0] or "application/octet-stream", key=f'figure_download_{f["number"]}')
                else:
                    st.warning(f"Original figure unavailable: {path.name}")
        if not figures:
            st.warning("The extracted figure manifest is unavailable.")
    with tabs[2]:
        st.subheader("Source integrity")
        st.success(f"{len(data.checks)} data-integrity checks passed for the loaded research artifacts.")
        st.dataframe(pd.DataFrame(data.checks), hide_index=True, width="stretch")
        st.subheader("Primary source files")
        st.dataframe(pd.DataFrame([{"Use": name, "Original source": file} for name, file in FILES.items()]), hide_index=True, width="stretch")
        with st.expander("Audit notes and source conflicts", expanded=True):
            st.markdown((APP / "docs" / "research_audit.md").read_text(encoding="utf-8"))
        st.download_button("Download research audit", (APP / "docs" / "research_audit.md").read_bytes(), "IndicSumm_research_audit.md", "text/markdown")
        st.caption("Source CSVs are never modified. New notebook table extracts, figures and validation reports reside in nsm_dashboard/. No research scripts, training loops, scoring models or inference endpoints run as part of this app.")
