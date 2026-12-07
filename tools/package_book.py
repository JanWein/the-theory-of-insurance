"""Package the complete source and verify an isolated rebuild before delivery.

Uses Python's standard library, pdfLaTeX, and Poppler's pdftotext/pdfinfo.
Downloaded research papers, temporary files, and earlier reading copies are
excluded. The final archive contains only project-owned manuscript material.
"""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / 'output/pdf/the-theory-of-insurance.pdf'
ARCHIVE = ROOT / 'output/the-theory-of-insurance-source.zip'
MANIFEST = ROOT / 'Research/release-manifest.json'
DIRECTORIES = ['Manuscript', 'Chapters', 'Appendices', 'Figures', 'Outlines',
               'Research', 'tools', 'book-memory-bank', 'Website']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def payload():
    paths = [ROOT / 'README.md', ROOT / '.gitignore', ROOT / '.gitattributes', PDF]
    cover = PDF.with_name('the-theory-of-insurance-front-cover.pdf')
    if cover.is_file():
        paths.append(cover)
    for folder in DIRECTORIES:
        for path in (ROOT / folder).rglob('*'):
            if not path.is_file() or '__pycache__' in path.parts:
                continue
            if path == MANIFEST:
                continue
            if path.suffix in {'.tex', '.py', '.json', '.md', '.html'} or (
                folder == 'Figures' and path.suffix == '.pdf'
            ):
                paths.append(path)
    docs = ROOT / 'docs'
    if docs.is_dir():
        paths.append(docs / '.nojekyll')
        paths.extend(p for p in (docs / 'assets').rglob('*') if p.is_file())
    return sorted(set(paths), key=lambda p: p.relative_to(ROOT).as_posix())


def archive(paths, destination):
    with zipfile.ZipFile(destination, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for path in paths:
            z.write(path, path.relative_to(ROOT).as_posix())


def run(command, cwd):
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True,
                            encoding='utf-8', errors='replace', check=True)
    return result.stdout


def main():
    if not PDF.exists():
        raise SystemExit('Build the final PDF first.')
    review = json.loads((ROOT / 'Research/final-layout-review.json').read_text(encoding='utf-8'))
    if review['pdf_sha256'] != sha(PDF) or not review['all_pages_reviewed']:
        raise SystemExit('The final PDF must have matching completed visual-review evidence.')
    paths = payload()
    staging = ROOT / 'tmp/release-check'
    staging.mkdir(parents=True, exist_ok=True)
    check_root = Path(tempfile.mkdtemp(prefix='source-', dir=staging))
    staged_zip = check_root / 'payload.zip'
    archive(paths, staged_zip)
    extracted = check_root / 'extracted'
    extracted.mkdir()
    with zipfile.ZipFile(staged_zip) as z:
        assert z.testzip() is None
        for name in z.namelist():
            target = (extracted / name).resolve()
            assert target.is_relative_to(extracted.resolve()), name
        z.extractall(extracted)
    print('Rebuilding from the extracted source package...', flush=True)
    build_output = run([sys.executable, 'tools/build_book.py'], extracted)
    (check_root / 'rebuild.log').write_text(build_output, encoding='utf-8')
    for script in ['audit_manuscript.py', 'audit_completion_structure.py']:
        result = run([sys.executable, 'tools/' + script], extracted)
        (check_root / (script + '.log')).write_text(result, encoding='utf-8')
    rebuilt = extracted / PDF.relative_to(ROOT)
    texts = []
    pages = []
    for label, path in [('original', PDF), ('rebuilt', rebuilt)]:
        text_path = check_root / (label + '.txt')
        run(['pdftotext', '-layout', str(path), str(text_path)], ROOT)
        texts.append(text_path.read_bytes())
        info = run(['pdfinfo', str(path)], ROOT)
        pages.append(int(re.search(r'^Pages:\s+(\d+)', info, re.M).group(1)))
    assert texts[0] == texts[1], 'Rebuilt page text differs.'
    assert pages[0] == pages[1] == review['pages']
    build = json.loads((extracted / 'Research/build-report.json').read_text(encoding='utf-8'))
    assert not build['undefined_references'] and not build['overfull_boxes_pt']
    assert not build['multiply_defined_labels']
    inventory = {p.relative_to(ROOT).as_posix(): sha(p) for p in paths}
    structure = json.loads((ROOT / 'Manuscript/structure.json').read_text(encoding='utf-8'))
    audit = json.loads((ROOT / 'Research/completion-structure-audit.json').read_text(encoding='utf-8'))
    ledger = json.loads((ROOT / 'Research/source-ledger.json').read_text(encoding='utf-8'))
    calculation_count = 0
    for path in (ROOT / 'Research').glob('verify_*.json'):
        report = json.loads(path.read_text(encoding='utf-8'))
        calculation_count += report.get('verification', report)['passed']
    manifest = {
        'edition': 'Revised edition, December 2026',
        'date': '2026-12-07',
        'pdf': PDF.relative_to(ROOT).as_posix(),
        'pdf_sha256': sha(PDF),
        'pages': pages[0],
        'chapters': len(audit['chapter_input_counts']), 'parts': len(structure['parts']),
        'exercises': audit['expected_solutions'], 'worked_solutions': audit['reachable_solution_paragraphs'],
        'bibliography_entries': len(ledger['records']),
        'vector_figures': sum(name != 'Figures/insurance-motif.pdf' for name in audit['graphic_inputs']),
        'calculation_checks_passed': calculation_count,
        'source_archive': ARCHIVE.relative_to(ROOT).as_posix(),
        'archive_entry_count': len(paths) + 1,
        'isolated_rebuild': {
            'passed': True, 'same_page_count': True,
            'identical_pdftotext_layout_output': True,
            'reachable_structure_audit_passed': True,
            'build_diagnostics_clean': True,
            'note': 'PDF byte hashes may differ because build timestamps change. The rebuilt page count and complete extracted page text match.'
        },
        'review_evidence': ['Research/topic-coverage-review.md', 'Research/figure-design.md',
                            'Research/final-layout-review.md',
                            'Research/final-layout-review.json',
                            'Research/global-calculation-review.json',
                            'Research/completion-structure-audit.json',
                            'Research/source-ledger.json'],
        'excluded': ['Downloaded source papers', 'User-provided Tirole PDF',
                     'Temporary files', 'Earlier reading copies', 'Runtime libraries'],
        'files_sha256_excluding_this_manifest': inventory
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    archive(paths + [MANIFEST], ARCHIVE)
    with zipfile.ZipFile(ARCHIVE) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(set(z.namelist())) == len(paths) + 1
        for name, fingerprint in inventory.items():
            assert hashlib.sha256(z.read(name)).hexdigest() == fingerprint, name
        assert z.read(MANIFEST.relative_to(ROOT).as_posix()) == MANIFEST.read_bytes()
    checksum_path = ROOT / 'output/release-checksums.txt'
    checksum_path.write_text(sha(PDF) + '  pdf/' + PDF.name + '\n' +
                             sha(ARCHIVE) + '  ' + ARCHIVE.name + '\n', encoding='utf-8')
    print(json.dumps({
        'pdf_pages': pages[0], 'pdf_sha256': sha(PDF),
        'archive_entries': len(paths) + 1, 'archive_bytes': ARCHIVE.stat().st_size,
        'isolated_rebuild_passed': True,
        'archive_crc_and_all_file_hashes_verified': True
    }, indent=2))


if __name__ == '__main__':
    main()
