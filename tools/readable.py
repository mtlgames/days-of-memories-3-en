"""Plain reading copies of the script: work/read/<game>/EVnnn.txt, one `speaker: Japanese` line per text (+ English once
there is any), for synopsis work and for looking a scene up.

    python -X utf8 tools/readable.py
"""
from pathlib import Path

import batches

OUT = Path(__file__).resolve().parents[1] / "work" / "read"

for path, doc in batches.docs():
    if path.parent.name == "arm9":
        continue
    out = OUT / path.parent.name / f"{path.stem}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for e in doc["entries"]:
        rows.append(f"{e['id'][-4:]} {batches.speaker(e)}: {batches.src(e)}")
        if e["en"]:
            rows.append(f"      {e['en']}")
    out.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
