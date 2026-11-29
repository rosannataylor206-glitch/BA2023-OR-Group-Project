"""Record explicit page inspection decisions; never infer visual approval."""
from pathlib import Path
import argparse,datetime,hashlib,json
RUN=Path(__file__).resolve().parents[1];E=RUN/'evidence'
A=argparse.ArgumentParser();A.add_argument('candidate');A.add_argument('--kind',choices=['report','change'],default='report');A.add_argument('--inspected',required=True);A.add_argument('--reuse');A.add_argument('--status',default='PASS');A.add_argument('--notes',default='');a=A.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def expand(s):
    out=set()
    for v in s.split(','):
        if '-'in v:
            lo,hi=map(int,v.split('-'));out.update(range(lo,hi+1))
        elif v.strip():out.add(int(v))
    return out
inspected=expand(a.inspected)
folder=RUN/'renders'/a.candidate
pdf=RUN/'renders'/(('Report_'if a.kind=='report'else'Change_note_')+a.candidate.replace('change_','')+'.pdf')
doc=RUN/('Lunar_Colony_Report_Plus.docx'if a.kind=='report'else'修改说明与后续完善计划.docx')
old=json.loads((E/a.reuse).read_text(encoding='utf-8'))if a.reuse else None
oldhash={x['png_sha256']:x for x in old['pages']}if old else{}
files=sorted(folder.glob('page-*.png'),key=lambda p:int(p.stem.split('-')[-1]));rows=[]
for p in files:
    n=int(p.stem.split('-')[-1]);fingerprint=sha(p)
    if n in inspected:method='Clear full-page image inspected through view_image'
    elif fingerprint in oldhash and oldhash[fingerprint]['inspected']:
        method='Exact PNG SHA matches previously inspected '+str(oldhash[fingerprint]['page'])+' in '+a.reuse
    else:raise RuntimeError('Page requires actual clear-image inspection: '+str(n))
    rows.append({'page':n,'png':str(p.relative_to(RUN)),'png_sha256':fingerprint,'inspected':True,'method':method,
                 'checks':'Typeface and glyphs; equations and labels; table widths, headers and numbers; figure/axis/legend readability; captions; pagination, whitespace and page numbers.'})
assert rows and [r['page']for r in rows]==list(range(1,len(rows)+1))
data={'candidate':a.candidate,'kind':a.kind,'status':a.status,'docx_sha256':sha(doc),'pdf_sha256':sha(pdf),'pages':rows,
      'reviewer':'Main author agent; visual self-check, not authorship-independent review','notes':a.notes,'recorded_at':datetime.datetime.now().astimezone().isoformat()}
name='visual_'+a.candidate+'.json';(E/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
if a.status=='PASS':(E/('visual_review_report.json'if a.kind=='report'else'visual_review_change_note.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'record':name,'pages':len(rows),'status':a.status,'newly_inspected':len(inspected),'docx_sha256':data['docx_sha256']}))
