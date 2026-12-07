"""Publishable static files built from the current manuscript and its PDF."""

import html
import json
import re
import shutil
import subprocess
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "output" / "pdf" / "the-theory-of-insurance.pdf"
DOCS = ROOT / "docs"
PDF_URL = "book/" + PDF.name
ROMAN = ("I", "II", "III", "IV", "V", "VI")


def pdf_info(*options):
    return subprocess.check_output(
        ["pdfinfo", *options, str(PDF)], text=True, encoding="utf-8", errors="replace"
    )


def build():
    structure = json.loads((ROOT / "Manuscript" / "structure.json").read_text(encoding="utf-8"))
    chapters = [chapter for part in structure["parts"] for chapter in part["chapters"]]
    pages = {
        int(chapter): int(page)
        for page, chapter in re.findall(r'^\s*(\d+)\s+\[.*?\]\s+"chapter\.(\d+)"\s*$',
                                        pdf_info("-dests"), re.M)
    }
    if set(pages) != {chapter["number"] for chapter in chapters}:
        raise SystemExit("Current PDF chapter destinations do not match the book structure.")
    page_count = int(re.search(r"^Pages:\s+(\d+)", pdf_info(), re.M).group(1))
    sources = [(ROOT / chapter["file"]).read_text(encoding="utf-8") for chapter in chapters]
    figure_count = sum(source.count(r"\begin{figure}") for source in sources)
    solution_count = sum(len(re.findall(r"^\\item\\label\{ex:", source, re.M)) for source in sources)

    def chapter_link(number):
        return f"{PDF_URL}#page={pages[number]}"

    parts = []
    for i, part in enumerate(structure["parts"]):
        open_attribute = " open" if i == 0 else ""
        part_text = html.escape(part["title"])
        part_html = [
            f'        <details class="part" id="part-{i + 1}"{open_attribute}>',
            f'          <summary><span class="part-part">Part {ROMAN[i]}</span>'
            f'<span class="part-name">{part_text}</span></summary>',
            '          <ol class="chapter-list">',
        ]
        for chapter in part["chapters"]:
            number = chapter["number"]
            title = html.escape(chapter["title"])
            part_html.append(f'            <li><a href="{chapter_link(number)}">'
                             f'<span class="chapter-number">{number:02d}</span>'
                             f'<strong>{title}</strong></a></li>')
        part_html += ["          </ol>", "        </details>"]
        parts.append("\n".join(part_html))
    template = Template((ROOT / "Website" / "index.html").read_text(encoding="utf-8"))
    index = template.substitute(
        chapter_count=len(chapters),
        figure_count=figure_count,
        solution_count=solution_count,
        page_count=page_count,
        parts="\n".join(parts),
        pooling_link=chapter_link(3),
        alm_link=chapter_link(14),
    )
    (DOCS / "book").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(PDF, DOCS / PDF_URL)
    (DOCS / "index.html").write_text(index, encoding="utf-8")
    print(f"Generated site with {len(chapters)} chapter links and the {page_count}-page PDF.")


if __name__ == "__main__":
    build()
