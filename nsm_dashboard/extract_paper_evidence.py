"""Preserve original paper images, without rewriting or rasterizing the PDF."""
from pathlib import Path
import json
import os
import pymupdf

APP = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("INDICSUMM_RESEARCH_ROOT", APP.parent)).expanduser().resolve()
TITLES = ["Mean ROUGE F1 by model, metric and language", "Mean BERTScore precision, recall and F1",
          "Paired bootstrap: Qwen minus Gemma", "Per-article wins and metric disagreement",
          "Summary length distributions", "Mean length relative to reference",
          "Summary length histograms", "Original Qwen finish reasons"]
ORIGINALS = {3: "results/figure3_paired_bootstrap_differences.png", 4: "figure4_per_article_wins.png",
             5: "figure5_summary_length_boxplots.png", 7: "figure7_summary_length_histograms.png"}


def main():
    pdf_path = next(ROOT.glob("How Well Do Small Open-Weight*.pdf"))
    with pymupdf.open(pdf_path) as pdf:
        images = [(page.number+1, image) for page in pdf for image in page.get_image_info(xrefs=True)]
        if len(images) != 8:
            raise ValueError("Expected eight original embedded figures; inspect the PDF before extracting a different version.")
        manifest = []
        for number, (page, image) in enumerate(images, 1):
            if number in ORIGINALS and (ROOT / ORIGINALS[number]).exists():
                path = ORIGINALS[number]
                provenance = "Original repository PNG"
            else:
                extracted = pdf.extract_image(image["xref"])
                name = f"paper_figure_{number}.{extracted['ext']}"
                (APP / "assets" / name).write_bytes(extracted["image"])
                path = f"nsm_dashboard/assets/{name}"
                provenance = "Original embedded image extracted from PDF"
            manifest.append(dict(number=number, page=page, title=TITLES[number-1], path=path, provenance=provenance))
        pdf[0].get_pixmap(matrix=pymupdf.Matrix(1.3, 1.3)).save(APP / "assets" / "paper_title_page.png")
    (APP / "derived_data" / "paper_figures.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("Preserved eight original paper figures and first-page preview; original PDF untouched.")


if __name__ == "__main__":
    main()
