"""Write the timed UTF-8 speech for Windows Notepad."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rows = json.loads((ROOT / "source/speech_7min.json").read_text(encoding="utf-8"))
assert len(rows) == 13 and sum(row["seconds"] for row in rows) == 420
assert all(sum(1024 <= ord(c) <= 1279 for c in row["speech"]) > 50 for row in rows)
lines = [
    "ОБРІЙ — ВІД ПОДІЇ ДО ДОКАЗУ",
    "Текст виступу приблизно на 7 хвилин · 13 слайдів",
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
(ROOT / "Speech_7min_UA.txt").write_text("\n".join(lines), encoding="utf-8-sig")
print("Speech written:", sum(len(r["speech"].split()) for r in rows), "words")
