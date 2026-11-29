from pathlib import Path
import argparse,collections,csv,hashlib,json,math,re,zipfile,xml.etree.ElementTree as ET
import fitz
AP=argparse.ArgumentParser();AP.add_argument('candidate');a=AP.parse_args()
RUN=Path(__file__).resolve().parents[1];ROOT=RUN.parents[1];E=RUN/'evidence'
D=RUN/'Lunar_Colony_Report_Plus.docx';PDF=RUN/'renders'/('Report_'+a.candidate+'.pdf')
F=json.loads((E/'report_facts.json').read_text(encoding='utf-8'));N={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
def val(x,key):return x.get('{'+N['w']+'}'+key)
def txt(x):return ''.join(n.text or''for n in x.iter()if n.tag in ['{'+N['w']+'}t','{'+N['m']+'}t'])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks=[]
def ck(name,okay,evidence):checks.append({'check':name,'pass':bool(okay),'evidence':evidence})
with zipfile.ZipFile(D)as z:
    core=ET.fromstring(z.read('docProps/core.xml'));cn={'dc':'http://purl.org/dc/elements/1.1/','cp':'http://schemas.openxmlformats.org/package/2006/metadata/core-properties','dcterms':'http://purl.org/dc/terms/'}
    corevalues={k:(core.find(k,cn).text or'')for k in ['dc:title','dc:creator','cp:lastModifiedBy','dcterms:created','dcterms:modified']}
    ck('Accurate new-artifact metadata without default template or profile name',corevalues['dc:title'].startswith('Lunar Colony')and corevalues['dcterms:created'].startswith('2026-11-29')and not corevalues['dc:creator']and not corevalues['cp:lastModifiedBy'],corevalues)
    names=z.namelist();xmls={n:ET.fromstring(z.read(n))for n in names if n.endswith('.xml')and n.startswith('word/')}
    doc=xmls['word/document.xml'];text=txt(doc)
    counts={tag:sum(len(x.findall('.//w:'+tag,N))for x in xmls.values())for tag in ['commentRangeStart','commentRangeEnd','commentReference','ins','del','moveFrom','moveTo','pPrChange','rPrChange','tblPrChange','sectPrChange']}
    ck('No comment parts, anchors or relationships',not any('comment'in n.lower()for n in names)and all(counts[k]==0 for k in ['commentRangeStart','commentRangeEnd','commentReference'])and not any(b'comments'in z.read(n)for n in names if n.endswith('.rels')),{'counts':counts,'parts':[n for n in names if'comment'in n.lower()]})
    ck('No unresolved tracked revisions',all(v==0 for k,v in counts.items()if'comment'not in k.lower()),counts)
    forbidden=re.findall(r'[\u4e00-\u9fff]|\bTODO\b|\bTBD\b|Contents will be generated|Optimizing Agricultural|December 15, 2025|Codex|OpenAI|prompt|[A-Z]:[\\/]|/Users/',text)
    ck('English clean text without placeholders or local paths',not forbidden,forbidden)
    bm=[val(n,'name')for n in doc.findall('.//w:bookmarkStart',N)];bi=[val(n,'id')for n in doc.findall('.//w:bookmarkStart',N)]
    refs=[]
    instrs=[''.join(x.itertext()).strip()for x in doc.findall('.//w:instrText',N)]
    for code in instrs:
        m=re.match(r'REF\s+(\S+)',code)
        if m:refs.append(m.group(1))
    ck('Unique bookmark names and resolved REF targets',len(bm)==len(set(bm))and all(n in bm for n in refs),{'bookmarks':len(bm),'unique':len(set(bm)),'missing':[r for r in refs if r not in bm]})
    seqs={kind:sum(bool(re.match(r'SEQ\s+'+kind+r'\b',x))for x in instrs)for kind in ['Equation','Table','Figure']}
    ck('Object and numbering completeness',seqs=={'Equation':18,'Table':13,'Figure':5}and len(doc.findall('.//w:drawing',N))==5,{'sequences':seqs,'native_math_total':len(doc.findall('.//m:oMath',N)),'drawings':len(doc.findall('.//w:drawing',N)),'tables':len(doc.findall('.//w:tbl',N))})
    ck('Editable equations remain native OMML',len(doc.findall('.//m:oMath',N))>=18,{'display_equations':18,'all_math_objects':len(doc.findall('.//m:oMath',N))})
    for i,s in enumerate(doc.findall('.//w:sectPr',N),1):
        size=s.find('w:pgSz',N);margin=s.find('w:pgMar',N)
        okay=abs(int(val(size,'w'))-11906)<=2 and abs(int(val(size,'h'))-16838)<=2 and all(int(val(margin,side))==1440 for side in ['top','bottom','left','right'])
        ck('A4 and 2.54 cm margins section '+str(i),okay,{'size':size.attrib,'margins':margin.attrib})
    styles=xmls['word/styles.xml'];normal=next(x for x in styles.findall('w:style',N)if val(x,'styleId')=='Normal')
    font=normal.find('w:rPr/w:rFonts',N);size=normal.find('w:rPr/w:sz',N);spacing=normal.find('w:pPr/w:spacing',N)
    ck('Normal style TNR 12 double',val(font,'ascii')=='Times New Roman'and val(size,'val')=='24'and val(spacing,'line')=='480',{'font':font.attrib,'size':size.attrib,'spacing':spacing.attrib})
    tbls=doc.findall('.//w:tbl',N)
    cells=[[[txt(c)for c in tr.findall('w:tc',N)]for tr in tb.findall('w:tr',N)]for tb in tbls]
    expected=[]
    for r in F['construction_summary']:expected.append(['Ideal'if r['mode']=='ideal'else'Fault',r['route'],f"{100*r['E_share']:.2f}%",f"{r['delivery_upper_years']:,.2f}",f"{r['scenario_cost_USD']/1e12:.3f}"])
    ck('Final Q1 table agrees with raw batch',cells[1][1:]==expected,{'expected':expected,'actual':cells[1][1:]})
    r=F['representatives'];expected5=[]
    for key,label in [('minimum_budget','Minimum budget'),('shortest_bound','Shortest bound'),('stock','Stock only')]:
        p=r[key];expected5.append([label,f"{p['preposition_days']:,.0f}"if key!='stock'else f"{p['preposition_days']:,.2f}",f"{p['incremental_budget_USD']/1e9:,.2f}",f"{p['extra_since_material_delivery_days']:,.2f}"])
    ck('Final Q3 incremental table agrees with unrounded raw differences',cells[4][1:]==expected5,{'expected':expected5,'actual':cells[4][1:]})
    ck('Zero-feasible high-carbon case retained',cells[6][-1]==['High carbon','0','—','—','—'],cells[6])
    ck('Every table repeats its header',all(tb.find('w:tr/w:trPr/w:tblHeader',N)is not None for tb in tbls),len(tbls))
    ck('All six bibliography sources used',all(x in text for x in ['COMAP, 2026','Houts et al. (2019)','JPL','Le Boudec & Thiran, 2001','NASA Glenn Research Center, n.d.','Peet, 2020'])and 'Wikipedia'not in text,{'expected_sources':6})
pdf=fitz.open(PDF);alltext='\n'.join(page.get_text()for page in pdf)
headings={}
for i,page in enumerate(pdf):
    lines=[x.strip()for x in page.get_text().splitlines()]
    for title in ['Abstract','Contents','Agency Letter','References','Appendix A Certificate details']:
        if title in lines:headings[title]=i+1
counted=list(range(headings['Abstract'],headings['References']))
letterpages=list(range(headings['Agency Letter'],headings['References']))
ck('Strict course page count including abstract TOC and letter',len(counted)<=25,{'counted_physical_pages':counted,'counted_pages':len(counted),'cover_excluded':[1],'references_begin':headings['References'],'appendix_begin':headings['Appendix A Certificate details']})
ck('Agency Letter is exactly one page',len(letterpages)==1,{'physical_pages':letterpages,'logical_page':headings['Agency Letter']-1})
ck('References about one to two pages',1<=headings['Appendix A Certificate details']-headings['References']<=2,{'pages':headings['Appendix A Certificate details']-headings['References']})
ck('No Word reference errors in rendered pages','Error!'not in alltext and 'Reference source not found'not in alltext and '错误!'not in alltext,{'error_occurrences':alltext.count('Error!')})
ck('All PDF pages A4',all(abs(p.rect.width-595.3)<1 and abs(p.rect.height-841.9)<1 for p in pdf),{'page_count':len(pdf)})
nonmath=[];fontcounts=collections.Counter();edge=[];blank=[]
for i,page in enumerate(pdf):
    if len(page.get_text().strip())<45:blank.append(i+1)
    for b in page.get_text('dict')['blocks']:
        for line in b.get('lines',[]):
            for s in line['spans']:
                fontcounts[(s['font'],round(s['size'],2))]+=len(s['text'])
                if not fitz.Rect(page.rect).contains(fitz.Rect(s['bbox'])):edge.append({'page':i+1,'span':s['text'],'bbox':s['bbox']})
                if 'Cambria'not in s['font']and not('TimesNewRoman'in s['font']and abs(s['size']-12)<.1):nonmath.append({'page':i+1,'text':s['text'],'font':s['font'],'size':s['size']})
ck('Rendered ordinary text is TNR 12',not nonmath,{'exceptions':nonmath,'math_font_note':'Native math uses Cambria Math with normal automatic subscript scaling; chart text remains in embedded scientific figures.'})
ck('No PDF-page text overflow or blank page',not edge and not blank,{'outside_page':edge,'blank_pages':blank})
sources=json.loads((E/'original_files_start.json').read_text(encoding='utf-8'));changes=[]
for row in sources:
    path=ROOT/row['path'];actual=sha(path)if path.exists()else None
    if actual!=row['sha256']:changes.append({'path':row['path'],'before':row['sha256'],'after':actual})
ck('Original files unchanged',not changes,{'files_checked':len(sources),'changes':changes})
out={'candidate':a.candidate,'docx_sha256':sha(D),'pdf_sha256':sha(PDF),'total_pdf_pages':len(pdf),'counted_pages':len(counted),'letter_physical_page':headings['Agency Letter'],
 'references_physical_page':headings['References'],'appendix_physical_page':headings['Appendix A Certificate details'],
 'checks':checks,'machine_all_pass':all(c['pass']for c in checks),'visual_status':'PENDING_FULL_PAGE_INSPECTION','independent_review_status':'PENDING',
 'font_inventory':[{'font':f,'size':s,'chars':n}for(f,s),n in fontcounts.items()]}
(E/('qc_'+a.candidate+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
(E/'original_files_after.json').write_text(json.dumps({'checked':len(sources),'changes':changes,'manifest':sources},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'candidate':a.candidate,'all_machine_pass':out['machine_all_pass'],'pages':len(pdf),'counted_pages':len(counted),'letter_page':headings['Agency Letter'],'docx_sha256':out['docx_sha256'],'failed':[c['check']for c in checks if not c['pass']],'fonts':out['font_inventory']},ensure_ascii=False))
if not out['machine_all_pass']:raise SystemExit(1)
