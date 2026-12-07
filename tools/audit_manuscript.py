"""Inventory manuscript sources and structural references without certifying completion.

A source being present does not prove that its chapter is substantively complete.
The goal's completion audit must still inspect content, research and final output.
"""

from pathlib import Path
import json
import re

root=Path(__file__).resolve().parents[1]
structure=json.loads((root/'Manuscript'/'structure.json').read_text(encoding='utf-8'))
planned=[chapter for part in structure['parts'] for chapter in part['chapters']]
tex_files=[*root.joinpath('Chapters').glob('*.tex'),*root.joinpath('Appendices').glob('*.tex'),*root.joinpath('Manuscript').glob('*.tex')]
text='\n'.join(path.read_text(encoding='utf-8') for path in tex_files)
labels=re.findall(r'\\label\{([^}]+)\}',text)
references=re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',text)
citations=[key.strip() for group in re.findall(r'\\cite(?:p|t)?\{([^}]+)\}',text) for key in group.split(',')]
bib_keys=re.findall(r'\\bibitem(?:\[[^]]*\])?\{([^}]+)\}',text)
ledger=json.loads((root/'Research'/'source-ledger.json').read_text(encoding='utf-8'))
ledger_keys=[record['key'] for record in ledger['records']]
missing_inputs=[]
for path in tex_files:
    for target in re.findall(r'\\input\{([^}]+)\}',path.read_text(encoding='utf-8')):
        candidate=root/target
        if not candidate.suffix: candidate=candidate.with_suffix('.tex')
        if not candidate.is_file(): missing_inputs.append(str(candidate.relative_to(root)))
report={
    'planned_substantive_chapters':len(planned),
    'present_chapter_sources':[c['number'] for c in planned if (root/c['file']).is_file()],
    'missing_planned_chapters':[c for c in planned if not (root/c['file']).is_file()],
    'exercises':len(re.findall(r'\\item\\label\{ex:',text)),
    'solution_paragraphs':len(re.findall(r'\\paragraph\{Exercise ',text)),
    'missing_labels':sorted(set(references)-set(labels)),
    'duplicate_labels':sorted(key for key in set(labels) if labels.count(key)>1),
    'missing_bibliography_keys':sorted(set(citations)-set(bib_keys)),
    'duplicate_bibliography_keys':sorted(key for key in set(bib_keys) if bib_keys.count(key)>1),
    'missing_source_ledger_records':sorted(set(bib_keys)-set(ledger_keys)),
    'duplicate_source_ledger_keys':sorted(key for key in set(ledger_keys) if ledger_keys.count(key)>1),
    'missing_current_tex_inputs':missing_inputs,
    'scope':'Structural inventory only. All content, research, mathematical and visual completion requirements remain independently auditable.',
}
destination=root/'Research'/'manuscript-inventory.json'
destination.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({key:value for key,value in report.items() if key!='missing_planned_chapters'},indent=2))
print('Still missing:',len(report['missing_planned_chapters']),'planned chapters.')
structural_issue_fields=['missing_labels','duplicate_labels','missing_bibliography_keys','duplicate_bibliography_keys','missing_source_ledger_records','duplicate_source_ledger_keys','missing_current_tex_inputs']
if any(report[key] for key in structural_issue_fields):
    raise SystemExit('A structural issue remains in the current manuscript.')
