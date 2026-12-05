from pathlib import Path
import argparse,datetime,hashlib,json,subprocess
RUN=Path(__file__).resolve().parents[1];ROOT=RUN.parents[1];E=RUN/'evidence'
ap=argparse.ArgumentParser();ap.add_argument('candidate');a=ap.parse_args()
def load(n):return json.loads((E/n).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(E/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
q=load('qc_'+a.candidate+'.json');v=load('visual_review_report.json');ind=load('independent_review.json')
d=RUN/'Lunar_Colony_Report_Plus.docx';pdf=RUN/'renders'/('Report_'+a.candidate+'.pdf')
assert q['machine_all_pass'] and q['docx_sha256']==sha(d) and q['pdf_sha256']==sha(pdf)
assert v['status']=='PASS' and v['docx_sha256']==sha(d) and v['pdf_sha256']==sha(pdf) and len(v['pages'])==q['total_pdf_pages']
assert ind['verdict']=='APPROVED' and ind['candidate_sha256']==sha(d),'No independent approval of this exact candidate'
m=load('matrix_closure.json');c=load('comment_dispositions.json');p=load('parent.json')
assert len(m)==21 and len(c)==84
assert all(x['status']in ['已修复并验证','父稿已经解决，本轮重新核验通过','不适用（有适用性依据）']for x in m)
assert all(x['severity']==x['original_matrix_record']['Priority']for x in m),'Historical issue severity changed'
assert {x['id']:x['original_comment']for x in c}=={'C'+str(x['id']):x['text']for x in p['comments']}
assert all(x['new_location']and x['actual_action']and x['evidence']and x['verification']for x in m+c)
changes=[];sources=load('original_files_start.json')
for x in sources:
    path=ROOT/x['path'];actual=sha(path)if path.exists()else None
    if actual!=x['sha256']:changes.append({'path':x['path'],'before':x['sha256'],'after':actual})
assert not changes,changes
save('original_files_after.json',{'checked':len(sources),'changes':changes,'manifest':sources})
git={}
for args in [['rev-parse','HEAD'],['branch','--show-current'],['status','--short','--branch'],['log','-1','--format=%H %s']]:
    r=subprocess.run(['git',*args],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
    git[' '.join(args)]={'exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
start=load('git_start.json')['rev-parse HEAD'].strip();current=git['rev-parse HEAD']['stdout'].strip()
git['initial_head']=start;git['current_head']=current;git['head_changed_during_run']=start!=current
git['scope_note']='Read-only observations. This revision agent executed no git add, commit, push, merge, remote configuration or upload. A concurrent HEAD change is recorded without attributing its actor. The uncommitted candidate is identified by its file SHA, not by claiming it is contained in HEAD.'
save('git_end.json',git)
q.update({'visual_status':'PASS','independent_review_status':'APPROVED','acceptance_status':'PASS_FOR_AUTHORIZED_MANUSCRIPT_SCOPE',
 'cover_identity_status':'USER_DEFERRED; user will manually supply identity/course/group/section information before submission',
 'matrix_rows':len(m),'comment_dispositions':len(c),'core_changes':len(load('core_content_changes.json')),
 'original_files_checked':len(sources),'original_changes':changes,'initial_head':start,'observed_current_head':current,
 'independent_record_sha256':sha(E/'independent_review.json'),'visual_record_sha256':sha(E/'visual_review_report.json'),
 'research_gates_status':'No blanket Gate 1-6 PASS, human sign-off, external engineering validation, rubric Excellent or course-submission approval is claimed.',
 'recorded_at':datetime.datetime.now().astimezone().isoformat()})
save('report_final_qc.json',q)
save('four_pass_record.json',{'docx_sha256':sha(d),'performer':'Main author agent; independently reviewed separately',
 'passes':[
  {'pass':1,'name':'Structure and reading logic','status':'PASS','evidence':['execution_plan.md','report_build_records.json','matrix_closure.json','core_content_changes.json'],'scope':'Question-to-section functions, prerequisites, staged handoff, main/appendix separation, Q1-Q5 and reverse checks from abstract/conclusion/letter.'},
  {'pass':2,'name':'Mathematics, data and computation','status':'PASS','evidence':['replay_commands.json','report_facts.json','independent_numeric_checks.json','core_content_changes.json','independent_review.json'],'scope':'Specified model and batch only; numerical identities, definitions, units, conditions, bounds, finite catalogue and coefficient scenarios. External engineering validity is excluded.'},
  {'pass':3,'name':'English and academic argument','status':'PASS','evidence':['report_build_records.json','core_content_changes.json','visual_review_report.json','independent_review.json'],'scope':'Complete authorized rewrite checked for consistent terminology, evidence strength, transitions, comparison denominators, managerial conditions and precise limitations.'},
  {'pass':4,'name':'References and formatting','status':'PASS','evidence':['citation_verification.json','qc_'+a.candidate+'.json','pdf_qc_'+a.candidate+'.json','visual_review_report.json'],'scope':'Six actual sources, metadata and claim support, bidirectional use, editable math, clean OOXML and all rendered pages; cover identities expressly deferred by user.'}
 ]})
save('closure_bindings.json',{'docx_sha256':sha(d),'pdf_sha256':sha(pdf),'matrix_file_sha256':sha(E/'matrix_closure.json'),
 'comments_file_sha256':sha(E/'comment_dispositions.json'),'matrix_ids':[x['id']for x in m],'comment_ids':[x['id']for x in c],
 'severity_preserved':True,'complete_original_comment_text_preserved':True,'exact_candidate_machine_and_visual_checks_pass':True,
 'independent_verdict':'APPROVED','scope':'Authorized manuscript requirements, with explicit user-deferred cover identities; no whole-research approval.'})
print(json.dumps({'acceptance':q['acceptance_status'],'docx_sha256':sha(d),'pages':q['total_pdf_pages'],'counted':q['counted_pages'],'matrix':len(m),'comments':len(c),'original_files_unchanged':len(sources),'initial_head':start,'current_head':current},ensure_ascii=False))
