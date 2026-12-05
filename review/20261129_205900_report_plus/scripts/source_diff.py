from pathlib import Path
import ast,difflib,hashlib,json
RUN=Path(__file__).resolve().parents[1];ROOT=RUN.parents[1]
rows=json.loads((RUN/'evidence/source_comparison.json').read_text(encoding='utf-8'))
out=[]
for row in rows:
    if not row['model_sha256'] or row['model_sha256']==row['program_sha256']:continue
    rel=Path(row['path']);a=(ROOT/'MCM_B_v9_建模/MCM_B_v9'/rel).read_text(encoding='utf-8-sig');b=(ROOT/'月球基地_编程组交付包_修订版/复跑程序'/rel).read_text(encoding='utf-8-sig')
    same_ast=ast.dump(ast.parse(a),include_attributes=False)==ast.dump(ast.parse(b),include_attributes=False)
    item={'path':str(rel),'same_normalized_text':a==b,'same_ast':same_ast,'diff':'\n'.join(difflib.unified_diff(a.splitlines(),b.splitlines(),fromfile='model',tofile='program',n=3))}
    out.append(item)
(RUN/'evidence/source_differences.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False,indent=2))
