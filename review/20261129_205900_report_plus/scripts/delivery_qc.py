from pathlib import Path
import argparse,collections,datetime,hashlib,json,re,zipfile,xml.etree.ElementTree as ET
import fitz
RUN=Path(__file__).resolve().parents[1];ROOT=RUN.parents[1];E=RUN/'evidence'
ap=argparse.ArgumentParser();ap.add_argument('candidate');a=ap.parse_args()
def load(n):return json.loads((E/n).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(E/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
N={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
R=RUN/'Lunar_Colony_Report_Plus.docx';D=RUN/'修改说明与后续完善计划.docx';PDF=RUN/'renders'/('Change_note_'+a.candidate+'.pdf')
q=load('report_final_qc.json');review=load('independent_review.json');checks=[]
def ck(name,ok,evidence):checks.append({'check':name,'pass':bool(ok),'evidence':evidence})
ck('Exact English candidate remains frozen',sha(R)==q['docx_sha256']==review['candidate_sha256'],{'sha256':sha(R)})
ck('Manuscript acceptance is bounded and independent',q['acceptance_status']=='PASS_FOR_AUTHORIZED_MANUSCRIPT_SCOPE'and review['verdict']=='APPROVED',{'acceptance':q['acceptance_status'],'cover':q['cover_identity_status'],'reviewer':review.get('reviewer')})
ck('Final independent record is stable and complete',sha(E/'independent_review.json')==q['independent_record_sha256']and(E/'independent_review.md').exists(),{'json_sha256':sha(E/'independent_review.json'),'md_sha256':sha(E/'independent_review.md')if(E/'independent_review.md').exists()else None})
bindings=load('closure_bindings.json')
ck('Frozen matrix and comment dispositions remain unchanged',bindings['matrix_file_sha256']==sha(E/'matrix_closure.json')and bindings['comments_file_sha256']==sha(E/'comment_dispositions.json'),{'matrix':sha(E/'matrix_closure.json'),'comments':sha(E/'comment_dispositions.json')})
old_objects=load('object_dispositions_before_precision.json');new_objects=load('object_dispositions.json');object_changes=[]
for i,(old,new)in enumerate(zip(old_objects,new_objects),1):
    if old!=new:object_changes.append({'row':i,'source':new['source'],'changed_fields':[k for k in new if old[k]!=new[k]],'before_action':old['action'],'after_action':new['action']})
object_ok=len(old_objects)==len(new_objects)==34 and len(object_changes)==8 and all(r['changed_fields']==['action']for r in object_changes)and all(new_objects[r['row']-1]['type']=='父稿原生公式'for r in object_changes)
ck('Object trace copyedit changes descriptions only',object_ok,{'changed_rows':len(object_changes),'unchanged_other_rows':len(new_objects)-len(object_changes),'english_sha256':sha(R)})
save('object_trace_precision.json',{'status':'PASS'if object_ok else'FAIL','reviewer':'Main agent Chinese-note consistency check; independent reviewer approved the English artifact separately','english_sha256':sha(R),'changed_rows':object_changes,'scope':'Only per-equation descriptions were made specific. Equations, values, destinations, source identifiers and all other object rows are unchanged.'})
with zipfile.ZipFile(D)as z:
    core=ET.fromstring(z.read('docProps/core.xml'));cn={'dc':'http://purl.org/dc/elements/1.1/','cp':'http://schemas.openxmlformats.org/package/2006/metadata/core-properties','dcterms':'http://purl.org/dc/terms/'}
    cv={k:(core.find(k,cn).text or'')for k in ['dc:creator','cp:lastModifiedBy','dcterms:created']}
    ck('Chinese metadata has an accurate creation date and blank profile fields',cv['dcterms:created'].startswith('2026-11-29')and not cv['dc:creator']and not cv['cp:lastModifiedBy'],cv)
    names=z.namelist();docs={n:ET.fromstring(z.read(n))for n in names if n.startswith('word/')and n.endswith('.xml')}
    xml=docs['word/document.xml'];text=''.join(x.text or''for x in xml.iter()if x.tag=='{'+N['w']+'}t')
    counts={tag:sum(len(x.findall('.//w:'+tag,N))for x in docs.values())for tag in ['commentRangeStart','commentRangeEnd','commentReference','ins','del','moveFrom','moveTo','pPrChange','rPrChange','tblPrChange','sectPrChange']}
    ck('Chinese note has no comments, anchors, relationships or unhandled revisions',not any('comment'in n.lower()for n in names)and not any(counts.values())and not any(b'comments'in z.read(n)for n in names if n.endswith('.rels')),counts)
    ck('Chinese note binds the final English SHA',q['docx_sha256']in text,{'report_sha256':q['docx_sha256']})
    ids=set(re.findall(r'RM-\d{2}',text));comments=set(re.findall(r'(?<![A-Za-z0-9])C\d{1,2}(?!\d)',text))
    ck('All historical matrix rows and parent comments represented',ids=={f'RM-{i:02d}'for i in range(1,22)}and {f'C{i}'for i in range(84)}<=comments,{'matrix_ids':sorted(ids),'comment_ids':sorted(comments,key=lambda x:int(x[1:]))})
    ck('No unresolved placeholder status','PENDING'not in text and '\ufffd'not in text,{'PENDING':text.count('PENDING'),'replacement_glyphs':text.count('\ufffd')})
    tables=xml.findall('.//w:tbl',N)
    ck('Chinese tables repeat their headers',all(t.find('w:tr/w:trPr/w:tblHeader',N)is not None for t in tables),{'tables':len(tables)})
    ck('Independent conclusion represented','APPROVED'in text and '未参与英文改稿'in text and '不等同于人类或跨模型评审'in text,{'verdict':review['verdict']})
    ck('User-deferred cover and research boundaries disclosed','用户后续'in text or'用户在执行中'in text,{'cover_identity_status':'USER_DEFERRED'})
pdf=fitz.open(PDF);texts=[];outside=[];blank=[];fonts=collections.Counter()
for i,p in enumerate(pdf):
    t=p.get_text();texts.append(t)
    if len(t.strip())<45:blank.append(i+1)
    for b in p.get_text('dict')['blocks']:
        for line in b.get('lines',[]):
            for s in line['spans']:
                fonts[(s['font'],round(s['size'],2))]+=len(s['text'])
                if not p.rect.contains(fitz.Rect(s['bbox'])):outside.append({'page':i+1,'text':s['text'],'bbox':s['bbox']})
ck('Chinese rendered pages are A4 without text overflow or blank pages',all(abs(p.rect.width-595.3)<1 and abs(p.rect.height-841.9)<1 for p in pdf)and not outside and not blank,{'pages':len(pdf),'outside':outside,'blank':blank})
ck('No rendered field error',all('Error!'not in x and 'Reference source not found'not in x for x in texts),{'pages_checked':len(pdf)})
visual=load('visual_review_change_note.json')
ck('Every final Chinese page has actual clear-image inspection',visual['status']=='PASS'and visual['docx_sha256']==sha(D)and visual['pdf_sha256']==sha(PDF)and len(visual['pages'])==len(pdf)and all(x['inspected']for x in visual['pages']),{'visual_record':'visual_review_change_note.json','pages':len(visual['pages'])})
changes=[];sources=load('original_files_start.json')
for s in sources:
    p=ROOT/s['path'];actual=sha(p)if p.exists()else None
    if actual!=s['sha256']:changes.append({'path':s['path'],'before':s['sha256'],'after':actual})
ck('All original files remain unchanged at delivery',not changes,{'checked':len(sources),'changes':changes})
data={'candidate':a.candidate,'docx_sha256':sha(D),'pdf_sha256':sha(PDF),'pages':len(pdf),'checks':checks,'all_pass':all(x['pass']for x in checks),'fonts':[{'name':f,'size':s,'chars':n}for(f,s),n in fonts.items()]}
save('change_note_final_qc.json',data)
if not data['all_pass']:
    print(json.dumps({'all_pass':False,'failed':[x['check']for x in checks if not x['pass']]},ensure_ascii=False));raise SystemExit(1)
manifest={'status':'COMPLETE_FOR_AUTHORIZED_LOCAL_MANUSCRIPT_REVISION','recorded_at':datetime.datetime.now().astimezone().isoformat(),
 'deliverables':[{'file':str(R.relative_to(ROOT)),'sha256':sha(R),'rendered_pages':q['total_pdf_pages'],'course_counted_pages':q['counted_pages'],'qc':'evidence/report_final_qc.json'},
 {'file':str(D.relative_to(ROOT)),'sha256':sha(D),'rendered_pages':len(pdf),'qc':'evidence/change_note_final_qc.json'}],
 'matrix_items':21,'parent_comments':84,'core_trace_items':len(load('core_content_changes.json')),'object_dispositions':len(load('object_dispositions.json')),
 'original_files_unchanged':len(sources),'original_changes':changes,'independent_verdict':review['verdict'],'independent_record_sha256':sha(E/'independent_review.json'),
 'user_deferred':'Cover identities/course/group/section to be supplied manually by the user before submission.',
 'scope':'Final exact-file manuscript acceptance and local evidence only. No blanket research-gate approval, human submission authorization or rubric Excellent is claimed.',
 'git_observation':'evidence/git_end.json; this agent performed only read-only git observations.'}
save('delivery_manifest.json',manifest)
print(json.dumps({'all_pass':True,'chinese_pages':len(pdf),'deliverables':manifest['deliverables'],'originals_unchanged':len(sources)},ensure_ascii=False))
