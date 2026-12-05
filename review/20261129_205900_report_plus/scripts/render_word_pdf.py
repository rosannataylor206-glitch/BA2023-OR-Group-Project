from pathlib import Path
import argparse,hashlib,importlib.util,json,os,shutil,sys
RUN=Path(__file__).resolve().parents[1]
AP=argparse.ArgumentParser();AP.add_argument('docx');AP.add_argument('pdf');AP.add_argument('output');AP.add_argument('--dpi',type=int,default=150);a=AP.parse_args()
skill=Path('C:/Users/HUAWEI/.codex/plugins/cache/openai-primary-runtime/documents/26.1123.11515/skills/documents/render_docx.py')
poppler=Path('C:/Users/HUAWEI/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin')
os.environ['PATH']=str(poppler)+os.pathsep+os.environ.get('PATH','')
spec=importlib.util.spec_from_file_location('host_renderer',skill);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
doc=Path(a.docx).resolve();pdf=Path(a.pdf).resolve();out=Path(a.output).resolve()
for p in [doc,pdf,out]:
    if RUN not in p.parents and p!=RUN: raise ValueError('Task-local rendering only')
def from_word(doc_path,user_profile,convert_tmp_dir,stem,verbose):
    if Path(doc_path).resolve()!=doc:raise ValueError('Unexpected source')
    target=Path(convert_tmp_dir)/(stem+'.pdf');shutil.copy2(pdf,target)
    return str(target),'Windows adapter: Microsoft Word ExportAsFixedFormat supplied the PDF; bundled render_docx.py rasterize uses bundled Poppler.'
module.convert_to_pdf=from_word
pages=module.rasterize(str(doc),str(out),a.dpi,False,False)
manifest={'docx_sha256':hashlib.sha256(doc.read_bytes()).hexdigest(),'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),
 'host_renderer':str(skill),'host_renderer_sha256':hashlib.sha256(skill.read_bytes()).hexdigest(),'adapter':'Word16 PDF -> original render_docx.py rasterize -> bundled Poppler',
 'dpi':a.dpi,'pages':len(pages),'images':[{'path':Path(p).relative_to(RUN).as_posix(),'sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest()}for p in pages]}
(out/'render_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'pages':len(pages),'dpi':a.dpi,'output':str(out)}))
