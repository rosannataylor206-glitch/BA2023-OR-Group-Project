from pathlib import Path
from copy import deepcopy
import hashlib,json,re,zipfile
from lxml import etree
from docx import Document
from docx.shared import Cm,Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH,WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION_START
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

RUN=Path(__file__).resolve().parents[1];ROOT=RUN.parents[1];E=RUN/'evidence';PROG=RUN/'isolated/program'
F=json.loads((E/'report_facts.json').read_text(encoding='utf-8'))
NUM=json.loads((E/'independent_numeric_checks.json').read_text(encoding='utf-8'))
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
PARENT=ROOT/'XZY修改report版/Lunar_Colony_Report_With_Comments (1).docx'
with zipfile.ZipFile(PARENT)as z:PX=etree.fromstring(z.read('word/document.xml'))
SOURCE_MATH=PX.findall('.//m:oMath',NS)
doc=Document();anchors={};body_records=[];counter={'bookmark':0,'table':0,'figure':0,'equation':0}

def set_font(style,name='Times New Roman',size=12,bold=False):
    style.font.name=name;style.font.size=Pt(size);style.font.bold=bold;style.font.color.rgb=RGBColor(0,0,0)
    rpr=style.element.get_or_add_rPr();rfonts=rpr.find(qn('w:rFonts'))
    if rfonts is None:rfonts=OxmlElement('w:rFonts');rpr.insert(0,rfonts)
    for key in ['ascii','hAnsi','eastAsia','cs']:rfonts.set(qn('w:'+key),name)
    for key in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
        if qn('w:'+key)in rfonts.attrib:del rfonts.attrib[qn('w:'+key)]
    style.paragraph_format.line_spacing=2;style.paragraph_format.space_after=Pt(0)

for st in ['Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3','Caption','Header','Footer','TOC 1','TOC 2','TOC Heading']:
    if st not in doc.styles:doc.styles.add_style(st,1)
    set_font(doc.styles[st],bold=st in ['Title','Heading 1','Heading 2','Heading 3','TOC Heading'])
for st in ['Heading 1','Heading 2','Heading 3']:
    doc.styles[st].paragraph_format.space_before=Pt(8);doc.styles[st].paragraph_format.space_after=Pt(0)
    doc.styles[st].paragraph_format.keep_with_next=True
doc.styles['Normal'].paragraph_format.widow_control=True
doc.styles['Caption'].paragraph_format.keep_with_next=False
for sec in doc.sections:
    sec.page_width=Cm(21);sec.page_height=Cm(29.7)
    sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Cm(2.54)
    sec.header_distance=sec.footer_distance=Cm(1.27)
doc.core_properties.title='Lunar Colony Construction and First Year Water Supply'
doc.core_properties.subject='Conditional transport and water decisions under declared capacity and disruption scenarios'
doc.core_properties.author='';doc.core_properties.last_modified_by=''
doc.core_properties.comments='';doc.core_properties.keywords=''
settings=doc.settings.element
update=OxmlElement('w:updateFields');update.set(qn('w:val'),'true');settings.append(update)

def field(p,code,value=''):
    r=OxmlElement('w:r');begin=OxmlElement('w:fldChar');begin.set(qn('w:fldCharType'),'begin');r.append(begin);p._p.append(r)
    r=OxmlElement('w:r');instr=OxmlElement('w:instrText');instr.set(qn('xml:space'),'preserve');instr.text=' '+code+' ';r.append(instr);p._p.append(r)
    r=OxmlElement('w:r');sep=OxmlElement('w:fldChar');sep.set(qn('w:fldCharType'),'separate');r.append(sep);p._p.append(r)
    p.add_run(str(value))
    r=OxmlElement('w:r');end=OxmlElement('w:fldChar');end.set(qn('w:fldCharType'),'end');r.append(end);p._p.append(r)
def bookmark(p,name):
    counter['bookmark']+=1;bid=str(counter['bookmark'])
    a=OxmlElement('w:bookmarkStart');a.set(qn('w:id'),bid);a.set(qn('w:name'),name)
    b=OxmlElement('w:bookmarkEnd');b.set(qn('w:id'),bid)
    p._p.insert(0,a);p._p.append(b)
def p(text='',style=None,align=None,keep=False,record=True):
    para=doc.add_paragraph(style=style)
    if align is not None:para.alignment=align
    para.paragraph_format.keep_with_next=keep
    # Only numbered cross-references use fields; content stays editable.
    for i,s in enumerate(re.split(r'(\[\[(?:Eq|Tab|Fig)\d+\]\])',text)):
        m=re.fullmatch(r'\[\[((?:Eq|Tab|Fig)\d+)\]\]',s)
        if m:field(para,'REF '+m.group(1)+' \\h',re.search(r'\d+',m.group(1)).group())
        else:append_text(para,s)
    if record:body_records.append({'type':'paragraph','text':text})
    return para
def h(text,level=1,anchor=None):
    a=p(text,'Heading '+str(level),keep=True)
    if anchor:bookmark(a,anchor);anchors[anchor]=text
    body_records.append({'type':'heading','text':text,'anchor':anchor})
    return a
def pagebreak():doc.add_page_break()
def caption(kind,title):
    key='table'if kind=='Table'else'figure';counter[key]+=1;n=counter[key]
    para=p('',style='Caption',record=False);para.add_run(kind+' ')
    mark='Tab'+str(n)if key=='table'else'Fig'+str(n)
    counter['bookmark']+=1;bid=str(counter['bookmark'])
    b=OxmlElement('w:bookmarkStart');b.set(qn('w:id'),bid);b.set(qn('w:name'),mark);para._p.append(b)
    field(para,'SEQ '+kind+' \\* ARABIC',n)
    e=OxmlElement('w:bookmarkEnd');e.set(qn('w:id'),bid);para._p.append(e)
    para.add_run('. '+title)
    if kind=='Table':para.paragraph_format.keep_with_next=True
    body_records.append({'type':'caption','kind':kind,'n':n,'text':title})
    return n
def table(headers,rows,widths,title,note=''):
    n=caption('Table',title)
    t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    pr=t._tbl.tblPr;borders=OxmlElement('w:tblBorders')
    for name in ['top','left','bottom','right','insideH','insideV']:
        b=OxmlElement('w:'+name);b.set(qn('w:val'),'single');b.set(qn('w:sz'),'4');b.set(qn('w:color'),'D9D9D9');borders.append(b)
    pr.append(borders)
    for i,w in enumerate(widths):t.columns[i].width=Cm(w)
    repeat=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for ri,data in enumerate([headers,*rows]):
        row=t.rows[0]if ri==0 else t.add_row()
        trpr=row._tr.get_or_add_trPr();cant=OxmlElement('w:cantSplit');trpr.append(cant)
        for ci,text in enumerate(data):
            c=row.cells[ci];c.width=Cm(widths[ci]);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tcpr=c._tc.get_or_add_tcPr();mar=OxmlElement('w:tcMar')
            for name,val in [('top',45),('bottom',45),('left',65),('right',65)]:
                item=OxmlElement('w:'+name);item.set(qn('w:w'),str(val));item.set(qn('w:type'),'dxa');mar.append(item)
            tcpr.append(mar)
            para=c.paragraphs[0];para.paragraph_format.line_spacing=2;para.paragraph_format.space_after=Pt(0)
            numeric=ri>0 and ci>0 and bool(re.fullmatch(r'[\d\s.,%/×⁰¹²³⁴⁵⁶⁷⁸⁹eE+−—-]+',str(text)))
            para.alignment=WD_ALIGN_PARAGRAPH.LEFT if ci==0 else(WD_ALIGN_PARAGRAPH.RIGHT if numeric else WD_ALIGN_PARAGRAPH.CENTER)
            append_text(para,str(text))
            for r in para.runs:r.font.name='Times New Roman';r.font.size=Pt(12);r.bold=ri==0
            if ri==0:para.paragraph_format.keep_with_next=True
            if ri==0:
                shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E8EDF2');tcpr.append(shade)
    spacer=p('',record=False);spacer.paragraph_format.line_spacing=Pt(1);spacer.paragraph_format.space_after=Pt(1)
    if note:
        spacer.paragraph_format.keep_with_next=True
        for cell in t.rows[-1].cells:
            for para in cell.paragraphs:para.paragraph_format.keep_with_next=True
        p('Note. '+note)
    body_records.append({'type':'table','n':n,'headers':headers,'rows':rows,'title':title})
    return t
def figure(file,title,width=15.0,note=''):
    path=PROG/'figures'/file
    para=p('',align=WD_ALIGN_PARAGRAPH.CENTER,keep=True,record=False)
    para.add_run().add_picture(str(path),width=Cm(width))
    n=caption('Figure',title)
    if note:p('Note. '+note)
    body_records.append({'type':'figure','n':n,'file':str(path.relative_to(RUN)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    return n

# Native OMML helpers. The first eight parent equations are preserved; new
# equations use actual fraction, script, delimiter and summation structures.
def mr(text,roman=False):
    e=OxmlElement('m:r');rp=OxmlElement('m:rPr')
    if roman:
        sty=OxmlElement('m:sty');sty.set(qn('m:val'),'p');rp.append(sty)
    e.append(rp);wp=OxmlElement('w:rPr');fonts=OxmlElement('w:rFonts');fonts.set(qn('w:ascii'),'Cambria Math');fonts.set(qn('w:hAnsi'),'Cambria Math');wp.append(fonts)
    sz=OxmlElement('w:sz');sz.set(qn('w:val'),'24');wp.append(sz);e.append(wp)
    t=OxmlElement('m:t');t.set(qn('xml:space'),'preserve');t.text=text;e.append(t);return e
def seq(*items):
    result=[]
    for item in items:
        if isinstance(item,str):result.append(mr(item))
        elif isinstance(item,list):result.extend(item)
        else:result.append(item)
    return result
def wrap(tag,items):
    x=OxmlElement('m:'+tag)
    for i in seq(items):x.append(i)
    return x
def sub(base,index):
    x=OxmlElement('m:sSub');x.append(wrap('e',seq(base)))
    idx=seq(index)
    if isinstance(index,str) and len(index)>1:idx=[mr(index,True)]
    x.append(wrap('sub',idx));return x
def sup(base,index):
    x=OxmlElement('m:sSup');x.append(wrap('e',seq(base)));x.append(wrap('sup',seq(index)));return x
def frac(top,bottom):
    x=OxmlElement('m:f');x.append(wrap('num',seq(top)));x.append(wrap('den',seq(bottom)));return x
def delim(items,left='(',right=')'):
    x=OxmlElement('m:d');pr=OxmlElement('m:dPr')
    for tag,value in [('begChr',left),('endChr',right)]:v=OxmlElement('m:'+tag);v.set(qn('m:val'),value);pr.append(v)
    x.append(pr);x.append(wrap('e',seq(items)));return x
def summation(items,index='k'):
    x=OxmlElement('m:nary');pr=OxmlElement('m:naryPr');ch=OxmlElement('m:chr');ch.set(qn('m:val'),'∑');pr.append(ch)
    loc=OxmlElement('m:limLoc');loc.set(qn('m:val'),'subSup');pr.append(loc);sh=OxmlElement('m:supHide');sh.set(qn('m:val'),'1');pr.append(sh);x.append(pr)
    x.append(wrap('sub',seq(index)));x.append(wrap('sup',[]));x.append(wrap('e',seq(items)));return x
def array(lines):
    x=OxmlElement('m:eqArr')
    for line in lines:x.append(wrap('e',seq(line)))
    return x
def limit(base,condition):
    x=OxmlElement('m:limLow');x.append(wrap('e',seq(base)));x.append(wrap('lim',seq(condition)));return x
def equation(items=None,source=None,number=None,rename_service=False,label=None):
    n=number or counter['equation']+1;counter['equation']=max(counter['equation'],n)
    para=p('',record=False);para.paragraph_format.keep_together=True
    para.paragraph_format.tab_stops.add_tab_stop(Cm(15.8),WD_ALIGN_PARAGRAPH.RIGHT)
    math=deepcopy(SOURCE_MATH[source])if source is not None else OxmlElement('m:oMath')
    for tag in ['bookmarkStart','bookmarkEnd','commentRangeStart','commentRangeEnd','commentReference']:
        for old in list(math.findall('.//w:'+tag,NS)):
            old.getparent().remove(old)
    if source is None:
        for item in seq(items):math.append(item)
    if rename_service:
        for node in math.findall('.//m:t',NS):
            if node.text=='j':node.text='i'
    # Standardize the mathematical text size without changing its structure.
    for run in math.findall('.//m:r',NS):
        rp=run.find(qn('w:rPr'))
        if rp is None:rp=OxmlElement('w:rPr');run.insert(0,rp)
        size=rp.find(qn('w:sz'))
        if size is None:size=OxmlElement('w:sz');rp.append(size)
        size.set(qn('w:val'),'24')
    for rp in math.findall('.//w:rPr',NS):
        for tag in ['sz','szCs']:
            val=rp.find(qn('w:'+tag))
            if val is None:val=OxmlElement('w:'+tag);rp.append(val)
            val.set(qn('w:val'),'24')
    para._p.append(math);para.add_run('\t(')
    counter['bookmark']+=1;bid=str(counter['bookmark']);name='Eq'+str(n)
    b=OxmlElement('w:bookmarkStart');b.set(qn('w:id'),bid);b.set(qn('w:name'),name);para._p.append(b)
    field(para,'SEQ Equation \\* ARABIC',n)
    end=OxmlElement('w:bookmarkEnd');end.set(qn('w:id'),bid);para._p.append(end);para.add_run(')')
    linear=''.join(math.itertext())
    body_records.append({'type':'equation','n':n,'source_parent_math':source,'label':label,'linear':linear})
    return para

INLINE_NAMES=['Δv_T','Δv_L','B_T','B_L','χ_T','χ_L','M_L','T_path','H_E','H_R','Q_E','Q_R','Q_w','p_w','G_z','r_z','K_z','k_mod','s_mod','n_mod','R_cap','R_proc','R_c','R_p','R₀','J_tank','D_hab','T_hab','E_proxy','E_Earth','E_lunar','m_Eprop','N_R','S_w','T_lift','T_climber','T_return','M_E','M_R','m_rx','h_rx','H_op','H_ext','b_Rcap','b_Jtank','b_J','b_Brx','a_E','a_R','b_E','b_R','f_k','c_k','N_fresh','N_raw','e_E','e_L','e_R','u_R','e_P','r_E','n_site','B_rx','B_q']
INLINE_RE=re.compile(r'(?<![A-Za-z0-9_])('+ '|'.join(re.escape(x)for x in sorted(INLINE_NAMES,key=len,reverse=True))+r')(?![A-Za-z0-9_])')
def append_text(para,text):
    cursor=0
    for match in INLINE_RE.finditer(text):
        if match.start()>cursor:para.add_run(text[cursor:match.start()])
        name=match.group()
        if '_'in name:
            base,index=name.split('_',1);math=OxmlElement('m:oMath');math.append(sub(base,index));para._p.append(math)
        else:para.add_run(name)
        cursor=match.end()
    if cursor<len(text):para.add_run(text[cursor:])

# Working cover: personal and course identity fields are explicitly deferred
# by the user's subsequent instruction, rather than fabricated or filled in.
p('',record=False);p('',record=False);p('',record=False)
p('Lunar Colony Construction and First Year Water Supply','Title',WD_ALIGN_PARAGRAPH.CENTER)
p('Transport Capacity Water Security and Conditional Decisions','Subtitle',WD_ALIGN_PARAGRAPH.CENTER)
p('Operations Research Group Project',align=WD_ALIGN_PARAGRAPH.CENTER)
p('29 November 2026',align=WD_ALIGN_PARAGRAPH.CENTER)
sec=doc.add_section(WD_SECTION_START.NEW_PAGE)
sec.header.is_linked_to_previous=False;sec.footer.is_linked_to_previous=False
head=sec.header.paragraphs[0];head.alignment=WD_ALIGN_PARAGRAPH.RIGHT;head.add_run('Lunar Colony Construction and Water Supply')
foot=sec.footer.paragraphs[0];foot.alignment=WD_ALIGN_PARAGRAPH.CENTER;field(foot,'PAGE','1')
pg=OxmlElement('w:pgNumType');pg.set(qn('w:start'),'1');sec._sectPr.append(pg)

h('Abstract',anchor='Abstract')
p('We compare elevator-assisted, direct-rocket and mixed transport for a 100,000-person lunar colony requiring 100 million tonnes of general construction material. A deterministic model connects idealized mission mass ratios, disruption-limited service, integer delivery certificates and first-year water inventories. Finite enumeration then compares coherent construction and supply policies by undiscounted scenario budget, a sufficient habitation-time upper bound and an operating-emissions proxy.')
p('Under the adopted three-harbour capacity scenario, the smallest ideal construction bounds are 320.12 years for rockets, 893.76 years for the elevator chain and 235.77 years for a selected mixed route. At a fixed 30% elevator share, declared faults increase the construction bound by 42.07 years, or 15.68%. The planning water demand is 1,154.4 tonnes/day. A certified 98% recycling design starts with 21,654.4 tonnes of usable water, compared with 422,356 tonnes for full-year pre-storage, while requiring treatment, power and reliable replenishment.')
p('Within the 2,904 default fault-supported candidates, the central minimum budget is USD 67.643 trillion with a 1,036.30-year habitation bound; the shortest bound is 303.99 years at USD 85.384 trillion. A common 350-year deadline and 2.81 Gt emissions-proxy cap leave 251, 528 and zero candidates under central, low-carbon and high-carbon grid coefficients. These results support conditional selection and expose the need to reassess capacity before committing to a deadline measured in decades. The capacity interpretation, external ready services and constant future technology remain explicit scenario conditions.')
pagebreak()
h('Contents',anchor='Contents')
toc=p('',record=False);field(toc,'TOC \\o "1-1" \\h \\z \\u','Contents will be generated from document headings.')
pagebreak()

h('1 Introduction and decision problem',anchor='S1')
p('The Moon Colony Management Agency must deliver approximately 100 million metric tonnes of material for 100,000 residents, starting in 2050 after the elevator system is built (COMAP, 2026, pp. 1–2). Its business decision is how to allocate transport and supporting resources while reconciling budget, delivery commitments, first-year water security and environmental limits.')
p('Elevator-assisted route E lifts cargo to an apex and uses a reusable tug–lander chain; route R launches directly from ground sites. Their net throughput, propulsion mass and supporting assets differ. Water creates a coupled choice: pre-storage avoids operating resupply, whereas recycling reduces initial water but requires treatment, power, isolation and replenishment. Construction time alone cannot select the complete programme.')
p('Q1 compares three routes on cost and time. Q2 separates fixed-allocation fault effects from reselection. Q3 connects water use, reserves and extra preparation; Q4 screens budgets under emissions-proxy limits. Section 6 interprets these results for management, and the one-page Agency Letter answers Q5.')

h('2 Data assumptions and variables',anchor='S2')
h('2.1 Input identities and preparation',2,anchor='S21')
p('Inputs are problem quantities, published physical constants or declared design scenarios; evaluated policies are derived outputs. Construction and habitation bounds, budget, water reserves and emissions proxy are conditional responses to capacities and decisions. With no future operating observations, they are not statistically estimated dependent variables.')
table(['Input','Adopted value','Identity'],[
 ['General construction; population','100 Mt; 100,000','Problem quantities'],
 ['Elevator sources','3 harbours','Problem architecture'],
 ['Gross lift','179,000 t/harbour/year','Adopted per-harbour scenario'],
 ['Ground transport','10 sites; 125 t/flight','All listed sites; payload chosen within 100–150 t'],
 ['Ground opportunities','250/site/year','Balanced-calendar scenario'],
 ['E payload and dispatch','500 t; every 2 days','Service scenario'],
 ['Water demand and packing','1,154.4 t/day; 0.828944','Demand and usable-water scenarios']
 ],[4.4,5.0,6.5],'Principal inputs and their evidence status',
 'COMAP (2026) supplies task scale, harbour architecture and payload range. Other entries are study choices. Gross lift includes cargo, propellant and new dry hardware, so differs from useful construction cargo.')
p('The problem’s singular 179,000 t/year wording leaves per-harbour versus system-wide capacity unresolved. The existing per-harbour interpretation is retained as a scenario, without claiming official clarification or increasing its capacity. The 100 Mt target excludes water processors, tanks and incremental power hardware; these are separately delivered and charged.')
p('Preparation converts tonnes to kilograms where coefficients require it and uses 365 days per logistics year. Orbital velocity and gravity use km/s and km/s². Earth and Moon GM values are 398600.435507 and 4902.800118 km³/s²; the sidereal day is 86164.09054 s (Jet Propulsion Laboratory [JPL], n.d.). Neither the astronomical 365.25-day Julian year nor unsupported imputation or regression normalization is introduced into logistics outputs.')

h('2.2 Boundaries and decision roles',2,anchor='S22')
p('The physical interface assumes circular, coplanar two-body motion, impulses and a zero sphere-of-influence approximation. Tug and lander specific impulses of 900 and 450 s are scenarios. Houts et al. (2019) provide 900 s concept context, not vehicle certification. Actual orbital-plane and alignment restrictions (Peet, 2020) remain outside this simplified mission family.')
p('Rolling fault events may coincide or be correlated. Water covers 365 days of domestic and medical use; agriculture, industry and additional cooling are excluded. Treatment, recovery and isolation are engineering conditions. Apex storage and robotic lunar receivers must be contractually ready before first cargo, but their providers’ deployment mass and time remain outside the ledger.')
p('An integrated decision x comprises the construction E share s, the preparation E share, a water architecture and a homogeneous equipment-packing rule. These choices belong to a finite catalogue. Attempts, reserve stocks, installed modules, spares and completion certificates are derived quantities, not independent free decision variables. Water states are usable clean water Wₜ, recoverable clean-water equivalent Yₜ and outstanding replenishment commitments Pₜ. Appendix B gives the full symbol and parameter dictionary.')

h('3 Mathematical model and solution',anchor='S3')
h('3.1 Mission mass interface',2,anchor='S31')
p('A delivered tonne on E requires more than one tonne of gross lift. Let Δv denote the relevant velocity increment, I specific impulse and g₀ standard gravity; subscripts T and L identify tug and lander. The ideal rocket equation gives the outbound ratios in Equation ([[Eq1]]) (NASA Glenn Research Center, n.d.). Return ratios B_T and B_L use the corresponding assumed symmetric manoeuvres.')
equation(source=0,number=1,label='Rocket mass ratios')
p('Let χ_T and χ_L be dry-structure mass per unit net cargo. Working backwards from the unloaded return structures gives the lander departure mass M_L and total apex departure multiplier β in Equation ([[Eq2]]). All return propellant is carried outbound; no lunar refuelling credit is taken.')
equation(source=1,number=2,label='Backward tug–lander mass chain')
p('Returned dry structures are reused. The recurring new-lift coefficient g in Equation ([[Eq3]]) therefore excludes that returned dry mass χ, while new hulls and replacements enter the separate deployment ledger. The loss λ applies to propellant over the whole stated storage interval; it is neither a daily evaporation rate nor a cargo-loss rate.')
equation(source=2,number=3,label='Recurring lift and reusable dry mass')
p('The selected free-release record has β = 5.198019 and χ = 0.4. With λ = 0, recurring lift is 4.798019 t per tonne of net payload. The nominal outbound, independently bounded return-tail and composable cycle interfaces are 5, 15 and 20 days. These are service interfaces under the declared geometry and allowances. Selecting the lowest β among 21 nominal speed points establishes a finite comparison, not a global trajectory optimum.')

h('3.2 Transport services and rolling faults',2,anchor='S32')
p('For period P = 365 days and an allowance B of closed dates, Equation ([[Eq4]]) bounds events in every translated n-day interval, including a partial period. The same envelope is used for the corresponding cargo- and hull-loss counts with their own allowances. It specifies admissible disturbances, not failure probabilities.')
equation(source=4,number=4,label='Rolling event envelope')
p('Each physical source is a sequence of lifting, dispatch, transit and receiving services. A stage has a rate–latency service curve βᵢ; its output feeds the next stage. For such serial services, the guaranteed path rate is the smallest rate and path latency is the sum (Le Boudec & Thiran, 2001, Section 1.4.3). Equation ([[Eq5]]) records this interface; service βᵢ is distinct from the scalar mission multiplier β.')
equation(source=3,number=5,rename_service=True,label='Rate–latency concatenation')
p('For an open-day fluid capacity c, the conservative rate is c(1 − B/P), with latency B/(1 − B/P) plus one embedding day. A Q-tonne dispatch opportunity every Δ days gives rate Q(1/Δ − B/P). Ground sites instead use the stipulated balanced calendar: every n-day interval contains at least floor(250n/365) nominal opportunities before fault deductions. Annual totals alone would not establish this interval property.')
p('The default fault scenario allows 30 lift-closure days per harbour, 60 E dispatch-closure days, 60 ground-site closure days, seven common receiving-outage days, one lost cargo batch per physical source and one permanent E hull loss per harbour in a rolling year. Ideal mode removes these counted faults and propellant-retention loss while preserving physical capacities. Closed dates reduce service; destroyed cargo still consumes an attempt; a lost hull additionally requires predeployed replacement structure. Appendix A preserves the full-batch receiving and tail conditions.')

h('3.3 A sufficient integer construction certificate',2,anchor='S33')
p('For E, rotation slots cover receiving, return and spare activation before reuse. A horizon H requires the spare count S(H) in Equation ([[Eq6]]), where h is the per-period hull-loss allowance. Spares are present at the same harbour before construction cargo is released. They are not transferred freely between harbours.')
equation(source=5,number=6,label='Finite-horizon hull spares')
p('Integer losses and spare counts have upward jumps, so the exact delivered-mass expression cannot simply be assumed monotone in H. Let deployment be bounded above by a₀ + a₁H. For per-source rate r, payload Q, cargo-loss allowance j and path latency T_path, Equation ([[Eq7]]) is an affine lower bound on useful delivered mass, measured in tonnes.')
equation(source=6,number=7,label='Affine useful-delivery lower bound')
p('Writing this expression as vH − k gives v = r(1 − a₁) − Qj/P and k = r(a₀ + T_path + 1) + 4Q + Qj. The slope v has units t/day and k has units t. For a positive per-source target m and v > 0, Equation ([[Eq8]]) supplies a sufficient integer horizon. Zero allocations are handled separately. A nonpositive v means this certificate does not certify sustained delivery, rather than proving every schedule impossible.')
equation(seq('H = ',delim(frac('m + k','v'),'⌈','⌉')),number=8,label='Sufficient integer horizon; parent equation 8 restyled')
p('The implementation reconstructs exact integer deployment, finite dispatch duration, complete attempts, rolling losses and spare coverage, then checks delivered mass against the target. Four payloads per physical source cover packetization boundaries. The two routes operate in parallel, so construction delivery uses max(H_E, H_R). Settlement, return and quarantine waits are added before later campaigns. The constants 4Q, 5Q and 6Q have separate meanings in Appendix A; construction delivery is not silently relabelled as habitation.')

h('3.4 Water service inventory and equipment',2,anchor='S34')
p('Let G be daily domestic and medical service water and η the normal recovery fraction. Gross circulation is not imported replacement water: normal net depletion is Equation ([[Eq9]]). Daily water states are settled in a fixed order, and promised water cannot be consumed while still in transit.')
equation(seq('D = ',delim('1 − η'),'G'),number=9,label='Normal net water depletion')
p('For reserve r, usable water Q_w per dispatched batch, cumulative dispatched batches Nₜ and cumulative realized losses Hₜ, conservation gives Equation ([[Eq10]]). Hₜ includes unrecovered demand and settled losses; it differs from the construction horizon H. Recovery transfers mass from Yₜ to Wₜ. The operating safety condition is Wₜ ≥ 0 after every daily settlement, not merely a nonnegative sum of all three states.')
equation(seq(sub('W','t'),' + ',sub('Y','t'),' + ',sub('P','t'),' = r − ',sub('H','t'),' + ',sub('Q','w'),sub('N','t')),number=10,label='Clean-water-equivalent inventory identity')
p('Each independently protected zone z has demand G_z. If k_mod is recovered clean-water capacity per module, s_mod modules may be unavailable, and R_proc processing-outage days are allowed per period, Equation ([[Eq11]]) sizes the integer plant. Here s_mod is unrelated to the construction share s. Dedicated fresh and raw tanks obey Equation ([[Eq12]]), with compartment capacity C and a shared incident allowance J_tank; effective isolation is required.')
equation(array([
 seq(sub('n','mod,z'),' = ',sub('s','mod'),' + ',delim(frac(seq('η',sub('G','z'),'P'),seq(sub('k','mod'),delim(seq('P − ',sub('R','proc'))))),'⌈','⌉')),
 seq(sub('K','z'),' = ',delim(seq(sub('n','mod,z'),' − ',sub('s','mod'))),sub('k','mod'))]),number=11,label='Integer processing capacity with outages')
equation(array([
 seq('C',delim(seq(sub('N','fresh,z'),' − ',sub('J','tank'))),' ≥ ',sub('r','z'),' + ',sub('G','z')),
 seq('C',delim(seq(sub('N','raw,z'),' − ',sub('J','tank'))),' ≥ ',sub('G','z'),delim(seq(sub('R','proc'),' + 1')))]),number=12,label='Separate fresh and raw tank constraints')
p('The replenishment controller dispatches a complete batch only on an eligible date when the observed inventory position reaches r − Q_w or below. Arrival delays, common receiving outages, lost batches and tank incidents enter the reserve certificate summarized in Appendix A. Packed transport payload p_w contains Q_w = 0.828944 p_w usable water; the factor 103.618/125 is a team design assumption. Multi-zone designs retain separate inventories and equipment, and do not gain unproved pooling benefits.')

h('3.5 Integrated objectives and finite solution method',2,anchor='S35')
p('A complete policy follows general construction, item-specific processors and tanks, incremental power equipment, initial usable water, any E operating stock and the first inhabited year. Equipment is delivered late and commissioned before use. Homogeneous item manifests ensure that aggregate delivered tonnage cannot substitute for a missing critical module. Full allocated attempts, replacements and potentially unlaunched tail items are charged conservatively; installed equipment counts therefore differ from procurement upper counts.')
p('Let f_k(x) be a nonnegative, unit-explicit resource quantity and c_k its scenario coefficient. The undiscounted commitment budget is Equation ([[Eq13]]). It includes launch services, lift energy and handling, propellant, hulls, equipment, power, capacity reservations and service-renewal exposures. Prices are constant within a scenario; the budget is neither a future quotation nor present value. Appendix C states the coefficients and item boundaries.')
equation(seq('B(x; c) = ',summation(seq(sub('c','k'),sub('f','k'),'(x)'))),number=13,label='Scenario budget over a common resource ledger')
p('The operating-emissions proxy uses Earth lift electricity E_Earth, ground launches N_R, E propellant mass m_Eprop in kg, and lunar energy E_lunar. In Equation ([[Eq14]]), e_E and e_L have units kg/kWh, e_R and u_R kg/launch, and e_P kg/kg. Manufacturing, non-CO₂ chemistry, nuclear impacts and ecosystem effects are not fully represented. The problem’s clean-lift premise does not make upstream electricity or onward transport impact-free.')
equation(array([
 seq(sub('E','proxy'),'(x) = ',sub('e','E'),sub('E','Earth'),'(x) + ',delim(seq(sub('e','R'),' + ',sub('u','R'))),sub('N','R'),'(x)'),
 seq(' + ',sub('e','P'),sub('m','Eprop'),'(x) + ',sub('e','L'),sub('E','lunar'),'(x)')]),number=14,label='Explicit operating-emissions proxy')
p('For a habitation deadline D_hab and proxy cap ε, the selection in Equation ([[Eq15]]) minimizes scenario budget over the certified finite catalogue C. Feasibility includes transport, water, equipment, power, storage and receiving conditions. A missing deadline or cap is simply left unrestricted. Non-dominated points reveal the budget–time and budget–proxy trade-offs without adding incompatible physical units into one score.')
equation(array([
 seq(mr('min',True),'  B(x; c),     x ∈ C'),
 seq(sub('T','hab'),'(x) ≤ ',sub('D','hab'),',     ',sub('E','proxy'),'(x) ≤ ε')]),number=15,label='Finite-catalogue epsilon and deadline selection')
p('The model uses closed-form sufficient certificates and finite enumeration because the policy family, item rules and disruption supports are explicitly specified. A larger unrestricted scheduling or engineering optimum is not claimed. The solution sequence is: evaluate the mission interface; certify construction at each share; certify each water architecture; assemble and check the staged resource ledger; compute scenario scores; and filter or rank the admissible catalogue. Construction shares include 0, 0.05, …, 1 and a rounded balancing share; preparation shares are 0, 0.5 and 1, with four packing rules. The default fault case contains 2,904 complete candidates.')
p('The two-variable share LP is a separate cross-check of the affine balancing point; it does not generate the main policies. ODE integration and quadrature similarly cross-check the idealized physics, rather than serving as the main optimization algorithm. Section 5 reports their actual numerical scope.')

h('4 Results and decision analysis',anchor='S4')
h('4.1 Q1 Construction cost and time',2,anchor='S41')
p('Table [[Tab2]] answers both parts of Q1 for the default mission and fixed capacities. Each mode selects its own smallest construction-delivery bound within each route category; these are category comparisons, not a fixed-share fault experiment. Budgets use the same central coefficients and exclude the later complete water policy.')
rows=[]
for r in F['construction_summary']:
    rows.append(['Ideal'if r['mode']=='ideal'else'Fault',r['route'],f"{100*r['E_share']:.2f}%",f"{r['delivery_upper_years']:,.2f}",f"{r['scenario_cost_USD']/1e12:.3f}"])
table(['Mode','Route','E share','Bound\n(years)','Budget\n(USD trillion)'],rows,[2.0,1.7,2.7,4.0,5.5],
 'Category-selected general construction results',
 'ER is mixed. Ideal/fault ER shares are 26.357498%/29.063479%. Times are sufficient upper bounds; budgets are central-scenario construction commitments. Source: common-batch construction_summary and matching construction-only records, Appendix D.')
p('Ideal mixed transport has the smallest category bound, 235.77 years, which is 84.35 years below R. Splitting cargo exploits parallel resources until the slower route becomes binding. E remains the lower central-budget ideal category at USD 55.713 trillion, compared with USD 83.770 trillion for mixed transport, but has a much longer bound. The lift bottleneck is material: recurring propulsion and newly deployed structure share gross lift with useful construction cargo.')
p('A 50-year target can be tested separately without treating a large sufficient upper bound as an impossibility proof. Even crediting every tonne of gross lift as useful cargo, nominal annual capacity is 3 × 179,000 + 10 × 250 × 125 = 849,500 t. Fifty years deliver at most 42.475 Mt under that fixed calendar, below 100 Mt. This relaxation excludes that target within the adopted capacity scenario; it does not exclude a future expanded system.')

h('4.2 Q2 Fixed allocation and reselection under faults',2,anchor='S42')
p('Figure [[Fig1]] holds the mixed allocation at 30% E. This isolates the change in the sufficient construction bound while keeping route shares fixed. Table [[Tab3]] preserves the unrounded day pairs used for differences; the figure rounds labels to whole years.')
figure('result_q1_construction_bounds.png','Fixed-share construction delivery bounds under ideal and declared fault support',note='The mixed points use 30% E in both modes, rather than the category-selected ER shares of Table [[Tab2]]. Source: common-batch construction_baselines.')
rows=[]
for share,label in [(0,'R'),(.3,'30% E'),(1,'E')]:
    i=F['fixed'][f'ideal_{share}'];f=F['fixed'][f'fault_{share}'];diff=f['days']-i['days']
    rows.append([label,str(i['days']),str(f['days']),f'{diff/365:.2f}',f'{diff/i["days"]*100:.2f}%'])
table(['Allocation','Ideal\n(days)','Fault\n(days)','Increase\n(years)','Increase'],rows,[3.4,3.0,3.0,3.2,3.3],
 'Fault effects at the same construction share',
 'Differences use integer days before division by 365; percentages use the ideal denominator. The increase concerns a sufficient bound, not expected delay.')
p('At 30% E, the bound rises by 42.07 years, or 15.68%. Allowing the mix to change gives a different question: the fault category uses 29.06% E and a 300.72-year bound. Its 64.95-year difference from the ideal mixed category includes both changed support and reselection. The one-factor analysis removes seven fault allowances separately. Removing ground-site closures leaves the fixed fault-selected allocation at 300.72 years because E binds, but reselection gives 245.32 years with 23.69% E. The 55.41-year improvement is conditional and is not an additive contribution attributable to independent failure causes.')

h('4.3 Q3 First-year water and additional preparation',2,anchor='S43')
p('The demand scenario assigns 962 t/day plus a 20% margin, giving G = 1,154.4 t/day and 421,356 t of gross annual service. At 94% and 98% recovery, normal net losses are 25,281.36 and 8,427.12 t/year. Outages, losses and reserves are additional to these normal losses. Table [[Tab4]] compares six of the 11 certified designs among 15 fault-supported water candidates; lack of a certificate does not establish physical impossibility.')
watermap={x['id']:x for x in F['water']}
watertargets=[('stock_all','Stock only'),('recycle_0.94_R_zones2','94% R zones'),('recycle_0.98_R_2flights_daily','98% R pair'),('recycle_0.98_R_zones2','98% R zones'),('recycle_0.98_E_every2days','98% E'),('recycle_0.98_ER_split','98% E/R')]
# Exact catalogue identifiers are matched using verified design attributes
# below where names vary between releases; no missing number is substituted.
feasible=[x for x in F['water']if x['feasible']]
def water_id(prefix,eta,route,modules=None):
    matches=[x for x in feasible if abs(x['eta']-eta)<1e-9 and prefix in x['id'] and (modules is None or x['processing_modules']==modules)]
    if len(matches)!=1:raise ValueError(('Ambiguous water design',prefix,eta,[x['id']for x in matches]))
    return matches[0]
selected_water=[watermap['stock_all'],water_id('R_2independent_zones',.94,'R',48),watermap['recycle_0.98_R_2flights_daily'],water_id('R_2independent_zones',.98,'R',50),watermap['recycle_0.98_E_every2days'],water_id('ER_halfzones',.98,'ER',50)]
labels=['Stock only','94% R zones','98% R pair','98% R zones','98% E','98% E/R']
rows=[[label,f"{w['initial_lunar_water_t']:,.1f}",str(w['processing_modules']),f"{w['fresh_tank_compartments']}/{w['raw_tank_compartments']}",str(w['annual_R_flights']),str(w['operating_E_fleet'])]for label,w in zip(labels,selected_water)]
table(['Design','Initial\nwater (t)','Modules','Fresh/\nraw tanks','R flights\nupper','E fleet'],rows,[3.3,3.4,1.9,2.8,2.4,2.1],
 'Representative certified first-year water configurations',
 'Zones have independent circuits; R pair uses two rockets/batch; E operates every two days. R counts are annual upper bounds and E fleets include spares. Source: common-batch fault water catalogue.')
p('The 98% E design reduces initial usable water to 21,654.4 t, 94.87% below the 422,356 t stock-only benchmark, which includes a 1,000 t compartment-loss allowance. It installs 48 treatment modules, 23 fresh and 14 raw compartments. These represent 960 t of processors and 370 t of tanks, plus 4,800 kW of treatment power. At the declared 40 kW, 6 t power-unit rating, 120 working units and one spare add 726 t. These are installed requirements; conservative procurement counts can be larger because all allocated full missions and their contents are charged.')
p('The initial inventory excludes packaging, whereas transport uses packed mass. Further, a small initial reserve is not the annual import total: operating replenishment and, for E, apex stock and propellant are separately prepared. Recycling trades reserve mass for processing, energy, isolation and service dependence; quantity certification does not establish water quality or long-term biological performance.')
figure('process_q3_water_preposition.png','Additional preparation after general-construction readiness',note='The stages include late equipment, initial usable water and any E operating stock. Values begin after the preceding construction settlement and handoff, rather than at the construction delivery cutoff. Source: matching common-batch phase histories.')
b=F['representatives']['minimum_budget'];t=F['representatives']['shortest_bound'];stock=F['representatives']['stock']
table(['Integrated choice','Preparation\n(days)','Extra budget\n(USD billion)','Extra since material\ndelivery (days)'],[
 ['Minimum budget',f"{b['preposition_days']:,.0f}",f"{b['incremental_budget_USD']/1e9:,.2f}",f"{b['extra_since_material_delivery_days']:,.2f}"],
 ['Shortest bound',f"{t['preposition_days']:,.0f}",f"{t['incremental_budget_USD']/1e9:,.2f}",f"{t['extra_since_material_delivery_days']:,.2f}"],
 ['Stock only',f"{stock['preposition_days']:,.2f}",f"{stock['incremental_budget_USD']/1e9:,.2f}",f"{stock['extra_since_material_delivery_days']:,.2f}"]
 ],[4.1,3.1,4.1,4.6],'Incremental resources needed to reach first-year water readiness',
 'Differences use the same-mode, same-mission, same-share construction-only baseline before rounding. Extra budget includes equipment, water, operating commitments and exposures, beyond freight alone. The last column includes the preceding handoff wait.')
p('For the minimum-budget policy, preparation adds 1,445 days after construction readiness and USD 142.05 billion relative to its all-E construction baseline. The shortest-bound policy adds 1,096 days and USD 126.00 billion relative to its mixed baseline. These increments answer Q3 without confusing construction completion, preparation and habitation. A cheaper initial water inventory alone cannot determine the least-budget integrated programme.')

h('4.4 Complete policies and the cost of a shorter bound',2,anchor='S44')
p('Table [[Tab6]] joins the construction decision to water service and preparation. General construction, initial prepositioning and operating resupply are separate route choices. All three representatives use the default fault support and central coefficients, and include the late hardware increment.')
table(['Policy','Budget\n(USD trillion)','Habitation\nbound (years)','Construction\nE share','Preparation;\nwater route'],[
 ['Minimum budget',f"{b['cost_T']:.3f}",f"{b['years']:,.2f}",'100%','R; 98% E'],
 ['Shortest bound',f"{t['cost_T']:.3f}",f"{t['years']:,.2f}",'29.06%','R; 98% R pair'],
 ['Stock only',f"{stock['cost_T']:.3f}",f"{stock['years']:,.2f}",'100%','E; no resupply']
 ],[3.3,3.0,3.2,3.2,3.2],'Representative integrated policies within the finite catalogue',
 'Habitation begins after all required preparation and is distinct from the general construction-delivery bound. Stock only means first-year resupply independence, not independence from storage reliability. Source: matching complete policy records, Appendix D.')
figure('result_q5_habitation_budget_frontier.png','Central budget and habitation-bound trade-off for default fault-supported candidates',note='Frontier segments guide the eye across discrete policies; they do not certify intermediate choices. Q5 is answered by the separate letter.')
d=F['derived']
p(f"Moving from the minimum-budget representative to the shortest bound adds USD {d['budget_increment_T']:.3f} trillion ({d['budget_increment_pct']:.2f}%) and reduces the bound by {d['time_reduction_y']:.2f} years ({d['time_reduction_pct']:.2f}%). The comparison uses unrounded budgets and days before display rounding. Management must decide whether that trade-off meets its objectives; neither endpoint is preferred without a deadline and a budget. The centuries-scale outputs also expose the consequences of retaining fixed capacity and technology over the full programme.")

h('4.5 Q4 Environmental screening and adjustment',2,anchor='S45')
p('The central proxy is 7.651 Gt for the minimum-budget representative and 3.058 Gt for the shortest-bound representative. The evaluated minimum is about 1.176 Gt; this is a minimum of the listed operating proxy, rather than a lifecycle optimum. Figure [[Fig4]] shows why an agency can reduce this metric by filtering the catalogue with an ε cap while retaining explicit budget consequences.')
figure('result_q4_emissions_budget_frontier.png','Central budget and operating-emissions proxy frontier',note='The proxy covers the specified electricity, ground-launch and upstream activity terms of Equation ([[Eq14]]). It does not establish total environmental impact, and frontier segments do not add continuous feasible policies.')
p('To compare an actual adjustment consistently, the supplemental screens keep the same 2,904 physical policies, a 350-year habitation deadline and a 2.81 Gt proxy cap, and change only the Earth-grid coefficient. The central coefficient is 0.3674098197 kg/kWh; low and high settings are 0.02 and 0.8 kg/kWh. These are scenario coefficients, not estimated future grids.')
grids=[]
for name,file in [('Central','q4_q5_joint_screening_custom.csv'),('Low carbon','low_carbon_grid.csv'),('High carbon','high_carbon_grid.csv')]:
    rowsf=F['supplemental'][file];r=next(r for r in rowsf if abs(float(r['emissions_cap_Gt_CO2e_proxy'])-2.81)<1e-9)
    has=int(r['joint_eligible_count'])>0
    grids.append([name,r['joint_eligible_count'],f"{float(r['selected_budget_USD'])/1e12:.2f}"if has else'—',f"{float(r['selected_habitation_upper_years']):.2f}"if has else'—',f"{float(r['selected_emissions_Gt_CO2e_proxy']):.3f}"if has else'—'])
table(['Grid scenario','Eligible\ncandidates','Minimum budget\n(USD trillion)','Bound\n(years)','Proxy\n(Gt)'],grids,[3.3,2.7,4.3,3.0,2.6],
 'Common-deadline and common-cap environmental comparison',
 'Every row uses 350 years and 2.81 Gt. A dash indicates no candidate satisfying both limits; it is not zero cost or zero emissions. Source: common-batch supplemental joint screens.')
p('Low-carbon lift electricity expands the joint feasible set from 251 to 528 candidates and reduces the minimum budget from USD 86.87 to 85.11 trillion. The high-carbon grid leaves no qualifying candidate. Hence grid procurement can change feasibility, not just marginal cost. A suitable model adjustment is to keep the proxy cap explicit and evaluate defensible electricity coefficients before route commitment; a broader environmental decision additionally requires missing lifecycle and non-CO₂ inventories. The zero-feasible result is retained rather than replaced by an unconstrained winner.')

h('5 Verification and sensitivity',anchor='S5')
h('5.1 Numerical and structural checks',2,anchor='S51')
p('All report results and plotted outputs come from one complete execution of the existing numerical and export procedures, with unchanged source files and defaults. Separate standard-library calculations check 27 report-specific identities and comparisons, including complete-catalogue budgets and proxy dot products, water equipment, same-constraint screens and staged timing. Table [[Tab8]] separates such calculation checks from engineering validity.')
pc=F['physics_checks'];lpmax=max(c['agreement']['absolute_share_difference']for c in F['lp']['cases'])if all('absolute_share_difference'in c['agreement']for c in F['lp']['cases'])else None
table(['Evidence','Observed result','What it establishes'],[
 ['Physics','27 mass chains; 54 ODE legs','Consistency within the declared idealized mission family'],
 ['Construction','41 certificates; 625 small queue cases','Checked integer, event and service relations'],
 ['Water','192 generated annual paths','Implementation checks under specified fault supports'],
 ['Share LP','Ideal and fault cases consistent','The stated affine subproblem cross-check only'],
 ['Separate arithmetic','27/27 separate checks','Listed units, ratios, ledgers and comparisons'],
 ['Export comparison','6 tables agree numerically','The saved and repeated tabular metrics match']
 ],[3.1,5.1,7.7],'Verification evidence and its scope',
 'Project-supplied checking routines and separate arithmetic are different evidence. Their success does not certify real lunar infrastructure, future prices, all possible calendars or unrestricted optimality.')
p(f"Maximum mass-chain reconstruction error is {pc['max_mass_reconstruction_error']:.2e}; maximum ODE endpoint-position discrepancy is {pc['max_ODE_endpoint_position_error_km']:.2e} km. The separate complete-catalogue check recomputes 68,640 budget and 68,640 proxy scores across 13,728 policies and five coefficient cases. CSV comparisons use absolute tolerance 10⁻⁶ and relative tolerance 10⁻⁹ for numerical cells. Policy hashes are run-specific keys and are not used to join different batches. Appendix D supplies the reproducibility fingerprint and check definitions.")

h('5.2 Tested engineering sensitivities',2,anchor='S52')
p('The engineering study contains 19 declared input points on a common coarse decision family: shares 0, 0.25, 0.5, 0.75 and 1 plus the point-specific balancing share, two preparation shares and two packing rules. It differs from the main, finer four-packing catalogue, so its minima are compared to its own baseline. Each point reselects a policy; it is not a fixed-policy derivative or a confidence interval.')
table(['Factor','Tested values including baseline','Observed scope'],[
 ['Water demand','962 × {1.0, 1.2, 1.4} t/day','Demand margin; reselected policies'],
 ['R opportunities','150, 250, 365/site/year','Construction and operating calendars'],
 ['Gross lift','0.5, 1.0, 1.5 × baseline','Explicit capacity counterfactuals'],
 ['Fault counts; storage loss','0, 1, 1.5 ×; 0, 0.05, 0.20','Ceiling-rounded counts; separate retention loss'],
 ['Processor dry mass','5, 20, 50 t/module','Common item-packing alternatives'],
 ['Plant power limit','4,000, 5,000, 8,000 kW','Integrated feasibility filtering'],
 ['Apex storage limit','250,000; 1,000,000; 2,000,000 t','Integrated feasibility filtering']
 ],[3.9,6.0,6.0],'Ranges actually evaluated in the one-factor engineering study',
 'Default power and storage are required design outputs without an imposed cap; listed caps are explicit stress tests. The zero-count-fault point retains separate jitter and retention settings and is not the main ideal baseline. Source: sensitivity cases and declared input points.')
p('At a 250,000 t apex-storage limit, the central minimum switches from all-E to all-R construction in this coarse family. At a 4,000 kW water-plant limit, the selected design becomes full-year pre-storage. These are changes in the feasible architecture, rather than small continuous cost penalties. The tested values locate examples of switching; they do not identify an exact universal threshold between grid points. The seven one-factor fault removals in Section 4.2 hold or reselect shares explicitly, whereas the grid comparison in Section 4.5 changes coefficients on the same physical catalogue.')

h('6 Management implications and limitations',anchor='S6')
h('6.1 Conditions for an agency decision',2,anchor='S61')
p('The first management gate is capacity acceptability. If a 50-year programme is required, the nominal-capacity relaxation rejects the current baseline before route procurement. The agency should commission a separately specified expansion or reduced-material study, including deployment resources and revised service constraints. No expansion benefit is assumed inside the present results.')
p('If the long bounds are acceptable and central budget dominates, the all-E construction, R preparation and 98% E operating-water representative is the current least-budget benchmark. If a habitation bound no greater than 350 years is essential, the 303.99-year representative demonstrates a qualifying time certificate at higher cost; an emissions cap must then be applied simultaneously, as Table [[Tab7]] does. First-year resupply independence instead requires the stock-only reserve and protected storage. These choices answer different priorities and cannot be collapsed into one unconditional best policy.')
p('Before irreversible procurement, the agency must verify the adopted lift-capacity interpretation, the balanced opportunity calendars, ready-service ratings and the stated fault supports. Recycling procurement additionally requires demonstrated treatment output, net power after a unit loss, compartment isolation and replenishment capability. Contracts should specify these measurable service conditions; if a condition fails, the corresponding catalogue certificate must be recalculated rather than retained as a guarantee. Route flexibility is valuable while price and service assumptions remain unresolved, as the switching results demonstrate.')

h('6.2 Strengths and material limitations',2,anchor='S62')
p('The framework preserves physical item identities, full-attempt accounting and staged readiness, so water or aggregate cargo cannot stand in for an undelivered processor. It compares routes on a shared ledger and uses bounded disturbances without assuming independence. The separate fixed-share and reselection comparisons also distinguish service degradation from an adaptive decision response. These are documented strengths of the specified model, rather than evidence of external engineering validation.')
p('Three limitations control implementation. First, simplified trajectories and scenario propulsion do not certify three-dimensional transfer windows, finite-thrust performance, structural feasibility or nuclear safety. Second, externally ready storage and receivers and long-term upkeep are prerequisites whose deployment and renewal logistics remain outside the cargo closure. The century-scale results cannot demonstrate that a particular hull survives that span. Third, no measured future demand, price or failure distribution calibrates the scenarios. Water quantity is protected only within the stated supports; quality, cross-compartment contamination and unbounded disruptions require separate evidence.')
p('The finite catalogue omits other schedules, trajectories, recovery rates and architectures. Its lowest budget and shortest sufficient bound are conditional catalogue results. Engineering sensitivities cover specified one-factor points, not arbitrary interactions, and the per-harbour capacity ambiguity has not been officially resolved. Cost coefficients exclude financing, learning, inflation and technological change; emissions omit substantial lifecycle and non-CO₂ effects. These limitations affect implementation and ranking, while leaving the reported within-scenario arithmetic reproducible.')

h('7 Conclusion',anchor='S7')
p('Parallel mixed transport gives the smallest evaluated ideal construction bound, 235.77 years, versus 320.12 for R and 893.76 for E. At fixed 30% E, faults increase the bound by 15.68%. A 98% recycling design starts with 21,654.4 t of usable water but requires treatment, power, protected storage and replenishment.')
p('Complete-policy endpoints cost USD 67.643 trillion at 1,036.30 years and USD 85.384 trillion at 303.99 years. Adding a 350-year deadline and 2.81 Gt proxy cap leaves no high-carbon-grid candidate. Management should specify its constraints, verify service prerequisites and select the least-budget qualifying policy. For a decades-scale deadline, capacity redesign precedes route selection. The following letter states this conditional course of action.')

pagebreak();h('Agency Letter',anchor='Letter')
p('29 November 2026')
p('To the Moon Colony Management Agency')
p('Dear Agency Representatives,')
p('Confirm capacity before committing to a route. Under the adopted three-harbour scenario, even a generous nominal-capacity calculation moves just 42.475 million tonnes in 50 years, below the required 100 million. A decades-scale deadline therefore requires a separately costed capacity-expansion or reduced-material study.')
p('For the fixed-capacity programme, the shortest evaluated complete habitation bound is 303.99 years at USD 85.384 trillion, using mixed construction. The central minimum-budget alternative costs USD 67.643 trillion but has a 1,036.30-year bound. These catalogue results are conditional bounds and budgets, not predicted dates or quotations.')
p('Evaluate 98% recycling after verifying treatment, power, compartment isolation and replenishment. The E operating-water design starts with 21,654.4 tonnes; full-year pre-storage needs 422,356 tonnes and avoids scheduled operating resupply. Include their equipment, preparation and operating commitments in procurement.')
p('Apply deadline and environment limits together. A 350-year deadline and 2.81 Gt operating-emissions-proxy cap leave 251, 528 and zero candidates under central, low-carbon and high-carbon grids. Clarify lift capacity and verify contracted storage and receiving readiness, then choose the least-budget qualifying policy. A broader inventory is required for lifecycle or regulatory environmental conclusions.')
p('Yours faithfully,')
p('The Project Team')

pagebreak();h('References',anchor='References')
refs=[
 ('COMAP. (2026).','2026 MCM problem B: Creating a Moon colony using a space elevator system.','https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_B.pdf'),
 ('Houts, M., Joyner, R., Abrams, J., Witter, J., & Venneri, P. (2019, October 21).','Versatile nuclear thermal propulsion (NTP) [Conference presentation].','International Astronautical Congress, Washington, DC, United States. NASA Technical Reports Server. https://ntrs.nasa.gov/citations/20190032556'),
 ('Jet Propulsion Laboratory. (n.d.).','Astrodynamic parameters.','Solar System Dynamics. Retrieved November 29, 2026, from https://ssd.jpl.nasa.gov/astro_par.html'),
 ('Le Boudec, J.-Y., & Thiran, P. (2001).','Network calculus: A theory of deterministic queuing systems for the Internet.','Springer. https://doi.org/10.1007/3-540-45318-0'),
 ('NASA Glenn Research Center. (n.d.).','Ideal rocket equation.','https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/ideal-rocket-equation/'),
 ('Peet, M. M. (2020).','The orbital mechanics of space elevator launch systems (Version 2) [Preprint].','arXiv. https://doi.org/10.48550/arXiv.2008.05244')]
for author,title,rest in refs:
    para=p('',record=False);para.paragraph_format.left_indent=Cm(1.27);para.paragraph_format.first_line_indent=Cm(-1.27)
    para.add_run(author+' ')
    ti,bracket,descriptor=title.partition(' [')
    para.add_run(ti).italic=True
    if bracket:para.add_run(' ['+descriptor)
    para.add_run(' '+rest)
    body_records.append({'type':'reference','text':author+' '+title+' '+rest})

pagebreak();h('Appendix A Certificate details',anchor='AppA')
h('A.1 Deployment packetization and phase handoff',2)
p('All sources within a route are balanced. For per-harbour base slots F₀, guaranteed prior intact hulls A, dry hull mass z = χQ and effective lift rate L, new hulls are max(0, F₀ − A) + S(H). For h > 0 the spare envelope is S(H) ≤ hH/P + h + 1, and the deployment envelope is T_lift + T_climber + [max(0, F₀ − A) + hH/P + h + 1]z/L + 1. Thus its H coefficient is a₁ = hz/(PL); the remaining terms give a₀. With h = 0 the spare term is removed. If no deployment is needed, its envelope is zero.')
p('For d = floor(H − deployment − T_path), settled attempt mass is at least rd − 4Q. Full attempts N = ceil(rd/Q) satisfy 0 ≤ NQ − rd < Q, yielding NQ − (rd − 4Q) < 5Q. Consequently the cutoff leaves at most five complete payload equivalents unsettled per source. These team-derived reserves correspond to SETTLEMENT_ROUNDING_BATCHES = 4 and UNSETTLED_TAIL_BATCHES = 5. UPSTREAM_DRAIN_BATCHES = 6 covers that tail plus one in-transit batch. INTEGER_DAY_ROUNDING = 1 is the time-rounding allowance, rather than another payload.')
p('The E wait is max(T_lift + T_climber + 6 Q_E/r_E, M_E + T_return + a), and the R wait is M_R. Here M is the separately checked receiving-completion deadline, T_return the independently bounded return tail, and a spare activation time. No actual rocket is launched after the campaign cutoff H. Residual stock is quarantined and retained in later warehouse occupancy; unused spares receive no unproved service credit. Full allocated jobs remain charged even when held unlaunched.')
p('Cargo destruction is coupled to a virtual full receiving job at its arrival deadline. Removing that job cannot worsen the successful FIFO schedule; delivered mass then deducts its lost payload separately. Each arrival uses full-flight receiving and touchdown ratings. Warehouses are sized independently per harbour, with no instantaneous inter-harbour pooling. The resulting certificate is conditional on the ready-service contracts of Section 2.2.')

h('A.2 Water reserve and receiving certificate',2)
p('Let R₀ be common collection/processing outage days, R_c collection-only days and R_p processing-only days. Set R_cap = R₀ + R_c and R_proc = R₀ + R_p. Without raw-water loss, the reflected processing queue is Yₜ = max(0, Yₜ₋₁ + ηGcₜ − Kₜ), with collection fraction cₜ in [0,1]. The two suffix envelopes below bound collection loss plus terminal backlog; their minimum remains an upper bound. These formulas describe a zone; demand is divided before independent zones are certified.')
equation(array([
 seq(sub('E','1'),'(n) = ηG',delim(seq(sub('b','Rcap'),'(n) + ',sub('R','proc')))),
 seq(sub('E','2'),'(n) = ηG max',delim(seq(sub('R','proc'),', ',sub('b','R₀'),'(n) + ',sub('b','Rc'),'(n) + ',sub('b','Rp'),'(n)'))),
 seq('E(n) = min',delim(seq(sub('E','1'),'(n), ',sub('E','2'),'(n)')))]),number=16,label='Water suffix-loss and backlog envelopes')
p('For usable batch Q_w, transport closure B, cargo-loss J and a shared isolated-tank event allowance J_tank, define A(n) and opportunity service S_w(n). The sufficient reserve is Equation ([[Eq18]]), with receiving deadline M and a positive long-run transport margin. The existing implementation evaluates the finite scan justified by periodic decline, adds 0.25G and rounds the reserve upwards in 500 t steps; initial usable water additionally includes one working day G.')
equation(array([
 seq('A(n) = (1 − η)Gn + E(n) + ',sub('Q','w'),sub('b','J'),'(n) + C',sub('b','Jtank'),'(n)'),
 seq(sub('S','w'),'(n) = ',sub('Q','w'),' max',delim(seq('0, ',delim(frac('n','Δ'),'⌊','⌋'),' − ',sub('b','B'),'(n)')))]),number=17,label='Loss and replenishment envelopes')
equation(seq(sub('r','cert'),' = ',sub('Q','w'),' + ',limit(mr('sup',True),'n ≥ M'),delim(seq('A(n) − ',sub('S','w'),'(n − M)'),'[',']')),number=18,label='Sufficient usable-water reserve')
p('A raw-compartment loss reduces Y by at most ηC, while a fresh-compartment loss reduces W by at most C. The shared event envelope therefore covers both without counting them as independent extra calendars. A negative jump in Y cannot worsen its backlog bound. These statements require effective isolation and repair within the specified period; they do not establish contamination control or water quality.')
p('For raw arrival interval [l, u], one batch per Δ days and m_rx complete receiving slots per open day, the arrival envelope is ceil((n + u − l)/Δ). Let B_rx be the receiving-closure allowance per rolling P days. The FIFO backlog bound B_q is the supremum over integers n ≥ 1 of this envelope minus m_rx[(n − 1) − b_Brx(n − 1)]. With strict receiver slack m_rx(1 − B_rx/P) > 1/Δ, choose the smallest positive calendar-day horizon h_rx satisfying m_rx[h_rx − b_Brx(h_rx)] ≥ B_q. Then M = u + h_rx − 1. E rotation uses ceil((M + T_return + a)/Δ) base hulls plus finite-horizon spares, with the actual constituent-flight slots reserved.')
p('A joint R batch needing n_site simultaneous sites safely uses closure allowance 115 + 60 n_site and cargo-loss allowance n_site. Independent zones use single-site certificates instead. The 115 nominal closed dates correspond to 250 opportunities in 365 days; site outages may be arbitrarily correlated. For H_op = 365 days, H_ext = (1 − η)G H_op + ηG b_Rcap(H_op) + Q_w b_J(H_op) + C b_Jtank(H_op), and floor(H_ext/Q_w) bounds dispatched batches. Initial E apex stock includes those complete packed batches and recurring propellant, while dry deployment is separate.')

h('Appendix B Variable and parameter dictionary',anchor='AppB')
table(['Symbol','Meaning and unit','Role and scope'],[
 ['M; P','100,000,000 t; 365 days','General construction target; rolling and logistics period'],
 ['s; preparation share','Fractions in [0,1]','Separate construction and preparation decisions'],
 ['x; C','Policy; finite candidate set','Construction, water, preparation and packing choices'],
 ['η; G; D','Recovery; gross and net t/day','Water design; demand; derived net depletion'],
 ['Q_E; Q_R; Q_w','500 t; 125 t; usable t/batch','Nominal transport payloads differ from usable water'],
 ['β; χ; g','Dimensionless mass ratios','Departure wet, reusable dry and recurring new lift'],
 ['βᵢ; Rᵢ; Tᵢ','Service curve; t/day; days','Stage service; distinct from scalar mission β'],
 ['H; m; v; k','days; t; t/day; t','Per-source certificate horizon, allocation and affine terms'],
 ['j; h; B','Events per rolling period','Cargo loss, E hull loss and closed dates'],
 ['N; S(H); F₀','Integer counts','Allocated attempts, predeployed spares and base slots'],
 ['Wₜ; Yₜ; Pₜ','Tonnes','Clean stock, recoverable equivalent and outstanding commitments'],
 ['r; Hₜ; Nₜ','t; t; dispatched batches','Reserve, cumulative settled losses and cumulative dispatches'],
 ['K; k_mod; n_mod','t/day; t/day; modules','Usable processing capacity and installed module count'],
 ['C; N_fresh; N_raw','t; compartments; compartments','Separate storage capacity and counts'],
 ['R_cap; R_proc','Days per period','Collection-loss and processing-outage supports'],
 ['B(x;c); T_hab; E_proxy','USD; days; kg proxy','Budget, habitation bound and operating proxy'],
 ['D_hab; ε','days; kg proxy','Agency deadline and environmental screening cap']
 ],[3.2,5.6,7.1],'Variable roles and units',
 'Symbols local to a displayed formula are defined in its preceding text. Derived module, attempt and reserve counts are not free optimization variables. Water Hₜ and Pₜ are not construction H and rolling period P.')
table(['Design input','Value','Identity'],[
 ['Tug / lander dry-to-cargo ratios','0.2 / 0.2','Conceptual mission scenario'],
 ['Specific impulses','900 / 450 s','Performance scenarios; Houts et al. (2019) gives 900 s concept context'],
 ['E hull activation; climber transit','2; 30 days','Declared service allowances'],
 ['Direct delivery; fault jitter','30; 19 days','Declared transport allowances'],
 ['Total propellant storage loss','0 ideal; 0.05 fault','Whole-storage-interval scenario'],
 ['Module recovered output; dry mass','25 t/day; 20 t','Equipment scenario'],
 ['Module rated power','100 kW','Equipment scenario'],
 ['Compartment capacity; dry mass','1,000 t; 10 t','Isolated storage scenario'],
 ['Common / extra capture / extra process outage','7 / 3 / 3 days','Rolling fault scenario'],
 ['Module unavailability; tank incident','1; 1 per period','Fault-mode scenario'],
 ['Power unit; dry mass','40 kW; 6 t','Continuous-net-power design scenario'],
 ['Packing usable-water ratio','103.618/125 = 0.828944','Team scenario, not problem-given water content'],
 ['Warehouse package size','50,000 t per harbour','Capacity design increment; ready service assumed']
 ],[6.0,4.3,5.6],'Additional design and service inputs',
 'These ratings do not represent certified future products. Actual installed quantities and procurement upper counts are kept distinct.')

h('Appendix C Cost and emissions coefficients',anchor='AppC')
p('All coefficients below are declared constant-technology scenarios. They give reproducible comparisons of the listed resource ledger, rather than forecasts or calibrated confidence bounds. Costs are in USD; a tonne is converted to 1,000 kg before a per-kg coefficient is applied. The pre-existing elevator’s construction capital is outside this incremental comparison, while continued upkeep is charged. Warehouse and receiving prices reserve ready services and do not close their providers’ deployment mass and time.')
defs=F['coefficient_definitions']
cost_names=[('earth_electricity_USD_kWh','Earth electricity','USD/kWh'),('lift_nonenergy_USD_kg','Non-energy lift handling','USD/kg'),('E_propellant_procurement_USD_kg','E propellant procurement','USD/kg'),('R_flight_services_USD','R complete flight services','USD/attempt'),('E_hull_manufacture_USD','E hull manufacture','USD/hull'),('E_flight_overhaul_USD','E flight overhaul','USD/attempt'),('water_module_manufacture_USD','Water module manufacture','USD/module'),('tank_manufacture_USD','Tank manufacture','USD/compartment'),('lunar_electricity_USD_kWh','Lunar operating electricity','USD/kWh'),('lunar_power_capacity_USD_kW','Lunar power capacity','USD/kW'),('warehouse_capacity_USD_t','Apex storage capacity','USD/t'),('receiving_slot_capacity_USD','Receiving slot capacity','USD/slot'),('harbour_annual_upkeep_USD','Harbour upkeep','USD/harbour-year'),('R_site_annual_upkeep_USD','R site upkeep','USD/site-year'),('E_hull_annual_upkeep_USD','E hull upkeep','USD/hull-year'),('warehouse_annual_upkeep_USD_t','Storage upkeep','USD/t-year'),('receiving_slot_annual_upkeep_USD','Receiving slot upkeep','USD/slot-year')]
def fmtn(v):
    if v>=1e6:
        exponent=len(str(int(v)))-1
        power=str(exponent).translate(str.maketrans('0123456789','⁰¹²³⁴⁵⁶⁷⁸⁹'))
        return f'{v/10**exponent:g} × 10{power}'
    return f'{v:,.4g}'if v<1 else f'{v:,.0f}'
table(['Ledger coefficient','Unit','Central','Lower','Upper'],[[name,unit,*[fmtn(defs['cost_coefficients'][key][q])for q in ['central','lower','upper']]]for key,name,unit in cost_names],[5.1,4.2,2.2,2.2,2.2],'Cost coefficients and fixed-plan coefficient-box endpoints',
 'Flight services include flight-specific vehicle and propellant costs but exclude separately charged standing-facility upkeep. Lunar electricity excludes the separately charged installed power-capacity fee. Procurement, overhaul and renewal quantities use their own declared exposure bases.')
envnames=[('earth_grid_CO2_kg_kWh','Earth-grid electricity','kg/kWh'),('R_direct_launch_CO2_kg','R direct-launch proxy','kg/attempt'),('R_upstream_CO2_proxy_kg','R upstream proxy','kg/attempt'),('E_propellant_production_CO2_proxy_kg_kg','E propellant-production proxy','kg/kg'),('lunar_energy_upstream_CO2_proxy_kg_kWh','Lunar energy upstream proxy','kg/kWh')]
def fmtenv(v):
    if v>=1e6:
        exponent=len(str(int(v)))-1
        power=str(exponent).translate(str.maketrans('0123456789','⁰¹²³⁴⁵⁶⁷⁸⁹'))
        return f'{v/10**exponent:.6g} × 10{power}'
    return f'{v:,.6g}'
table(['Proxy coefficient','Unit','Central','Lower','Upper'],[[name,unit,*[fmtenv(defs['environment_coefficients'][key][q])for q in ['central','lower','upper']]]for key,name,unit in envnames],[5.1,3.1,3.1,2.3,2.3],'Operating-emissions proxy coefficients',
 'The central Earth-grid value is 0.3674098197 kg/kWh before display rounding. Low- and high-carbon scenarios replace this coefficient only, with 0.02 and 0.8. Other coefficients remain at their central values.')
p('The rocket-favoured coefficient case uses USD 58.5 million per R flight, USD 500/kg non-energy lift handling, USD 2 billion per E hull and USD 100/kg E propellant. The elevator-favoured case uses USD 585 million, USD 20/kg, USD 100 million and USD 2/kg respectively. These explicitly named alternatives revalue the same resource records. A lower/upper coefficient box gives algebraic extrema for a fixed nonnegative vector; it does not bound unlisted real costs or carry a probability coverage level.')

h('Appendix D Reproducibility and validation scope',anchor='AppD')
run=F['run'];raw=PROG/'results/joint_v9.json';rhash=hashlib.sha256(raw.read_bytes()).hexdigest()
p('The common numerical batch is identified by completion time '+run['completed_at']+'. It uses Python '+run['python'].split()[0]+', NumPy '+run['dependencies']['numpy']+', SciPy '+run['dependencies']['scipy']+' and Matplotlib '+run['dependencies']['matplotlib']+'. The default conceptual mission and fault case are used for main selections. All five numerical stages, the separate share check, exports, figures and supplemental screens belong to this batch.')
p('The supplied reproduction entry is run_v9.py. It executes physics, water, joint-policy, sensitivity and supplied checking stages in order. Separate entries share_lp_check_v9.py, programming_handoff.py and plot_handoff.py produce the share check, result table and figures. fault_attribution_v9.py produces the fixed/reselected fault comparisons; joint_screening_v9.py produces the common-deadline/cap screens, including the low_carbon_grid and high_carbon_grid cases. Each procedure writes outputs beside its copied source, so reproduction requires a separate working copy.')
p('Primary outputs are joint_v9.json and its lossless phase registry, water_v9.json, physics_v9.json, sensitivity_v9.json and run_record.json. The result export has 117 records; supplemental tables have 16 fault records, 63 default joint screens, two custom screens and one record in each grid variant. Hashes identify the exact batch rather than a globally stable policy identifier.')
p('Primary joint-output SHA-256: '+rhash+'.')
p('Construction-source SHA-256: '+run['producer_code_sha256']['construction_v9.py']+'.')
p('Water-source SHA-256: '+run['producer_code_sha256']['water_v9.py']+'.')
p('The supplied verification reconstructs 41 construction certificates, 20 ideal-to-fault comparisons and 625 small FIFO calendar cases. Water checks include 192 generated 365-day paths; additional supplied small-calendar routines test loss/backlog and receiver bounds. Their model-internal independence of arithmetic is distinct from authorship independence or empirical validation. The report-specific standard-library check independently recomputes water balances, equipment sizing, timing, fixed-share differences, 68,640 budget scores and 68,640 proxy scores; its 27 checks pass. Maximum relative dot-product tolerances are 10⁻¹², with separate unit conversions applied before comparison.')
p('The separate share LP minimizes z subject to z ≥ a_E s + b_E, z ≥ a_R(1 − s) + b_R and 0 ≤ s ≤ 1. Parameters are the same affine time certificates before final integer rounding. Ideal and fault solutions agree with their analytic balancing shares under the declared numerical tolerance. This confirms that two-line subproblem only; actual complete-policy selection still uses the integer certificates and finite enumeration.')
figure('raw_q2_declared_fault_budgets.png','Declared disruption inputs for Q2',note='This is an input illustration of rolling-period allowances, not estimated failure probabilities or an output validation. Full fault and cargo-loss meanings remain in Sections 3.2–3.3.')
p('Six reproduced export tables agree numerically with the supplied handoff tables, with no changed numeric cells in this execution. The comparison permits 10⁻⁶ absolute or 10⁻⁹ relative numerical error to accommodate floating-point output, but makes no byte-level or cross-platform identity guarantee for all JSON records. The formulas, fixed-policy comparisons, same-constraint screen and catalogue restrictions define the scope of the reported agreement.')

# Remove any comment/revision package residue by construction, and ensure
# native equations are never replaced with screenshots or raw TeX.
for root in [doc.element,doc.styles.element]:
    for border in list(root.iter(qn('w:pBdr'))):border.getparent().remove(border)
out=RUN/'Lunar_Colony_Report_Plus.docx'
doc.save(out)
(E/'report_build_records.json').write_text(json.dumps({'anchors':anchors,'objects':counter,'records':body_records},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'file':str(out),'tables':counter['table'],'figures':counter['figure'],'equations':counter['equation'],'word_count_approx':sum(len(x.get('text','').split())for x in body_records)},ensure_ascii=False))
