"""Locate close running-header/page-number pairs for subsequent visual review.

Geometric candidates are not a visual certificate and are not body-layout checks.
Run with the bundled Python providing pdfplumber.
"""
from pathlib import Path
import hashlib
import json
import re
import pdfplumber

root=Path(__file__).resolve().parents[1]
path=root/'output'/'pdf'/'the-theory-of-insurance.pdf'
candidates=[]
observed=0
with pdfplumber.open(path) as pdf:
    for number,page in enumerate(pdf.pages,1):
        words=sorted((w for w in page.extract_words() if w['top']<55),key=lambda w:w['x0'])
        if len(words)<2:continue
        observed+=1
        last=words[-1]
        if re.fullmatch(r'\d+|[ivxlcdm]+',last['text']):
            gap=last['x0']-words[-2]['x1']
            if gap<10:
                candidates.append({'pdf_page':number,'gap_pt':gap,'header':' '.join(w['text'] for w in words)})
        elif re.search(r'[A-Z]\d{1,3}$',last['text']):
            candidates.append({'pdf_page':number,'gap_pt':None,'header':' '.join(w['text'] for w in words),'reason':'possible merged page number'})
report={'pdf_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'header_pages_observed':observed,'threshold_pt':10,'candidates':candidates,'scope':__doc__.strip()}
(root/'Research'/'header-gap-review.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='scope'},indent=2))
