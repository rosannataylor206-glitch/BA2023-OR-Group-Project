from pathlib import Path
import ast,csv,hashlib,json,os,shutil,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[3]
RUN=Path(__file__).resolve().parents[1]
SRC=ROOT/'月球基地_编程组交付包_修订版/复跑程序'
MODEL=ROOT/'MCM_B_v9_建模/MCM_B_v9'
DEST=RUN/'isolated/program'
E=RUN/'evidence'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,x):(E/name).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
if DEST.exists():
    if (E/'replay_commands.json').exists(): raise RuntimeError('Refusing to overwrite an executed replay directory')
else:
    shutil.copytree(SRC,DEST)
mapping=[]; effects=[]
for p in sorted(SRC.rglob('*.py')):
    rel=p.relative_to(SRC)
    mapping.append({'path':str(rel),'program_sha256':sha(p),'isolated_sha256':sha(DEST/rel),
        'model_sha256':sha(MODEL/rel) if (MODEL/rel).exists() else None})
    for i,line in enumerate(p.read_text(encoding='utf-8-sig').splitlines(),1):
        if any(s in line for s in ['write_text','write_bytes','unlink(','.mkdir(','.open(','.savefig(','.to_csv(', 'json.dump(']):
            effects.append({'file':str(rel),'line':i,'code':line.strip()})
dump('source_comparison.json',mapping);dump('write_effects_static.json',effects)
core=[x for x in mapping if x['model_sha256'] is not None]
assert all(x['program_sha256']==x['isolated_sha256'] for x in mapping)
assert all((SRC/x['path']).read_text(encoding='utf-8-sig')==(MODEL/x['path']).read_text(encoding='utf-8-sig') for x in core), 'Designated model and program executable text mismatch'
env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1';env['PYTHONIOENCODING']='utf-8'
env['MPLBACKEND']='Agg';env['MPLCONFIGDIR']=str(RUN/'isolated/mpl-cache')
commands=[['run_v9.py'],['share_lp_check_v9.py'],['programming_handoff.py'],['plot_handoff.py'],
 ['fault_attribution_v9.py'],['joint_screening_v9.py'],
 ['joint_screening_v9.py','--deadline-years','350','--emissions-cap-gt','1.99','2.81'],
 ['joint_screening_v9.py','--scenario','low_carbon_grid','--deadline-years','350','--emissions-cap-gt','2.81','--output','results/supplemental/low_carbon_grid.csv'],
 ['joint_screening_v9.py','--scenario','high_carbon_grid','--deadline-years','350','--emissions-cap-gt','2.81','--output','results/supplemental/high_carbon_grid.csv']]
records=[]
for idx,args in enumerate(commands,1):
    logfile=E/f'replay_{idx:02d}.log';start=time.perf_counter()
    with logfile.open('w',encoding='utf-8') as f:
        cp=subprocess.run([sys.executable,*args],cwd=DEST,env=env,stdout=f,stderr=subprocess.STDOUT)
    rec={'command':[sys.executable,*args],'cwd':str(DEST),'exit_code':cp.returncode,
         'seconds':time.perf_counter()-start,'log_sha256':sha(logfile)}
    records.append(rec);dump('replay_commands.json',records)
    print(json.dumps({'stage':idx,'args':args,'exit_code':cp.returncode,'seconds':rec['seconds']}),flush=True)
    if cp.returncode: raise RuntimeError(f'Replay failed at {args}; see {logfile}')
dump('replay_sources_end.json',[{'path':x['path'],'sha256':sha(DEST/x['path'])}for x in mapping])
assert all(sha(DEST/x['path'])==x['program_sha256'] for x in mapping)
dump('replay_result_manifest.json',[{'path':p.relative_to(DEST).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size}for p in sorted((DEST/'results').rglob('*'))if p.is_file()])
print('All nine commands finished; source files unchanged.',flush=True)
