from pathlib import Path
import argparse,collections,hashlib,json,re
import fitz
A=argparse.ArgumentParser();A.add_argument('pdf');A.add_argument('name');a=A.parse_args()
RUN=Path(__file__).resolve().parents[1];path=Path(a.pdf);pages=[];fonts=collections.Counter();out=[]
with fitz.open(path)as pdf:
    for i,page in enumerate(pdf):
        text=page.get_text();lines=[l.strip()for l in text.splitlines()if l.strip()]
        words=page.get_text('words');bbox=[w for w in words if w[0]<25 or w[1]<15 or w[2]>page.rect.width-25 or w[3]>page.rect.height-15]
        spans=[s for b in page.get_text('dict')['blocks']if 'lines'in b for l in b['lines']for s in l['spans']]
        for s in spans:fonts[(s['font'],round(s['size'],2))]+=len(s['text'])
        row={'page':i+1,'size_pt':list(page.rect),'chars':len(text),'lines':lines,'edge_candidates':bbox}
        pages.append(row);out.append(f"PAGE {i+1:02d} chars={len(text)} first={' / '.join(lines[:3])} LAST={' / '.join(lines[-3:])}")
        if any(l in ['References','Agency Letter']or l.startswith('Appendix ')for l in lines):out.append('  SPECIAL: '+' | '.join(l for l in lines if l in ['References','Agency Letter']or l.startswith('Appendix ')))
    data={'pdf':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'pages':len(pdf),'fonts':[{'name':f,'size':s,'chars':n}for(f,s),n in fonts.items()],'page_records':pages}
(RUN/'evidence'/(a.name+'_pdf.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
(RUN/'evidence'/(a.name+'_pdf_text.txt')).write_text('\n\n'.join(f'PAGE {p["page"]}\n'+'\n'.join(p['lines'])for p in pages),encoding='utf-8')
print('\n'.join(out));print('FONTS',json.dumps(data['fonts'],ensure_ascii=False))
