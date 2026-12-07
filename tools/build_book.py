"""Compile the manuscript without enabling automatic package installation.

Run from any directory with Python. Compilation diagnostics are separate from
the editorial and mathematical reviews recorded in Research/.
"""

from pathlib import Path
import json
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "tmp" / "latex" / "book"
OUTPUT = ROOT / "output" / "pdf"
BUILD.mkdir(parents=True, exist_ok=True)
OUTPUT.mkdir(parents=True, exist_ok=True)
executable = shutil.which("pdflatex")
if not executable:
    raise SystemExit("pdflatex is required to build the LaTeX source.")
version = subprocess.check_output([executable, "--version"], encoding="utf-8", errors="replace")
installer_options = ["--disable-installer"] if "MiKTeX" in version else []

for pass_number in range(1, 4):
    result = subprocess.run(
        [executable, *installer_options, "-interaction=nonstopmode",
         "-halt-on-error", f"-output-directory={BUILD}", "Manuscript/book.tex"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    (BUILD / f"pass-{pass_number}.txt").write_text(result.stdout + result.stderr, encoding="utf-8")
    if result.returncode:
        print((result.stdout + result.stderr)[-6500:])
        raise SystemExit(f"LaTeX pass {pass_number} failed; see {BUILD}.")
    log = (BUILD / "book.log").read_text(encoding="utf-8", errors="replace")
    if pass_number >= 2 and not any(message in log for message in [
        "Rerun to get cross-references right", "Rerun to get outlines right",
        "Label(s) may have changed",
    ]):
        break

issues = {
    "undefined_references": re.findall(r"(?:LaTeX|Package natbib) Warning: (?:Reference|Citation).*?undefined.*", log),
    "overfull_boxes_pt": [float(v) for v in re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)", log)],
    "multiply_defined_labels": "multiply defined" in log,
}
destination = OUTPUT / "the-theory-of-insurance.pdf"
shutil.copy2(BUILD / "book.pdf", destination)
issues["output"] = str(destination)
issues["latex_passes"] = pass_number
issues["scope"] = "Compilation diagnostics for the current manuscript; editorial completion is assessed separately."
(ROOT / "Research" / "build-report.json").write_text(json.dumps(issues, indent=2), encoding="utf-8")
print(json.dumps(issues, indent=2))
if issues["undefined_references"] or issues["multiply_defined_labels"]:
    raise SystemExit("Unresolved manuscript references remain.")
