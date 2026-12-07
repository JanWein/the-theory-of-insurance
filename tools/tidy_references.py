"""Normalize manual author-year entries for natbib and sort the bibliography."""

from pathlib import Path
import json
import re

root=Path(__file__).resolve().parents[1]
path=root/'Manuscript'/'references.tex'
source=path.read_text(encoding='utf-8')
inner=source.split('\\begin{thebibliography}{99}',1)[1].split('\\end{thebibliography}',1)[0]
entries=[]
for match in re.finditer(r'\\bibitem\[([^\]]+)\]\{([^}]+)\}\s*(.*?)(?=\\bibitem|\Z)',inner,re.S):
    label,key,body=match.groups()
    legacy=re.fullmatch(r'(.*),\s*(\d{4}[a-z]?)',label)
    if legacy: label=f'{legacy.group(1)}({legacy.group(2)})'
    if not re.fullmatch(r'.+\((?:\d{4}[a-z]?|n\.d\.)\)',label):
        raise SystemExit(f'Unrecognized author-year label: {label}')
    entries.append((label,key,body.strip()))
if len(entries)!=len(re.findall(r'\\bibitem',inner)):
    raise SystemExit('Not all bibliography entries were parsed; no rewrite performed.')
keys=[key for _,key,_ in entries]
if len(set(keys))!=len(keys): raise SystemExit('Duplicate citation keys.')
def author_sort_key(item):
    # Ignore TeX accent syntax when alphabetizing author names.
    label=re.sub(r'\\["\x27`^~=.]\s*\{?([A-Za-z])\}?',r'\1',item[0])
    return label.casefold()
entries.sort(key=author_sort_key)
path.write_text('\\begin{thebibliography}{99}\n\n'+'\n\n'.join(
    f'\\bibitem[{label}]{{{key}}}\n{body}' for label,key,body in entries
)+'\n\n\\end{thebibliography}\n',encoding='utf-8')
ledger_path=root/'Research'/'source-ledger.json'
ledger=json.loads(ledger_path.read_text(encoding='utf-8'))
ledger_keys=[record['key'] for record in ledger['records']]
if len(set(ledger_keys))!=len(ledger_keys): raise SystemExit('Duplicate source-ledger keys.')
ledger['records'].sort(key=lambda item:item['key'])
ledger_path.write_text(json.dumps(ledger,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(f'Normalized {len(entries)} bibliography entries. Source ledger: {len(ledger_keys)} records.')
