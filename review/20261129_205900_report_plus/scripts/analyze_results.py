from pathlib import Path
import csv,hashlib,json,math,zipfile,xml.etree.ElementTree as ET
RUN=Path(__file__).resolve().parents[1];ROOT=RUN.parents[1];RES=RUN/'isolated/program/results';E=RUN/'evidence'
def dump(name,x):(E/name).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def shape(x):
    if isinstance(x,dict):return {k:(f'list[{len(v)}]'if isinstance(v,list)else f'dict[{len(v)}]'if isinstance(v,dict)else v)for k,v in x.items()}
    if isinstance(x,list):return {'len':len(x),'first':shape(x[0])if x else None}
    return x
import fitz
p=ROOT/'MCM_B_v9_建模/MCM_B_v9/evidence/2026_MCM_Problem_B.pdf'
with fitz.open(p) as pdf:(E/'problem.txt').write_text('\n'.join(f'PAGE {i+1}\n{page.get_text()}' for i,page in enumerate(pdf)),encoding='utf-8')
for name in ['physics_v9','water_v9','joint_v9','sensitivity_v9','independent_v9','share_lp_check_v9']:
    p=RES/(name+'.json')
    if not p.exists():continue
    data=json.loads(p.read_text(encoding='utf-8'))
    print(name,json.dumps(shape(data),ensure_ascii=False))
    for k in ['construction_summary','construction_baselines','chosen_mission','checks','validation','counts']:
        if k in data:print(k,json.dumps(shape(data[k]),ensure_ascii=False))
    for k in ['candidates','policies','points','fault','cases']:
        if k in data and isinstance(data[k],list) and data[k]:print(k+'_first',json.dumps(shape(data[k][0]),ensure_ascii=False))
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
parent=ROOT/'XZY修改report版/Lunar_Colony_Report_With_Comments (1).docx'
from PIL import Image
with zipfile.ZipFile(parent)as z:
    doc=ET.fromstring(z.read('word/document.xml'));rels=ET.fromstring(z.read('word/_rels/document.xml.rels'))
    targets={r.attrib['Id']:r.attrib['Target']for r in rels};draws=[]
    dest=E/'parent_media';dest.mkdir(exist_ok=True)
    for i,p in enumerate(doc.find('w:body',NS).findall('w:p',NS)):
        for d in p.findall('.//w:drawing',NS):
            for blip in d.findall('.//a:blip',NS):
                rid=blip.get('{'+NS['r']+'}embed');target=targets.get(rid,'');entry='word/'+target
                raw=z.read(entry);out=dest/Path(target).name;out.write_bytes(raw)
                try:size=Image.open(out).size
                except:size=None
                draws.append({'parent_paragraph':i,'relationship':rid,'target':target,'sha256':hashlib.sha256(raw).hexdigest(),'pixels':size})
    dump('parent_objects.json',draws);print('parent_drawings',json.dumps(draws,ensure_ascii=False))
