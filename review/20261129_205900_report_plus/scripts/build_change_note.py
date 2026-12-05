from pathlib import Path
import csv,datetime,hashlib,json,re,zipfile
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

RUN=Path(__file__).resolve().parents[1];ROOT=RUN.parents[1];E=RUN/'evidence'
def load(n):return json.loads((E/n).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
M=load('matrix_closure.json');C=load('comment_dispositions.json');CH=load('core_content_changes.json');OB=load('object_dispositions.json');F=load('report_facts.json')
final=load('report_final_qc.json');ind=load('independent_review.json');visual=load('visual_review_report.json')
assert final['acceptance_status']=='PASS_FOR_AUTHORIZED_MANUSCRIPT_SCOPE'
assert ind['verdict']=='APPROVED' and visual['status']=='PASS'
assert final['docx_sha256']==ind['candidate_sha256']==visual['docx_sha256']==sha(RUN/'Lunar_Colony_Report_Plus.docx')
doc=Document();record=[]
for sec in doc.sections:
    sec.page_width=Cm(21);sec.page_height=Cm(29.7);sec.left_margin=sec.right_margin=sec.top_margin=sec.bottom_margin=Cm(2.54)
    sec.header_distance=sec.footer_distance=Cm(1.27)
def fonts(style,name='宋体',size=11,bold=False):
    st=doc.styles[style];st.font.name='Times New Roman';st.font.size=Pt(size);st.font.bold=bold;st.font.color.rgb=RGBColor(0,0,0)
    rp=st.element.get_or_add_rPr();rf=rp.find(qn('w:rFonts'))
    if rf is None:rf=OxmlElement('w:rFonts');rp.insert(0,rf)
    for k,v in [('ascii','Times New Roman'),('hAnsi','Times New Roman'),('eastAsia',name),('cs','Times New Roman')]:rf.set(qn('w:'+k),v)
    for k in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
        if qn('w:'+k)in rf.attrib:del rf.attrib[qn('w:'+k)]
    st.paragraph_format.line_spacing=1.3;st.paragraph_format.space_after=Pt(4)
for name in ['Normal','Title','Heading 1','Heading 2','Heading 3','Header','Footer']:
    fonts(name,'黑体' if name in ['Title','Heading 1','Heading 2','Heading 3'] else '宋体',16 if name=='Title' else 13 if name=='Heading 1' else 11.5 if name=='Heading 2' else 11,name in ['Title','Heading 1','Heading 2','Heading 3'])
for name in ['Heading 1','Heading 2','Heading 3']:
    doc.styles[name].paragraph_format.keep_with_next=True;doc.styles[name].paragraph_format.space_before=Pt(8)
def p(text='',style=None):
    para=doc.add_paragraph(text,style);record.append(text);return para
def h(text,level=1):return p(text,'Heading '+str(level))
def field(para,code,cached):
    for kind in ['begin','instr','separate','text','end']:
        r=OxmlElement('w:r')
        if kind=='instr':x=OxmlElement('w:instrText');x.set(qn('xml:space'),'preserve');x.text=' '+code+' '
        elif kind=='text':x=OxmlElement('w:t');x.text=str(cached)
        else:x=OxmlElement('w:fldChar');x.set(qn('w:fldCharType'),kind)
        r.append(x);para._p.append(r)
def table(headers,rows,widths):
    t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    borders=OxmlElement('w:tblBorders')
    for tag in ['top','bottom','left','right','insideH','insideV']:
        b=OxmlElement('w:'+tag);b.set(qn('w:val'),'single');b.set(qn('w:sz'),'4');b.set(qn('w:color'),'D9D9D9');borders.append(b)
    t._tbl.tblPr.append(borders)
    for i,w in enumerate(widths):t.columns[i].width=Cm(w)
    for ri,items in enumerate([headers,*rows]):
        row=t.rows[0]if ri==0 else t.add_row();trpr=row._tr.get_or_add_trPr()
        no=OxmlElement('w:cantSplit');trpr.append(no)
        if ri==0:rep=OxmlElement('w:tblHeader');trpr.append(rep)
        for ci,item in enumerate(items):
            cell=row.cells[ci];cell.width=Cm(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            pr=cell._tc.get_or_add_tcPr();mar=OxmlElement('w:tcMar')
            for tag,value in [('top',55),('bottom',55),('left',65),('right',65)]:
                el=OxmlElement('w:'+tag);el.set(qn('w:w'),str(value));el.set(qn('w:type'),'dxa');mar.append(el)
            pr.append(mar);para=cell.paragraphs[0];para.paragraph_format.line_spacing=1.2;para.paragraph_format.space_after=Pt(0)
            para.paragraph_format.keep_with_next=ri==0;para.alignment=WD_ALIGN_PARAGRAPH.LEFT
            run=para.add_run(str(item));run.font.name='Times New Roman';run.font.size=Pt(10.5);run.bold=ri==0
            rf=run._r.get_or_add_rPr().get_or_add_rFonts();rf.set(qn('w:eastAsia'),'宋体')
            if ri==0:shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E8EDF2');pr.append(shade)
    space=p('');space.paragraph_format.line_spacing=Pt(2);space.paragraph_format.space_after=Pt(1)
    return t
def fmt_scope(value):
    if isinstance(value,list):return '；'.join(str(x)if isinstance(x,str)else json.dumps(x,ensure_ascii=False)for x in value)
    if isinstance(value,dict):return '；'.join(str(k)+'：'+str(v)for k,v in value.items())
    return str(value)

title=p('修改说明与后续完善计划','Title');title.alignment=WD_ALIGN_PARAGRAPH.CENTER
p('英文 Lunar Colony Report Plus 本轮受控修订记录').alignment=WD_ALIGN_PARAGRAPH.CENTER
p('2026年11月29日（北京时间）').alignment=WD_ALIGN_PARAGRAPH.CENTER
h('1 本轮结果与验收边界')
p('本轮以用户指定的XZY批注稿为唯一论文父版本，实际完成英文清稿、同批数值复跑、内容追踪及文稿验收。既有模型、参数、目标、约束与核心求解代码未修改。新稿为可编辑DOCX；日志、表图、闭环数据与检查用PDF保留在本轮目录。本Agent本轮未执行Git提交、推送、上传、合并PR或改变远程配置。')
p(f"英文稿实际总页数为{final['total_pdf_pages']}页；计页部分为{final['counted_pages']}页，包含摘要、目录、正文和单页Agency Letter。物理第1页工作封面、第{final['references_physical_page']}页起References及第{final['appendix_physical_page']}页起Appendix按教师指南排除。计页边界依据实际Word PDF，而非目录缓存或估计。")
p('用户在执行中明确表示封面无需按教师身份字段补齐，之后自行人工制作。因此本轮仅修正月球题名并采用本轮日期的简洁工作封面；成员姓名、学号、课程代号、Section、Group与导师不虚构，也不把封面身份完整性记为已通过。正式提交前仍需用户完成这部分，并检查是否影响分页。')
p('已验证范围：指定情景下的复跑、数值与主张映射、文稿结构/数学表达/引用及检查过的版式。存在风险但已明确限定：每港运力解释、未来设备和故障支持、外部服务就绪、长期维修/价格与环境代理。尚未验证：全部真实工程有效性、完整生命周期影响、未取得的课程Rubrics与人工作者最终签核。本轮文稿验收不等于全部研究门禁或课程提交批准。')
p('当前独立复核结论：'+str(ind.get('verdict','PENDING'))+'。其范围和遗留项见第10节；本文不会把同一主Agent自检或旧PASS当作独立结论。')

h('2 父版本与证据冻结')
git=load('git_start.json');p('工作分支：'+git.get('branch --show-current','').strip()+'；父commit：'+git.get('rev-parse HEAD','').strip()+'。启动工作树保留用户已有内容；新增教师文件、模型目录、XZY目录均未覆盖。')
if(E/'git_end.json').exists():
    ge=load('git_end.json');p('结束观察HEAD：'+ge['current_head']+'。'+('执行期间出现并发提交，部分启动时未跟踪的原始资料及本轮证据进入该提交；未归因给本Agent，也未把新稿冒称已提交。原始资料仍按启动SHA核对，最终候选另外绑定文件SHA。'if ge['head_changed_during_run']else'与启动HEAD一致。')+'完整只读观察见git_end.json。')
p('父稿：XZY修改report版/Lunar_Colony_Report_With_Comments (1).docx。提取202个正文直属段落、9个表对象、8处原生数学式、8个绘图对象和84条批注；插入/删除/移动及属性修订均为0。段落P编号为零基提取锚点，绝非渲染页码；单元格批注另按表/行/列重新定位。')
manifest=load('original_files_start.json');by={x['path']:x for x in manifest}
critical=[
 'XZY修改report版/Lunar_Colony_Report_With_Comments (1).docx',
 '3. BUS2003_Group Assignment Guideline (4).docx',
 'MCM_B_v9_建模/MCM_B_v9/evidence/2026_MCM_Problem_B.pdf',
 'MCM_B_v9_建模/MCM_B_v9/MCM_B_v9_建模修订与独立验证说明.docx',
 '月球基地_编程组交付包_修订版/复跑程序/construction_v9.py',
 '月球基地_编程组交付包_修订版/复跑程序/water_v9.py',
 '月球基地_编程组交付包_修订版/复跑程序/joint_v9.py',
 'review/report_review_matrix.md','review/report_review_matrix.csv']
for path in critical:
    p(path);p('SHA-256：'+by[path]['sha256'])
p('最终英文稿 SHA-256：'+final['docx_sha256'])
p('同批joint原始输出 SHA-256：'+sha(RUN/'isolated/program/results/joint_v9.json'))
p('完整356项原始文件清单及结束核对见evidence/original_files_start.json和original_files_after.json。关键材料逐项SHA是来源冻结；新稿内容是否保真另外通过第5节的语义/公式/数值对照判定。')
p('指定教师文件正文写BUS2003 Operation research，历史项目管理写BA2023。用户已明确指定本文件本轮适用，因此按其明文要求执行，不重复旧“适用性未确认”的阻碍；课程代号冲突保留，不冒填封面。不虚构另一个学期的Rubrics、评分权重或Excellent认证。')

h('3 采用的方法与参考范围')
table(['Skill或工具','本轮实际作用'],[
 ['apmcm-research-philosophy；or-report-structure','先核证据与任务，再定章节功能；不默认重新建模。'],
 ['apmcm-academic-writing；apmcm-paper-review','按结构、证据、英文、引用与格式四遍检查，主张—证据—解释—意义。'],
 ['or-mathematical-exposition；apmcm-model-validation','定义、域、单位、整数条件、充分界、有限目录与数值核验范围。'],
 ['apmcm-abstract；apmcm-visualization','从冻结结果反写摘要；匹配同批表图与题注、比较口径和最终可读性。'],
 ['or-report-final-qc；apmcm-independent-review','绑定最终SHA的结构/版式与真实非作者子Agent复核，不伪造历史Gate PASS。'],
 ['宿主documents/pdf','OOXML读写、原生Word数学、实际Word渲染与页面检查；无LaTeX重建。']
 ],[6.5,9.4])
p('所有使用入口均来自实际可读取的项目或当前宿主路径。旧Mac解释器和未安装全局Skills未被假称可用。模型选择保留现有解析证书和有限目录，未为了模仿范文新增遗传算法、回归或交叉验证。')
p('优先使用references中的INDEX、PAPER_REVIEW、WRITING_GUIDELINES、VISUALIZATION_GUIDELINES、REPORT_RESTRUCTURE_PLAN。本轮实际阅读以下三篇对应的完整研读卡，并采用其读者功能；本地没有随库提供这些原论文PDF或高分辨页面，因此没有声称阅读原文、复算模型或独立验证奖项。研读卡中的历史页码只作为二次资料定位。')
table(['二次研读资料','实际借鉴及原因','本报告转化'],[
 ['2429211 Dynamic Dams Model研读卡','目标层与执行层区分，资源约束连接管理洞见；适合建设与入住两阶段。','§2–3分别说明决策/状态/推导量，§4结果再接§6条件行动。'],
 ['2200084水资源分配研读卡','输入/状态/求解/终止的依赖，适合运输到水服务的阶段接续。','§3.5说明实际计算顺序，Appendix A给截止、交接及库存控制。'],
 ['2211922 Reservoir Management研读卡','主文保留关键推导，细证进入附录，适合25页双倍行距限制。','正文保留质量链、服务/整数界、水/预算模型；Appendix A保留尾货与储备细节。']
 ],[4.3,6.0,5.6])
p('未复制范文文字、参数、图片、结论或参考文献整表。版式采用黑色层级标题、普通文字TNR12、双倍行距、浅色表头和灰边框；图使用已有同批科学输出并在最终尺寸检查。新增图数和算法名不作为质量目标。')

h('4 研究主线与新旧结构')
p('主线：在既定质量需求、运输服务与故障支持下，先给出建设交付证书，再补关键设备与首年供水，以同一资源账本比较预算、入住时间界和运营排放代理，最终给出实施前提明确的机构行动。')
structure=[
 ['旧封面、P0–48目录','工作封面；Abstract；Contents','删除农业/2025残留；补结果摘要和真实Word目录。'],
 ['旧§1–4，P50–66','§1–2','业务问题、Q1–Q5对应、输入身份、假设及变量角色。'],
 ['旧§5，P68–72','§2.1；§5.1；Appendix D','单位和日历准备与模型验证分开，同批结果可追溯。'],
 ['旧§6，P75–118','§3.1–3.5；Appendix A','质量接口→滚动服务→整数证书→水→联合筛选；细证明不挤占主文。'],
 ['旧§7，P121–142','§4.1–4.2','同时给成本/时间，分开类别重选与固定30%故障。'],
 ['旧§8，P145–158','§4.3','毛净量、配置与额外预算/时间完整回答Q3。'],
 ['旧§9，P161–177','§4.4–4.5；§5.2；§6.1','政策权衡、共同环境约束、范围明确的敏感性和行动分开。'],
 ['旧§10，P179–193','§6.2；§7；Agency Letter','保留具体局限，新增独立收束和一页信。'],
 ['旧References，P196–201','References；Appendices B–D','六来源APA；字典、系数与可复现入口。']
]
table(['父稿锚点','Plus位置','实际修改与目的'],structure,[4.6,4.3,7.0])
p('全文衔接按两方向检查：顺向从题目、输入和模型走到结果/建议；反向从摘要、结论、信件的每个核心数值回查同批原输出。概念先定义再使用；建设交付、建设就绪、额外准备、完整入住四种时间终点不混写。')

h('5 核心研究含义修改前后对照')
p('以下'+str(len(CH))+'条保留原位置、原表述、依据、新位置、新表述、修改类型、研究含义及验证方法。它们保护已核验研究含义，不把错误题名或转录错误视为必须保留的原意。完整机器表为core_content_changes.json/csv。')
for i,r in enumerate(CH,1):
    h(str(i)+' '+r['change_type'],2)
    p('原位置与表述：'+r['original_location']+'；'+r['original_expression'])
    p('依据：'+r['basis']+'。新位置：'+r['new_location']+'；新表述：'+r['new_expression'])
    p('研究含义：'+r['research_meaning_changed']+'；验证：'+r['verification']+'。')

h('6 教师要求与原题任务验收')
requirements=[
 ['一页封面','物理第1页为准确月球题名工作封面；身份字段由用户后续人工完成。','页数已核验；身份完整性按用户指令排除本轮'],
 ['英文与商业问题','§1说明预算、期限、水安全和环境约束的机构决策。','已核验'],
 ['Python或Lingo','实际Python3.12隔离复跑既有分析程序；未声称使用Lingo。','已核验'],
 ['Model Building及因素','§2–3给输入/决策/输出角色与方法理由，§5给诊断和敏感性；确定性优化不伪造回归。','已核验'],
 ['Data and Variables','Table1及Appendix B分来源/情景与完整变量字典。','已核验'],
 ['Data Processing','吨/千克、日/年、物理单位与日历转换；无观测缺值，不编造插补。','已核验'],
 ['Results and Implications','§4覆盖成本/时间/供水/环境；§6给有预算、期限、外部就绪条件的行动。','已核验'],
 ['Limitations','§6.2具体列简化、受影响结论和已测范围；后续计划不替代本轮必修。','已核验'],
 ['APA及禁用Wikipedia','六条References均在正文引用，元数据与支持范围分别核验，无Wikipedia。','已核验本轮实际主张'],
 ['A4及四边2.54cm','OOXML所有节及实际PDF页面尺寸核验。','已核验'],
 ['TNR12与双倍行距','普通正文、表格、目录、题注与页眉页脚TNR12；Normal及单元格行距2倍。原生数学用Cambria数学字体和自动上下标，图内字体按科学绘图输出。','普通文字已核验；数学/图内字体范围如实区分'],
 ['严格≤25页','实际计页物理2–26，共25页；含摘要、目录、信；不擅自免计。','已核验'],
 ['References约1–2页','物理第27页一页；不擅自变成必须两页。','已核验'],
 ['Submission命名与截止','保留用户要求Plus文件名；教师Group/Section命名及Week13具体日期留提交前人工确认。','不属于本轮自动提交；未伪造截止日期'],
 ['Rubrics及AI政策','当前指南没有完整评分量表或专门AI披露条款；本轮为AI辅助修订并保留真实记录。','不评分、不签发Excellent；课程具体政策需作者核查']
]
table(['要求','实际证据/处置','状态'],requirements,[3.4,9.1,3.4])
table(['任务','正文答案及证据','验证'],[
 ['Q1三路线成本与时间','§4.1 Table2：ideal/fault、E/R/ER份额、时间与中央预算。','6条原始summary与相同建设记录'],
 ['Q2非理想运行','§4.2固定30%及重选，Table3/Figure1；7项故障归因。','整数天差、正确分母与16行补充表'],
 ['Q3首年供水和额外运输','§4.3 Table4–5、Figure2；毛/净/初始/包装、设备、预算和准备/交接增量。','water/joint同批；模块/水量/时序独立复算'],
 ['Q4环境及降低影响','§4.5代理公式/前沿、同约束三电网及零可行结果；建议明确电网和cap。','共同2904候选，350年/2.81Gt独立筛选'],
 ['Q5一页机构信','物理第26页为真实完整Agency Letter，含收件人、建议、数字、实施前提。','单页实测；与正文和摘要反查']
 ],[3.4,9.0,3.5])

h('7 数值公式引用与复现记录')
p('当前宿主文档解释器：Codex已选运行时Python3.12.14，实际docx/lxml/Pillow可用。数值与PDF诊断采用本轮隔离venv，不改全局PATH、系统Python或其他竞赛环境。依赖从PyPI官方索引安装：NumPy2.3.5、SciPy1.17.0、Matplotlib3.10.8、PyMuPDF1.26.7；pip check退出0。禁止字节码，绘图库缓存位于本轮隔离目录。')
p('静态识别了写results、figures和删除旧run_record的副作用后才复制并运行。复制保留字节；模型目录与编程目录13个源码文件因换行存在字节哈希差异，但归一化文本及AST一致，其余对应源码不冒称全部字节相同。未修改任何核心求解文件。首次预检对字节差异停止，随后查明换行原因再继续。')
commands=load('replay_commands.json')
table(['实际命令（相对隔离程序目录）','退出码','秒'],[[' '.join(r['command'][1:]),str(r['exit_code']),f"{r['seconds']:.3f}"]for r in commands],[12.3,1.6,2.0])
p('上表完整解释器、工作目录、日志SHA与输入/输出哈希见replay_commands.json、source_comparison.json及replay_result_manifest.json。run_v9五阶段为physics、water、joint、sensitivity、verify。全部9命令为本轮真实执行；未执行build_report_v9或package_v9，不宣称它们通过。')
table(['检查','实际结果','边界'],[
 ['六CSV对比','117/16/63/2/1/1行，数值单元格无变化','绝对容差1e-6、相对1e-9；不外推跨平台所有JSON字节一致'],
 ['主Agent独立标准库脚本','27/27，包括68640预算和68640代理评分','未导入项目模块；不是未参与改稿者或人工复核'],
 ['项目物理/建设/水核验','27质量链、54ODE腿；41证书/625小队列；192年度路径','只对所声明抽象模型、样例和支持范围'],
 ['LP份额子问题','ideal/fault均consistent','只核仿射两直线子问题，不是主模型LP/MILP全局证书'],
 ['核心算术','G=1154.4；年度421356；净损8427.12/25281.36；48模块/23+14舱/4800kW','962基线、回收与设备仍为团队情景'],
 ['同约束筛选','350年/2.81Gt：251、528、0','共同物理候选域；0不是零成本/零排放'],
 ['增量与比例','142.05/126.00/403.45B；预算增26.2269%、界降70.6657%','未舍入值计算，保持同建设路线/情景分母']
 ],[4.3,6.8,4.8])
p('显示数学式从父稿8处原生式和6处纯文本式整理为18个连续编号原生OMML；另有行内数学对象处理下标。增加式14、16–18来自既有环境和供水证明。式8用可编辑分式与上取整重排。每式条件、量纲及代码作用经检查；这不是对全部数学证明的机器形式化认证。')
cites=load('citation_verification.json')['items']
for r in cites:
    h(r['id']+' '+r['title'],2);p('一手来源：'+r['url']);p('实际阅读与元数据：'+r['read']+'；'+r['metadata']+'。')
    p('支持的主张：'+r['claim_support']+'。新稿位置：'+r['report_location']+'。边界：'+r['limit']+'。')

h('8 结构和逐页视觉检查')
p('宿主render_docx.py首次运行因未安装LibreOffice而失败，日志已保存。本轮改用本机Microsoft Word16的独立隐藏实例更新目录/交叉引用和ExportAsFixedFormat导出PDF；随后适配原装render_docx.py的PDF输入环节，用其原始rasterize和当前宿主Poppler生成150dpi单页PNG。未改全局Skills或渲染器，也不以成功保存代替版式验收。')
p('首轮渲染发现机构信跨页、计页超限和两处引用错误；后者来自原生公式内部旧书签ID与新书签碰撞，清理后消除。后续通过删冗余、缩短信件、表头与表注接续、科学记数、原生行内下标和附录连续安排控制版式，未缩小规定字号/行距/页边距。各候选DOCX/PDF保留供追踪。')
p('最终页面目视状态：'+str(visual.get('status','PENDING'))+'；页面记录见visual_review_report.json。每页以清晰单页图查看，检查字形、数学、题注、图例、表头/对齐、分页、孤立标题、留白和页码；图/表/公式代表页先看，再检查全页。相同图像SHA可追溯到此前已看页面，但不拿缩略图导航代替清晰页面。')
p('最终结构：无Word批注正文、commentRangeStart/End、commentReference、相关关系或未处理修订；书签名唯一、REF目标存在，渲染无Error字段；普通文字无中文占位、TODO或本机绝对路径。正文科研表注、图注、条件和References保留。实际PDF字体清单如实包含TNR12、数学字体及自动缩放的上下标，不声称图片内字符均是TNR12。')
p('发布元数据检查发现默认模板保留2013年创建日期，普通Word保存还会自动填入本机账户显示名。最后仅修正core.xml中的日期/显示名，包内其他成员逐字节相同；再以Word只读导出并比较页面PNG，保证最终Word自身与已验版式一致。没有把账户显示名当作作者签名。')
p('英文文件最终SHA绑定：'+final['docx_sha256']+'；PDF SHA：'+final['pdf_sha256']+'。本说明自身最终SHA与渲染验收在独立delivery_manifest.json中记录，避免自引用哈希循环。')

h('9 原矩阵与父稿批注闭环')
p('原21项全部保留并重新定位，历史OPEN/PASS均未直接继承。下表给出本轮实际处理及证据；旧严重度不因写作偏好降级。准确补足边界说明可以解决“缺说明”，但不等同于解决工程部署、价格或真实可靠性的所有研究问题。')
table(['ID、来源及原位置','实际处理与新位置','证据、验证及状态'],[
 [r['id']+' '+r['section']+' '+r['severity']+'\n'+r['source']+'\n'+r['original_location'],
  r['actual_action']+'\n新稿：'+r['new_location'],
  r['evidence']+'\n验证：'+r['verification']+'\n结果：'+r['result']+'\n状态：'+r['status']+'；负责人待确认'] for r in M
 ],[4.0,5.8,6.1])
p('父稿84条批注全部保留索引并处置。以下按原ID列原定位、类型/内容摘要、实际处置与新位置、验证依据。为阅读压缩长路径和长批注，完整原文及全部字段保存在comment_dispositions.json/csv，不以摘要替代原始证据。来源说明、作者声明、解释和缺陷分开；旧“已人工核验”不转为本轮人工独立签核。')
for r in C:
    h(r['id']+' '+r['type'],2)
    summary=r['original_comment'] if len(r['original_comment'])<=160 else r['original_comment'][:157]+'…'
    p('原定位：'+r['original_location']+'；原意：'+summary)
    p('处理：'+r['actual_action']+' 新稿：'+r['new_location']+'。证据：'+r['evidence']+'。结果：'+r['result']+'；状态：'+r['status']+'。')

h('10 独立复核与本轮新增问题')
reviewer=ind['reviewer'];reviewer_name=reviewer['agent']if isinstance(reviewer,dict)else str(reviewer)
p('审阅者：'+reviewer_name+'。其未参与英文改稿，未编辑核心代码或原始材料；与主Agent同模型，属于子Agent只读复核，不等同于人类或跨模型评审。候选版本：'+ind['candidate_sha256']+'。')
h('实际核查范围',2)
p('以下按审阅者最终记录逐项列示；原始复算源码、结果和完整范围保存在independent_review.json，未用主Agent总结替代核查。')
for i,item in enumerate(ind['actual_scope'],1):p(str(i)+'. '+item)
h('未覆盖范围与限制',2)
for i,item in enumerate(ind['not_checked'],1):p(str(i)+'. '+item)
p('结论：'+str(ind.get('verdict','PENDING'))+'；完整记录见independent_review.md/json。若首轮要求修改，修正及新SHA复验另留记录，不把旧候选批准套用到最终文件。')
if(E/'independent_review_round1_partial.json').exists():
    p('首轮子Agent曾因usage limit中断，未签发最终结论；其已收到的数值核对和P2发现由主Agent如实归档为independent_review_round1_partial.json，不能当作批准。随后由同一未参与改稿的审阅者恢复，对新冻结SHA复核并另出当前结论。')
findings=ind.get('findings',[])
for r in findings:
    h(r['id']+' '+r['severity']+'（已修复并验证）',2)
    p('位置：'+r['location']+'。原问题：'+r['issue'])
    p('修正：'+r['repair']+' 发现关系：'+r['origin']+'。')
    p('核验依据：'+r['evidence']+' 验收：'+r['acceptance'])
newissues=[
 ['NEW-01 P1/证据','父稿C33缺同批完整joint原输出。','本轮9命令完整隔离复跑，原始joint/phase与同批表图齐备；不是跨包拼ID。'],
 ['NEW-02 P2/来源','模型/编程13文件字节哈希不同。','归一化文本及AST证实仅换行；原始文件保留，复制字节一致。'],
 ['NEW-03 P1/生成稿','首轮Fig4/Tab7引用失效。','旧数学对象内部书签ID碰撞已定位、清理并重渲染；最终REF目标及字段核验。'],
 ['NEW-04 P1/生成稿','首轮页数超限，机构信签名跨页。','删冗余、合理附录和单页信；最终实际计页25，信件1页。'],
 ['NEW-05 P2/对象与格式','父稿中文理解图、旧编号与部分纯文本公式。','逐对象去向登记、英文论证接替、18原生显示数学式及统一表图/字段。'],
 ['NEW-06 P2/候选稿精度','Table6表头断词；specific impulse名称、部分行内下标及接收跨度表述不精确；C10/C11通用处置错配。','统一修正列宽、术语和原生行内数学；对照既有证明澄清接收不等式及日历日跨度；两条批注分别重定位至导出与模型依据。冻结新SHA后复验。'],
 ['NEW-07 P2/模板元数据','新建DOCX保留默认2013创建日期；Word保存自动填入账户名。','仅清理core.xml，正文等所有其他包成员字节一致；最终只读渲染并以页面SHA及新文件SHA绑定复验。'],
 ['NEW-08 P3/说明可读性','中文说明将审阅原始字段串联显示，逐公式操作使用了过于通用的描述。','改为正常中文分项记录；分别说明原式4的索引修正和原式8的版式重排。英文稿、核心数学和数值不变。']
]
table(['ID/等级','发现及影响','处理与验收'],newissues,[3.8,5.0,7.1])
p('个人风格偏好未被包装成数学错误；将长概念图改为英文叙述是篇幅与阅读选择，未改变模型。未授权的大模型调整、双口径重算或新工程研究均未执行。')

h('11 对象去向与原始文件保持')
p('父稿9表→清稿13表：原输入和字典扩展至完整参数/系数，新增Q3增量、验证与同约束电网表。8个图对象→5个同批科学图：3幅含中文理解图移入英文叙述，1幅英文模块示意的依赖关系转入模型/方法；原初始水柱图改由完整Table4表达，新增准备图和故障输入附录。8原生式+6纯文本式+4既有证明显式化=18个显示式，另补行内下标。六条References保留且规范。')
table(['对象','原定位','实际去向及理由'],[[r['type'],r['source'],r['destination']+'；'+r['action']]for r in OB],[3.0,3.4,9.5])
after=load('original_files_after.json')
p('结束哈希核对：'+str(after['checked'])+'项原始文件逐SHA-256比较；变化'+str(len(after['changes']))+'项。未删除、重命名、覆盖或自动合并原始DOCX/模型/数据/代码/结果。本Agent新增范围仅为本轮review子目录；原资料从未跟踪转为跟踪的Git状态变化另按第2节记录，不误报为内容改动。')
if after['changes']:p('变化明细：'+fmt_scope(after['changes']))

h('12 后续完善计划')
p('以下是已准确披露的研究边界、用户明确延后的封面/提交工作或进一步提升机会，不能用于转移本轮缺式、错数、错号、必答任务或同批证据缺口。负责人均待用户与共同作者确认；不编造时间承诺。')
plans=[
 ('封面和提交信息','缺真实组员/学号、课程代号、Group、Section及适用学期/截止日期。','影响教师封面字段和最终提交命名，不改变研究结果。','用户按本学期记录人工填写；完成后重新检查目录、页码和25页计数。','信息完整、无不实模板、文件名符合教师规则，计页边界保持。','人工确认；用户已明确延后。'),
 ('179000运力口径','缺教师或官方关于每港/合计的澄清。','影响所有容量、时间与资源预算；当前只支持已声明每港情景。','先取得权威解释；若仍需双情景，另提交参数分叉与全链重算方案。','两口径输入冻结、同批约束/数值核验、完整图文影响表，不择优隐去。','是；改变容量/核心结果须先批准。'),
 ('外部服务部署与长期更新','缺仓库/机器人接收建设和维护更新的真实质量、时间与可用性。','影响保证前提及能否实际部署，成本系数不能补物理闭合。','取得供应商服务/工程设计，另建部署和更新物资流方案。','所有新增质量、工期与容量闭合，原候选及阶段接续重新检查。','是；实质模型/输入方案须先批准。'),
 ('需求和水系统有效性','缺月面实测生活医疗需求、长期处理/隔离/水质与设备服务证据。','影响G、η、库存/模块和数量保证是否对应真实服务。','获取可靠需求分项与设备试验资料；验证回收、净电力、隔舱污染和维修。','量纲与来源清楚，试验覆盖拟用范围，数量与质量分别验收。','若改参数/约束或核心结论，需要批准。'),
 ('更细敏感性与稳定标识','已有离散19点但缺准确切换阈值和高阶交互；跨环境内容键有历史漂移。','影响局部边界推断和不同批次机械连接，不影响本轮同批表图。','先提出小范围边界/交互试验；标识稳定化作为核心代码建议另评。','每格输入可追溯，范围内约束重核；跨环境以决策/数值和指纹比较。','新实验或核心代码改动先批准。'),
 ('经济与环境外部证据','缺未来报价/长期更新供应、全生命周期清单及非CO₂/核/生态影响。','影响实际预算预测和环境全局排名；当前是具名情景与运营代理。','采购报价与可验证工程清单；先界定LCA边界、融资/技术变化方案。','来源支持具体系数，范围完备且不把未计入项当零；重验前沿/建议。','扩展研究边界或改变核心结论先批准。'),
 ('课程最终审核和人工签核','缺真实Rubrics、专门AI政策及共同作者最终签核。','影响评分判断、学术诚信披露形式和提交批准；不阻碍已指定指南下的本轮改稿。','作者核对当期Rubrics/AI规则，按实际辅助过程披露；人工审阅冻结版本。','逐条依据与真实记录对应，不虚称未使用AI，不代签或伪造Excellent。','人工决定；本轮无自动提交授权。')
]
for i,(title,gap,impact,method,accept,approval)in enumerate(plans,1):
    h(str(i)+' '+title,2);p('缺失证据：'+gap);p('影响：'+impact);p('拟用资料/方法与产物：'+method);p('通过标准：'+accept);p('是否涉及重大决定：'+approval+' 负责人：待确认。')

h('13 交付文件与证据索引')
p('主要交付：Lunar_Colony_Report_Plus.docx 与本《修改说明与后续完善计划.docx》。PNG和PDF用于内部验收，不替代可编辑Word。最终两份文件的SHA、解释文档页面检查及原始文件核对结果统一见delivery_manifest.json。')
table(['证据文件（本轮目录内）','用途'],[
 ['execution_plan.md；evidence/git_start.json','授权范围、父版本和实际分支/状态。'],
 ['parent.json/txt；teacher.json/txt；problem.txt','父稿、84批注、教师原文与原题定位。'],
 ['source_comparison.json；source_differences.json；write_effects_static.json','字节/语义版本关系与写文件副作用。'],
 ['replay_commands.json；replay_01–09.log；replay_result_manifest.json','复跑命令、退出码、耗时、原始输出和批次。'],
 ['report_facts.json；independent_numeric_checks.json','未舍入指标及独立27项数值检查。'],
 ['matrix_closure.json/csv；comment_dispositions.json/csv','21矩阵及84批注的完整逐项处置。'],
 ['core_content_changes.json/csv；object_dispositions.json/csv','核心含义、公式/表图/引用去向。'],
 ['citation_verification.json；references_web.json','元数据、主张支持和一手访问范围。'],
 ['report_final_qc.json；visual_review_report.json；independent_review.md/json','最终SHA绑定的机器、逐页视觉与非作者复核。'],
 ['four_pass_record.json；closure_bindings.json；git_end.json','四遍检查、21/84闭环版本绑定和并发HEAD变化的只读记录。'],
 ['metadata_cleanup.json','默认模板日期及自动账户显示名的清理，包内其他成员字节一致。'],
 ['original_files_start/after.json；delivery_manifest.json','原始文件不变与最终交付指纹。']
 ],[8.7,7.2])

for root in [doc.element,doc.styles.element]:
    for border in list(root.iter(qn('w:pBdr'))):border.getparent().remove(border)
head=doc.sections[0].header.paragraphs[0];head.alignment=WD_ALIGN_PARAGRAPH.RIGHT;head.add_run('Report Plus 修改与验证记录')
foot=doc.sections[0].footer.paragraphs[0];foot.alignment=WD_ALIGN_PARAGRAPH.CENTER;field(foot,'PAGE','1')
doc.core_properties.title='修改说明与后续完善计划';doc.core_properties.author='';doc.core_properties.last_modified_by='';doc.core_properties.comments=''
now=datetime.datetime.now(datetime.timezone.utc);doc.core_properties.created=now;doc.core_properties.modified=now
output=RUN/'修改说明与后续完善计划.docx';doc.save(output)
(E/'change_note_build.json').write_text(json.dumps({'sha256':sha(output),'report_sha256':final['docx_sha256'],'matrix_rows':len(M),'comments':len(C),'core_changes':len(CH),'independent_verdict':ind.get('verdict'),'visual_status':visual.get('status'),'paragraphs':len(doc.paragraphs),'tables':len(doc.tables)},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'file':str(output),'paragraphs':len(doc.paragraphs),'tables':len(doc.tables)},ensure_ascii=False))
