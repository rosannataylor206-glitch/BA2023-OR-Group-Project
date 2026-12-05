from pathlib import Path
import csv,hashlib,json,math
RUN=Path(__file__).resolve().parents[1];ROOT=RUN.parents[1];RES=RUN/'isolated/program/results';E=RUN/'evidence'
def load(name):return json.loads((RES/name).read_text(encoding='utf-8'))
def dump(name,x):(E/name).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
J=load('joint_v9.json');W=load('water_v9.json');S=load('sensitivity_v9.json');A=load('independent_v9.json');P=load('physics_v9.json');LP=load('share_lp_check_v9.json')
key=J['default_mission_key'];pol=[p for p in J['candidates']if p['mode']=='fault'and p['mission_key']==key]
def cost(p):return p['scenarios']['central']['cost_usd']
def emission(p):return p['scenarios']['central']['CO2proxy_kg']
chosen={'minimum_budget':min(pol,key=lambda p:(cost(p),p['habitation_upper_days'])),
 'shortest_bound':min(pol,key=lambda p:(p['habitation_upper_days'],cost(p))),
 'stock':min([p for p in pol if p['water_id']=='stock_all'],key=cost),
 'minimum_proxy':min(pol,key=lambda p:(emission(p),cost(p)))}
bs=[p for p in J['construction_baselines']if p['mission_key']==key]
base={}
for mode in ['ideal','fault']:
    for share in [0,.3,1]:
        p=next(p for p in bs if p['mode']==mode and abs(p['construction_E_share']-share)<1e-12)
        base[f'{mode}_{share}']={'days':p['generic_construction_delivery_upper_days'],'years':p['generic_construction_delivery_upper_days']/365,'cost_T':cost(p)/1e12,'record_id':p['id']}
representatives={}
for name,p in chosen.items():
    b=next(b for b in bs if b['mode']=='fault'and abs(b['construction_E_share']-p['construction_E_share'])<1e-10)
    w=next(w for w in W['fault']if w['id']==p['water_id'])
    representatives[name]={'id':p['id'],'cost_T':cost(p)/1e12,'years':p['habitation_upper_days']/365,'days':p['habitation_upper_days'],
       'E_share':p['construction_E_share'],'preposition_E_share':p['preposition_E_share'],'water_id':p['water_id'],'operation_route':p['operation_route'],
       'packing':p['equipment_packing_policy'],'emission_Gt':emission(p)/1e12,'preposition_days':p['additional_preposition_upper_days'],
       'construction_delivery_days':p['generic_construction_delivery_upper_days'],'construction_ready_days':p['generic_construction_ready_days'],
       'extra_since_material_delivery_days':p['habitation_upper_days']-p['generic_construction_delivery_upper_days'],
       'incremental_budget_USD':cost(p)-cost(b),'initial_water_t':w['initial_lunar_water_t'],
       'features':p['features'],'water_power_kW':p['required_water_plant_power_kW'],'purchased_equipment':p['purchased_equipment_upper']}
water=[{k:w.get(k)for k in ['id','eta','feasible','reason','initial_lunar_water_t','reserve_t','processing_modules','plant_power_kW','fresh_tank_compartments','raw_tank_compartments','annual_R_flights','operating_E_fleet','annual_E_departures','operating_E_new_lift_t','operating_E_spare_hulls']}for w in W['fault']]
sensitivity=[{'id':c['point_id'],'group':c['group'],'value':c['parameter_value'],'feasible':c['integrated_feasible_policies'],
    'best':c['best_by_coefficient_scenario']['central'],'fastest_y':c['fastest_habitation_upper_years']}for c in S['cases']]
def readcsv(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
csvs={p.name:readcsv(p)for p in (RES/'supplemental').glob('*.csv')}
table=readcsv(RES/'论文组结果表.csv')
b=representatives['minimum_budget'];t=representatives['shortest_bound']
derived={'budget_increment_T':t['cost_T']-b['cost_T'],'budget_increment_pct':(t['cost_T']/b['cost_T']-1)*100,
 'time_reduction_y':b['years']-t['years'],'time_reduction_pct':(1-t['years']/b['years'])*100,
 'gross_water_t_day':W['inputs']['gross_service_t_day'],'gross_water_t_year':W['inputs']['gross_service_t_day']*365,
 'normal_loss_94_t_year':W['inputs']['gross_service_t_day']*.06*365,
 'normal_loss_98_t_year':W['inputs']['gross_service_t_day']*.02*365,
 'reserve_reduction_pct':(1-b['initial_water_t']/representatives['stock']['initial_water_t'])*100,
 'nominal_capacity_t_year':3*179000+10*250*125,'capacity_50year_t':50*(3*179000+10*250*125)}
def compare_csv(rel):
    a=readcsv(ROOT/'月球基地_编程组交付包_修订版/results'/rel);b=readcsv(RES/rel)
    if len(a)!=len(b):return {'path':rel,'rows_old':len(a),'rows_new':len(b),'pass':False}
    differences=[];numeric=0;ids=0
    for i,(ar,br)in enumerate(zip(a,b)):
        if ar.keys()!=br.keys():raise ValueError('CSV schema mismatch')
        for k,v in ar.items():
            nv=br[k]
            if v==nv:continue
            if 'id'in k.lower() or 'key'in k.lower() or 'source'in k.lower():ids+=1;continue
            try:
                x=float(v);y=float(nv);numeric+=1
                if not math.isclose(x,y,rel_tol=1e-9,abs_tol=1e-6):differences.append({'row':i,'field':k,'old':v,'new':nv})
            except ValueError:differences.append({'row':i,'field':k,'old':v,'new':nv})
    return {'path':rel,'rows':len(a),'changed_numeric_cells':numeric,'changed_id_cells':ids,'beyond_tolerance':differences,'pass':not differences,'abs_tol':1e-6,'rel_tol':1e-9}
comparisons=[compare_csv(x)for x in ['论文组结果表.csv','supplemental/q2_fault_attribution.csv','supplemental/q4_q5_joint_screening.csv','supplemental/q4_q5_joint_screening_custom.csv','supplemental/low_carbon_grid.csv','supplemental/high_carbon_grid.csv']]
facts={'run':load('run_record.json'),'default_key':key,'policy_count':len(pol),'construction_summary':J['construction_summary'],
 'fixed':base,'representatives':representatives,'water':water,'sensitivity':sensitivity,'supplemental':csvs,'paper_export':table,
 'derived':derived,'checks':A,'lp':LP,'physics':P['chosen_mission'],'physics_checks':P['checks'],
 'coefficient_definitions':J['cost_environment_definitions'],'capacity':J['fixed_capacity'],'csv_comparison':comparisons}
dump('report_facts.json',facts)
print(json.dumps({'construction':J['construction_summary'],'representatives':representatives,'derived':derived,'water':water,'sensitivity':sensitivity,
 'csv_compare':comparisons,'supplemental_schemas':{k:{'rows':len(v),'first':v[0]if v else None}for k,v in csvs.items()},'checks':A,'lp':LP},ensure_ascii=False,indent=2))
