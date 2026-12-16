"""Write the timed speech as TXT, Markdown and Word."""
import json
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm

ROOT = Path(__file__).resolve().parents[1]
rows = json.loads((ROOT / "source/speech_12slides.json").read_text(encoding="utf-8"))
assert len(rows) == 12 and sum(row["seconds"] for row in rows) == 375
assert all(sum(1024 <= ord(c) <= 1279 for c in row["speech"]) > 50 for row in rows)
lines = [
    "ОБРІЙ — ВІД ПОДІЇ ДО ДОКАЗУ",
    "Текст виступу приблизно на 6–7 хвилин · 12 слайдів",
    "Часові позначки — орієнтир. Перед виступом прочитайте текст уголос із таймером.",
    "Числа на слайдах можна показувати курсором; між слайдами робіть коротку паузу.",
    "",
]
start = 0
for i, row in enumerate(rows, 1):
    end = start + row["seconds"]
    stamp = lambda n: f"{n // 60}:{n % 60:02}"
    lines += [f"СЛАЙД {i}. {row['title']} [{stamp(start)}–{stamp(end)}]", row["speech"], ""]
    start = end
(ROOT / "Speech_7min_UA.txt").write_bytes(("\r\n".join(lines)).encode("utf-8-sig"))

md = ["# Обрій — від події до доказу", "", "**Виступ приблизно на 6–7 хвилин · 12 слайдів**", "",
      lines[2], "", lines[3], ""]
doc = Document()
section = doc.sections[0]
section.top_margin = section.bottom_margin = Cm(2)
section.left_margin = section.right_margin = Cm(2.2)
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(12)
normal.paragraph_format.line_spacing = 1.2
normal.paragraph_format.space_after = Pt(8)
doc.add_heading("Обрій — від події до доказу", 0)
doc.add_paragraph("Виступ приблизно на 6–7 хвилин · 12 слайдів", "Subtitle")
doc.add_paragraph(lines[2])
doc.add_paragraph(lines[3])
start = 0
for i, row in enumerate(rows, 1):
    end = start + row["seconds"]
    heading = f"Слайд {i}. {row['title']}"
    timing = f"{stamp(start)}–{stamp(end)} · {row['seconds']} с"
    md += [f"## {heading}", "", f"**{timing}**", ""]
    doc.add_heading(heading, 1)
    doc.add_paragraph(timing, "Subtitle")
    sentences = re.split(r"(?<=[.!?])\s+", row["speech"])
    # Short paragraphs make the speech easier to follow while presenting.
    for offset in range(0, len(sentences), 3):
        paragraph = " ".join(sentences[offset:offset + 3])
        md += [paragraph, ""]
        doc.add_paragraph(paragraph)
    start = end
(ROOT / "Speech_7min_UA.md").write_text("\n".join(md), encoding="utf-8")
word_path = ROOT / "Speech_7min_UA.docx"
try:
    doc.save(word_path)
except PermissionError:
    word_path = ROOT / "Speech_7min_UA_explained.docx"
    doc.save(word_path)
print("Word:", word_path.name)
print("Speech written:", sum(len(r["speech"].split()) for r in rows), "words")
