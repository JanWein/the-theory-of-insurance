"""Audit reachable book structure and exercise/solution identities.

This verifies inclusion and numbering, not substantive correctness, research
adequacy, mathematical proofs, visual quality, or completion of the book goal.
"""
from collections import Counter
from pathlib import Path
import json
import re

root=Path(__file__).resolve().parents[1]
master=root/'Manuscript'/'book.tex'
visited=[]
active=set()
def follow(path):
    path=path.resolve()
    if path in active:raise SystemExit(f'Circular LaTeX input: {path}')
    if not path.is_file():raise SystemExit(f'Missing input: {path}')
    active.add(path)
    visited.append(path)
    source=path.read_text(encoding='utf-8')
    for target in re.findall(r'\\input\{([^}]+)\}',source):
        candidate=root/target
        if not candidate.suffix:candidate=candidate.with_suffix('.tex')
        follow(candidate)
    active.remove(path)
follow(master)
structure=json.loads((root/'Manuscript'/'structure.json').read_text(encoding='utf-8'))
chapters=[ch for part in structure['parts'] for ch in part['chapters']]
sources={str(p.relative_to(root)).replace('\\','/'):p.read_text(encoding='utf-8') for p in visited}
source_counts=Counter(str(p.relative_to(root)).replace('\\','/') for p in visited)
expected_solutions=[]
chapter_counts={}
issues=[]
for ch in chapters:
    number=ch['number']
    file=ch['file']
    if source_counts[file]!=1:issues.append(f'Chapter{number} reached {source_counts[file]} times')
    body=(root/file).read_text(encoding='utf-8')
    count=len(re.findall(r'\\item\\label\{ex:',body))
    chapter_counts[number]=count
    expected_solutions.extend(f'{number}.{j}' for j in range(1,count+1))
joined='\n'.join(p.read_text(encoding='utf-8') for p in visited)
solution_ids=re.findall(r'\\paragraph\{Exercise (\d+\.\d+)\.\}',joined)
solution_counter=Counter(solution_ids)
missing=sorted(set(expected_solutions)-set(solution_ids))
extra=sorted(set(solution_ids)-set(expected_solutions))
duplicates=sorted(k for k,n in solution_counter.items() if n!=1)
if missing:issues.append('Missing numbered solutions')
if extra:issues.append('Unexpected numbered solutions')
if duplicates:issues.append('Duplicate numbered solutions')
atlas=(root/'Appendices'/'common-model-atlas.tex').read_text(encoding='utf-8')
atlas_numbers=[int(x) for x in re.findall(r'\\paragraph\{Chapter (\d+):',atlas)]
if sorted(atlas_numbers)!=list(range(1,27)):issues.append('Atlas does not map each chapter once')
outline_numbers=[int(p.name[:2]) for p in (root/'Outlines'/'Chapter_Outlines').glob('*.md') if p.name[:2].isdigit()]
if sorted(outline_numbers)!=list(range(1,27)):issues.append('Chapter-outline numbering mismatch')
for file in ('Appendices/mathematical-tools.tex','Appendices/common-model-atlas.tex'):
    if source_counts[file]!=1:issues.append(f'{file} not reached exactly once')
graphics=re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}',joined)
if any(not (root/g).is_file() for g in graphics):issues.append('Missing graphic input')
report={
    'scope':__doc__.strip(),'reachable_tex_files':len(visited),
    'chapter_input_counts':{str(ch['number']):source_counts[ch['file']] for ch in chapters},
    'chapter_exercise_counts':chapter_counts,'expected_solutions':len(expected_solutions),
    'reachable_solution_paragraphs':len(solution_ids),'missing_solutions':missing,
    'unexpected_solutions':extra,'duplicate_solution_ids':duplicates,
    'atlas_chapter_numbers':atlas_numbers,'outline_chapter_numbers':sorted(outline_numbers),
    'graphic_inputs':graphics,'issues':issues,
}
(root/'Research'/'completion-structure-audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ('scope','chapter_input_counts','chapter_exercise_counts','atlas_chapter_numbers','outline_chapter_numbers','graphic_inputs')},indent=2))
if issues:raise SystemExit('Reachable structure audit found issues.')
