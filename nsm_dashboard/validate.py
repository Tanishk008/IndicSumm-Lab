"""Read-only source validation. Only the report under docs/ is written."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import pandas as pd
from data_loader import APP, ROOT, load_research, load_mt5, source_fingerprint, figure_manifest


def validate():
    data = load_research(fingerprint=source_fingerprint())
    manifest = json.loads((APP / "docs" / "source_manifest.json").read_text())
    changed, missing = [], []
    for file, expected in manifest.items():
        path = ROOT / file
        if not path.exists():
            missing.append(file)
        elif hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            changed.append(file)
    mt5 = load_mt5()
    test = mt5["results"].query("split == 'Held-out Test'")
    report = {
        "validated_at_utc": datetime.now(timezone.utc).isoformat(),
        "research_root": str(ROOT),
        "checks": data.checks,
        "warnings": data.warnings,
        "original_files": {"total": len(manifest), "unchanged": len(manifest)-len(changed)-len(missing), "changed": changed, "missing": missing},
        "paper_articles": len(data.articles),
        "summary_count": int(data.articles[["gemma_summary", "qwen_summary"]].notna().sum().sum()),
        "word_count_means": data.articles.groupby("language")[["reference_words", "gemma_words", "qwen_words"]].mean().to_dict(orient="index"),
        "qwen_length_finishes": int(data.articles.finish_reason.eq("length").sum()),
        "mt5_held_out_rows": test.to_dict(orient="records"),
        "paper_figures": len(figure_manifest()),
    }
    report["passed"] = not changed and not missing and len(test) == 6 and test.n_examples.eq(300).all() and len(figure_manifest()) == 8
    report["passed"] = bool(report["passed"])
    return report


if __name__ == "__main__":
    report = validate()
    out = APP / "docs" / "validation_results.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{'PASS' if report['passed'] else 'FAIL'}: {len(report['checks'])} data checks; {report['original_files']['unchanged']}/{report['original_files']['total']} original files unchanged; 8 paper figures.")
    print(f"Report: {out}")
    raise SystemExit(0 if report["passed"] else 1)
