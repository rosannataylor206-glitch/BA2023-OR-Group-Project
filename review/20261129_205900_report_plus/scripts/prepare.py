from pathlib import Path
import csv, hashlib, importlib.util, json, platform, subprocess, sys, zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
RUN = Path(__file__).resolve().parents[1]
EVID = RUN / 'evidence'
NS = {'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
      'm':'http://schemas.openxmlformats.org/officeDocument/2006/math',
      'a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def write(name,obj):
    (EVID/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def txt(el):
    return ''.join(x.text or '' for x in el.iter() if x.tag in {f'{{{NS["w"]}}}t',f'{{{NS["m"]}}}t'})
def inspect_docx(path,label):
    with zipfile.ZipFile(path) as z:
        names={n.replace('\\','/'):n for n in z.namelist()}
        doc=ET.fromstring(z.read(names['word/document.xml']))
        body=doc.find('w:body',NS)
        blocks=[]; pidx=0; tidx=0
        for bi,el in enumerate(body):
            if el.tag.endswith('}p'):
                st=el.find('w:pPr/w:pStyle',NS)
                blocks.append({'block':bi,'paragraph':pidx,'style':st.get(f'{{{NS["w"]}}}val') if st is not None else '',
                    'text':txt(el),'comments':[x.get(f'{{{NS["w"]}}}id') for x in el.findall('.//w:commentRangeStart',NS)],
                    'equations':[txt(x) for x in el.findall('.//m:oMath',NS)]})
                pidx+=1
            elif el.tag.endswith('}tbl'):
                rows=[[txt(c) for c in r.findall('w:tc',NS)] for r in el.findall('w:tr',NS)]
                blocks.append({'block':bi,'table':tidx,'rows':rows});tidx+=1
        comments=[]
        if 'word/comments.xml' in names:
            for c in ET.fromstring(z.read(names['word/comments.xml'])):
                cid=c.get(f'{{{NS["w"]}}}id')
                comments.append({'id':cid,'author':c.get(f'{{{NS["w"]}}}author'),'date':c.get(f'{{{NS["w"]}}}date'),
                    'text':txt(c),'anchors':[b['paragraph'] for b in blocks if 'paragraph'in b and cid in b['comments']]})
        info={'file':str(path.relative_to(ROOT)),'sha256':sha(path),'paragraphs':pidx,'tables':tidx,
          'equations':len(doc.findall('.//m:oMath',NS)),'drawings':len(doc.findall('.//w:drawing',NS)),
          'media':[n for n in names if n.startswith('word/media/')],
          'revisions':{tag:len(doc.findall('.//w:'+tag,NS)) for tag in ['ins','del','moveFrom','moveTo','pPrChange','rPrChange','tblPrChange','sectPrChange']},
          'comments':comments,'blocks':blocks,
          'sections':[ET.tostring(x,encoding='unicode') for x in doc.findall('.//w:sectPr',NS)]}
        write(label+'.json',info)
        lines=[]
        for b in blocks:
            if 'paragraph'in b:
                lines.append(f"P{b['paragraph']:03d} [{b['style']}] {b['text']}")
            else:
                lines.append(f"TABLE {b['table']}")
                lines.extend(' | '.join(r) for r in b['rows'])
        if comments:
            lines.append('\nCOMMENTS')
            lines.extend(f"C{c['id']} @ {c['anchors']}: {c['text']}" for c in comments)
        (EVID/(label+'.txt')).write_text('\n'.join(lines),encoding='utf-8')
        return {k:info[k] for k in ['file','sha256','paragraphs','tables','equations','drawings','revisions']}|{'comments':len(comments)}

env={'executable':sys.executable,'python':sys.version,'platform':platform.platform(),
     'packages':{n:bool(importlib.util.find_spec(n)) for n in ['docx','lxml','fitz','PIL','numpy','scipy','matplotlib','pdf2image','reportlab','win32com']}}
write('runtime_probe.json',env)
manifest=[]
for p in sorted(ROOT.rglob('*')):
    if not p.is_file() or '.git' in p.relative_to(ROOT).parts or RUN in p.parents or any(x in p.parts for x in ['.venv','__pycache__','node_modules']):continue
    manifest.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
write('original_files_start.json',manifest)
write('git_start.json',{cmd:subprocess.run(['git',*cmd.split()],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace').stdout for cmd in ['status --short --branch','rev-parse HEAD','branch --show-current','log -5 --oneline']})
summaries=[]
for file,label in [
 ('XZY修改report版/Lunar_Colony_Report_With_Comments (1).docx','parent'),
 ('3. BUS2003_Group Assignment Guideline (4).docx','teacher'),
 ('MCM_B_v9_建模/MCM_B_v9/MCM_B_v9_建模修订与独立验证说明.docx','model')]:
    summaries.append(inspect_docx(ROOT/file,label))
try:
    import fitz
    pdf=fitz.open(ROOT/'MCM_B_v9_建模/MCM_B_v9/evidence/2026_MCM_Problem_B.pdf')
    (EVID/'problem.txt').write_text('\n'.join(f'PAGE {i+1}\n{p.get_text()}' for i,p in enumerate(pdf)),encoding='utf-8')
except Exception as e: write('problem_extract_error.json',{'error':repr(e)})
print(json.dumps({'runtime':env,'original_files':len(manifest),'docx':summaries},ensure_ascii=False))
