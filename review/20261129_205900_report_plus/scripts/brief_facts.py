from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];f=json.loads((R/'evidence/report_facts.json').read_text(encoding='utf-8'))
for k in ['derived','csv_comparison','checks','lp']:print(k,json.dumps(f[k],ensure_ascii=False,indent=2))
print('water',json.dumps(f['water'],ensure_ascii=False))
print('sensitivity',json.dumps([{'id':x['id'],'value':x['value'],'feasible':x['feasible'],'best':{k:x['best'][k]for k in ['cost_USD','water_id','construction_E_share','preposition_E_share','habitation_upper_years','warehouse_capacity_t','water_power_kW']}if x['best'] else None}for x in f['sensitivity']],ensure_ascii=False))
for k,v in f['supplemental'].items():
    if 'grid'in k or 'custom'in k or 'fault'in k:print(k,json.dumps(v,ensure_ascii=False))
