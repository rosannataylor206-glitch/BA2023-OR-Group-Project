from pathlib import Path
import csv,hashlib,json,math,time
RUN=Path(__file__).resolve().parents[1];R=RUN/'isolated/program/results';E=RUN/'evidence'
start=time.perf_counter()
J=json.loads((R/'joint_v9.json').read_text(encoding='utf-8'));F=json.loads((E/'report_facts.json').read_text(encoding='utf-8'));W=json.loads((R/'water_v9.json').read_text(encoding='utf-8'))
checks=[]
def ck(name,ok,evidence):
    checks.append({'check':name,'pass':bool(ok),'evidence':evidence})
def near(a,b):return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-7)
ck('Gross daily and annual service demand',near(962*1.2,W['inputs']['gross_service_t_day'])and near(962*1.2*365,421356),{'G':962*1.2,'annual':962*1.2*365})
for eta,expected in [(.94,25281.36),(.98,8427.12)]:ck(f'Net loss eta={eta}',near((1-eta)*962*1.2*365,expected),{'computed':(1-eta)*962*1.2*365})
stock=next(x for x in W['fault']if x['id']=='stock_all');we=next(x for x in W['fault']if x['id']=='recycle_0.98_E_every2days')
ck('Full-year pre-stock including isolated compartment loss',near(stock['initial_lunar_water_t'],962*1.2*365+1000),stock['initial_lunar_water_t'])
G=W['inputs']['gross_service_t_day'];P=365;rp=W['inputs']['common_fault_days']+W['inputs']['processor_only_fault_days'];s=1;k=25;eta=.98
n=s+math.ceil(eta*G*P/(k*(P-rp)))
ck('Processor module sizing for minimum-budget water design',n==we['processing_modules']==48,{'independent_modules':n,'processing_outage_days':rp,'remaining_capacity_t_day':(n-s)*k})
nf=math.ceil((we['reserve_t']+G)/1000)+1;nr=math.ceil(G*(rp+1)/1000)+1
ck('Separate fresh and raw tank capacities',nf==we['fresh_tank_compartments']==23 and nr==we['raw_tank_compartments']==14,{'fresh':nf,'raw':nr})
ck('Incremental installed hardware and power',near(n*20,960)and near((nf+nr)*10,370)and near(n*100,4800),{'processor_t':n*20,'tank_t':(nf+nr)*10,'working_power_units':math.ceil(n*100/40),'spare_power_units':1,'power_dry_t':(math.ceil(n*100/40)+1)*6})
ck('Packed usable-water fraction is separately applied',near(103.618/125,W['packed_water_fraction'])and near(we['initial_lunar_packed_t']*W['packed_water_fraction'],we['initial_lunar_water_t']),{'fraction':103.618/125,'initial_packed_t':we['initial_lunar_packed_t']})
ck('Fifty-year capacity relaxation',50*(3*179000+10*250*125)==42475000<100000000,{'annual_t':849500,'fifty_year_t':42475000,'minimum_relaxed_years':100000000/849500})
default=[x for x in J['candidates']if x['mode']=='fault'and x['mission_key']==J['default_mission_key']]
ck('Main fault/default finite catalogue count',len(default)==2904,len(default))
for row in J['construction_summary']:
    source=next(x for x in J['construction_baselines']if x['id']==row['policy_id'])
    ck('Construction summary '+row['mode']+' '+row['route'],near(row['delivery_upper_years'],source['generic_construction_delivery_upper_days']/365)and near(row['scenario_cost_USD'],source['scenarios']['central']['cost_usd']),{'days':source['generic_construction_delivery_upper_days'],'cost_USD':source['scenarios']['central']['cost_usd']})
fixed=F['fixed'];di=fixed['fault_0.3']['days']-fixed['ideal_0.3']['days'];pct=di/fixed['ideal_0.3']['days']*100
ck('Fixed 30 percent fault comparison before rounding',di==15354 and round(di/365,2)==42.07 and round(pct,2)==15.68,{'difference_days':di,'difference_years':di/365,'percentage':pct})
defs=J['cost_environment_definitions'];C=defs['cost_coefficients'];ENV=defs['environment_coefficients'];SC=defs['scenarios']
mapping={'earth_electricity_USD_kWh':('E_energy_kWh',1),'lift_nonenergy_USD_kg':('E_new_lift_t',1000),'E_propellant_procurement_USD_kg':('E_propellant_t',1000),'R_flight_services_USD':('R_launches',1),'E_hull_manufacture_USD':('E_hulls_initial',1),'E_flight_overhaul_USD':('E_flights',1),'water_module_manufacture_USD':('water_modules',1),'tank_manufacture_USD':('tanks',1),'lunar_electricity_USD_kWh':('lunar_energy_kWh',1),'lunar_power_capacity_USD_kW':('lunar_power_capacity_kW',1),'warehouse_capacity_USD_t':('warehouse_capacity_t',1),'receiving_slot_capacity_USD':('lunar_receiving_slots',1),'harbour_annual_upkeep_USD':('harbour_service_years',1),'R_site_annual_upkeep_USD':('R_site_service_years',1),'E_hull_annual_upkeep_USD':('hull_service_years',1),'warehouse_annual_upkeep_USD_t':('warehouse_t_years',1),'receiving_slot_annual_upkeep_USD':('receiving_slot_years',1)}
maxrel=0;maxabs=0;emaxrel=0;records=0
for p in J['candidates']:
    f=p['features']
    for scenario,saved in p['scenarios'].items():
        overrides=SC[scenario];coef={key:overrides.get(key,v['central'])for key,v in C.items()}
        value=sum(coef[key]*f[field]*scale for key,(field,scale)in mapping.items())
        err=abs(value-saved['cost_usd']);maxabs=max(maxabs,err);maxrel=max(maxrel,err/max(1,abs(saved['cost_usd'])))
        ec={key:overrides.get(key,v['central'])for key,v in ENV.items()}
        ev=(ec['earth_grid_CO2_kg_kWh']*f['E_energy_kWh']+(ec['R_direct_launch_CO2_kg']+ec['R_upstream_CO2_proxy_kg'])*f['R_launches']+ec['E_propellant_production_CO2_proxy_kg_kg']*f['E_propellant_t']*1000+ec['lunar_energy_upstream_CO2_proxy_kg_kWh']*f['lunar_energy_kWh'])
        emaxrel=max(emaxrel,abs(ev-saved['CO2proxy_kg'])/max(1,abs(saved['CO2proxy_kg'])));records+=1
ck('Independent complete-catalogue budget dot products',maxrel<=1e-12,{'records':records,'max_abs_USD':maxabs,'max_relative_error':maxrel,'relative_tolerance':1e-12})
ck('Independent complete-catalogue emissions dot products',emaxrel<=1e-12,{'records':records,'max_relative_error':emaxrel,'relative_tolerance':1e-12})
for scenario,file,expected in [('central','q4_q5_joint_screening_custom.csv',251),('low_carbon_grid','low_carbon_grid.csv',528),('high_carbon_grid','high_carbon_grid.csv',0)]:
    with (R/'supplemental'/file).open(encoding='utf-8-sig',newline='')as stream:rows=list(csv.DictReader(stream))
    row=next(x for x in rows if near(float(x['emissions_cap_Gt_CO2e_proxy']),2.81))
    eligible=[p for p in default if p['habitation_upper_days']<=350*365 and p['scenarios'][scenario]['CO2proxy_kg']<=2.81e12]
    good=len(eligible)==int(row['joint_eligible_count'])==expected
    if eligible:good=good and near(min(p['scenarios'][scenario]['cost_usd']for p in eligible),float(row['selected_budget_USD']))
    ck('Same-constraint grid screen '+scenario,good,{'independent_count':len(eligible),'expected':expected,'deadline_y':350,'cap_Gt':2.81})
ck('Supplemental six-table replay comparison',all(x['pass']for x in F['csv_comparison']),F['csv_comparison'])
for name,row in F['representatives'].items():
    p=next(p for p in default if p['id']==row['id'])
    ck('Habitation staging identity '+name,near(p['generic_construction_ready_days']+p['additional_preposition_upper_days'],p['habitation_upper_days']),{'habitation_days':p['habitation_upper_days'],'ready_days':p['generic_construction_ready_days'],'preposition_days':p['additional_preposition_upper_days']})
out={'method':'Separate standard-library calculations; no project modules imported. Main run project-supplied verification is recorded separately.','checks':checks,'passed':sum(c['pass']for c in checks),'total':len(checks),'all_pass':all(c['pass']for c in checks),'seconds':time.perf_counter()-start,'raw_joint_sha256':hashlib.sha256((R/'joint_v9.json').read_bytes()).hexdigest()}
(E/'independent_numeric_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in out.items()if k!='checks'},ensure_ascii=False))
if not out['all_pass']:raise SystemExit(1)
