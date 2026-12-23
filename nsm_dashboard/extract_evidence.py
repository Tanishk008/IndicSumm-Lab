"""Extract saved evidence only. Never execute notebook cells or alter sources."""
from pathlib import Path
from html.parser import HTMLParser
import base64
import csv
import json

APP = Path(__file__).resolve().parent
ROOT = APP.parent


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self.row, self.value = [], [], None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag in ("th", "td"):
            self.value = ""

    def handle_data(self, data):
        if self.value is not None:
            self.value += data

    def handle_endtag(self, tag):
        if tag in ("th", "td") and self.value is not None:
            self.row.append(self.value.strip())
            self.value = None
        elif tag == "tr" and self.row:
            self.rows.append(self.row)


def main():
    notebook = next(ROOT.glob("MSE2*.ipynb"))
    nb = json.loads(notebook.read_text(encoding="utf-8"))
    provenance = {}
    specs = {"mt5_splits": (15, 0), "mt5_tuning": (22, 1),
             "mt5_results": (61, 0), "mt5_quality": (67, 0)}
    for name, (cell, table) in specs.items():
        htmls = ["".join(o["data"]["text/html"]) for o in nb["cells"][cell].get("outputs", [])
                 if "text/html" in o.get("data", {})]
        parser = TableParser()
        parser.feed(htmls[table])
        rows = [r[1:] for r in parser.rows]  # remove displayed DataFrame index
        with (APP / "derived_data" / f"{name}.csv").open("w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(rows)
        provenance[name] = {"source": notebook.name, "cell_index": cell,
                            "table_index": table, "precision": "as displayed in saved output"}
    for cell in (40, 69):
        output = "\n".join("".join(o.get("text", [])) for o in nb["cells"][cell].get("outputs", []))
        (APP / "derived_data" / f"mt5_examples_cell{cell}.txt").write_text(output, encoding="utf-8")
    for i, output in enumerate(nb["cells"][71].get("outputs", [])):
        data = output.get("data", {}).get("image/png")
        if data:
            (APP / "assets" / f"mt5_cell71_output{i}.png").write_bytes(base64.b64decode(data))
    (APP / "derived_data" / "notebook_provenance.json").write_text(json.dumps(provenance, indent=2))
    print("Saved notebook tables and illustrations extracted without execution.")


if __name__ == "__main__":
    main()
