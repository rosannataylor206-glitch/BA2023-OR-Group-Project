from pathlib import Path
import csv,hashlib,json,re,zipfile
from lxml import etree
RUN=Path(__file__).resolve().parents[1];ROOT=RUN.parents[1];E=RUN/'evidence'
P=json.loads((E/'parent.json').read_text(encoding='utf-8'))
F=json.loads((E/'report_facts.json').read_text(encoding='utf-8'))
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
def dump(name,x):(E/name).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def csvwrite(name,rows):
    with (E/name).open('w',encoding='utf-8-sig',newline='')as s:
        writer=csv.DictWriter(s,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
with (ROOT/'review/report_review_matrix.csv').open(encoding='utf-8-sig',newline='')as s:old=list(csv.DictReader(s))
matrix_specs=[
 ('Title','P0','父稿P0–8仍有农业题名与2025日期；用户已指定月球研究且封面身份字段人工完成。','以准确月球题名及本轮修订日期建立简洁工作封面，移除不实模板信息；身份字段按用户后续指令排除本轮验收。','封面','问题原文p1–2；本轮用户封面指令；OOXML与封面渲染','已修复并验证'),
 ('Abstract','P1','父稿P49–50之前无独立摘要。','新增方法、三路线结果、固定份额故障、供水、联合预算和环境筛选摘要，反查同批输出及条件。','Abstract','report_facts.json；数值反查；摘要页渲染','已修复并验证'),
 ('Introduction','P2','父稿P50将引言、工作注和问题标题混成一段。','说明业务决策冲突、两条路线与水的耦合，明确Q1–Q5答案去向。','§1','问题p2；结构映射；正文衔接检查','已修复并验证'),
 ('Problem Restatement','P1','父稿P51–55为普通段落且Q5缺真实信件。','以紧凑问题—章节映射承接原题，Q1–Q4由结果回答，Q5另成单页信。','§1、§4、Agency Letter','原题五问逐项验收；信件起止页','已修复并验证'),
 ('Assumptions','P1','父稿P57–66及表1已有分类，但179000口径及外部服务前提不集中。','保留每港情景并明示题意歧义未获官方澄清；分清日历、水需求、故障、未来设备、价格与电网身份；不改任何输入。','§2、§6.2、Appendix B','原题、指定代码与证明、来源分级；不是双口径新实验','已修复并验证'),
 ('Notations','P2','父稿表2有中文工作注；P85的阶段j与货损j混用。','字典区分决策、状态和推导量；阶段下标改i，保留货损j；区别质量倍率β、服务βᵢ、周期P与水Pₜ。','§2.2、§3、Appendix B','逐式定义/单位检查；可编辑OMML','已修复并验证'),
 ('Mathematical Modeling','P1','父稿P75–118公式表达及硬件口径需对照新版本。','保持质量链、服务、库存与联合模型；100Mt不含增量硬件；补v/k量纲及正斜率条件，单列4Q/5Q/6Q。','§3、Appendix A','指定模型证明/代码；公式映射与27项独立检查','已修复并验证'),
 ('Solution Methodology','P1','父稿P89有有限评估说明但方法分工分散。','明确闭式充分证书和有限目录枚举的主流程；LP、ODE分别为子问题/物理核验，非MILP主求解。','§3.5、§5.1、Appendix D','run_v9与LP脚本；实际9命令；有限候选定义','已修复并验证'),
 ('Q1 Results','P2','父稿P123–142时间基本可用，但三路线成本比较未完整并列表示。','六行表同时给理想/故障、三路线份额、时间和中央预算；与固定30%图分开，保留50年容量松弛论证。','§4.1、Tables 2–3、Figure 1','同批construction_summary与基线；原始整数天；独立算术','已修复并验证'),
 ('Q2 Results','P2','父稿P129–137已区分固定/重选，需重核及归因解释。','保留固定30%增加42.07年/15.68%；解释移除地面关闭时固定无改善而重选245.32年的瓶颈转移。','§4.2','同批16行归因表；非平均延误/概率；未舍入分母','父稿已经解决，本轮重新核验通过'),
 ('Q3 Results','P2','父稿P145–158有毛净量和配置，但额外预算/准备时间未完整回答。','保留六水策略，补工作水/净水/包装、安装与保守采购区别；列同路线额外预算142.05/126.00/403.45B及准备与交接增量。','§4.3、Tables 4–5、Figure 2','同批water与joint原输出；模块/罐/功率复算；同基准差额','已修复并验证'),
 ('Q4 Results','P2','父稿P168–173缺完整同约束电网与零可行情景。','明确运营代理边界和5项系数；列350年/2.81Gt同约束251/528/0及对应预算/工期/代理。','§4.5、Table 7、Figure 4、Appendix C','同批中央/低/高网CSV；独立遍历2904候选','已修复并验证'),
 ('Q5 Results / Letter','P1','父稿P55要求一页信，但未见信件成品。','形成含收件人、容量门槛、预算/工期/水/环境数字和实施条件的独立一页信。','Agency Letter','原题p2；Word实际单页；摘要/正文反查','已修复并验证'),
 ('Sensitivity Analysis','P1','父稿表7仅定性描述及Day4来源。','列19点实际范围、粗细目录区别、是否重选、零故障并非ideal；说明250kt与4MW是已测案例而非精确阈值。','§5.2、Table 9','同批sensitivity19cases/4872实例；7项单因素归因；3网格','已修复并验证'),
 ('Model Validation','P1','父稿P72主要沿用保存检查，未说明当前LP与完整同批原始输出。','本轮复跑9命令并记录范围；分开项目核验、27项独立脚本和未参与改稿的子Agent；不认证现实工程。','§5.1、Table 8、Appendix D','实际日志/退出码/哈希/容差；LP两个案例；独立复核另列','已修复并验证'),
 ('Strengths and Limitations','P2','父稿P185–193已有具体局限。','保留物理/长期设施/价格/环境边界，补容量歧义、粗网格范围；优点关联实际物理物品和账本证据。','§6.2','指定证明边界；来源身份；主张范围检查','父稿已经解决，本轮重新核验通过'),
 ('Managerial Implications','P2','父稿表8已有条件化行动，但待与新证据和就绪门槛衔接。','先检查几十年目标与服务合同，再按预算/期限/水独立/环境选择；把可核查采购条件具体化。','§6.1、Agency Letter','同批代表策略、容量松弛、同约束筛选；不虚构采纳','已修复并验证'),
 ('Conclusion','P1','父稿P179–193以Main Findings结束，缺独立收束。','新增独立结论，回收运输、故障、供水和联合环境决策，末句衔接信件；无新模型/结果。','§7','与§4–6及摘要/信件数字双向比对','已修复并验证'),
 ('References','P2','父稿六条真实来源支持范围需再查。','本轮重新访问一手页/相关内容；APA双向核对；NTRS使用20190032556，JPL更新实际检索日；不扩张引文用途。','References及对应正文','references_web.json、引用核验表；无Wikipedia','已修复并验证'),
 ('Appendix / Reproducibility','P1','父稿无统一复现附录，同批joint原输出缺口被批注C33指出。','补证书细节、完整字典/系数、同批运行指纹与相对研究入口；不暴露本机路径或写作工具。','Appendices A–D','实际run_record、原始joint、阶段注册表、6CSV和27检查','已修复并验证'),
 ('Contents / Figures / Equations','P1','父稿P9–48旧目录，P62/64/85中文，P102–117旧公式号，表号重复。','重建Word目录与书签/SEQ/REF；8原生式保留含义并扩为18显示式，6纯文本式转OMML，8旧图对象逐项登记去向。','全文、对象去向表','OOXML批注/锚点/修订/字段；全部最终页面；对象映射','已修复并验证')
]
assert len(old)==len(matrix_specs)==21
matrix=[]
for i,(section,severity,position,handling,newloc,evidence,status)in enumerate(matrix_specs,1):
    matrix.append({'id':f'RM-{i:02d}','source':'历史report_review_matrix 第'+str(i)+'项','section':section,'severity':severity,
    'original_location':position,'evidence':evidence,'actual_action':handling,'new_location':newloc,'verification':'本轮数值/结构/引用/逐页检查，详见绑定最终SHA的验收证据','result':status,'status':status,'owner':'用户与共同作者待确认','original_matrix_record':old[i-1]})
dump('matrix_closure.json',matrix)
flat=[{k:v for k,v in r.items()if k!='original_matrix_record'}for r in matrix];csvwrite('matrix_closure.csv',flat)

# Comment anchors include cells and multi-paragraph ranges, not only direct
# body paragraphs. Source statements are checked, not assumed to be defects.
with zipfile.ZipFile(ROOT/P['file'])as z:tree=etree.fromstring(z.read('word/document.xml'))
body=tree.find('w:body',NS);topps=body.findall('w:p',NS);tables=body.findall('w:tbl',NS)
def anchors(cid):
    out=[]
    for n in tree.findall('.//w:commentRangeStart',NS):
        if n.get(qn:='{'+NS['w']+'}id')!=cid:continue
        anc=n
        while anc.getparent()is not None and anc.getparent()!=body:anc=anc.getparent()
        if anc.tag==qn.replace('id','p') and anc in topps:out.append('P'+str(topps.index(anc)))
        elif anc in tables:
            tableidx=tables.index(anc);cell=next((a for a in n.iterancestors()if a.tag=='{'+NS['w']+'}tc'),None);row=cell.getparent()if cell is not None else None
            ri=anc.findall('w:tr',NS).index(row)+1 if row is not None else None
            ci=row.findall('w:tc',NS).index(cell)+1 if row is not None else None
            out.append(f'原表{tableidx+1} 第{ri}行第{ci}列')
        else:out.append('正文嵌套对象')
    return out or ['范围锚点未找到；已按完整批注正文核查']

# Every comment receives an individually indexed decision. Grouped lookup
# provides consistent scientific handling while retaining the original text.
groups=[
 (range(0,1),'修改建议','§1、§2.1','保留指定运力基线的限定，并与三港/十站及每港情景明确连接。','问题原文；ConstructionInputs；§2.1'),
 (range(1,6),'来源说明/作者声明','§2.1、Table 1、Appendix A','重新核对题给/公开常数/团队情景的分类及毛提升、均衡日历；作者“已人工核验”不作为本轮独立证据。','原题；指定construction源码与证明'),
 (range(6,10),'来源说明/作者声明','§2.1–2.2、§3.1','核对JPL常数及NTRS900秒概念上下文；补模型接口说明，保留理想化范围，不将旧查验声明当当前认证。','JPL/NTRS一手页面；physics_v9原始输出及证明'),
 (range(10,11),'来源说明/结果导出','§5.1、Table 8、Appendix D','核对结果导出的组织、完整性和溯源；本轮原输出、117行主导出及其余5表在同一批次生成，比对数值而不沿用旧包路径或内容ID。','programming_handoff.py；同批joint/water/physics原输出；replay_commands.json；六CSV对比'),
 (range(11,12),'来源说明/模型依据','§3.2–3.5、§5.1、Appendix A及D','对照用户指定模型说明与construction/water/joint证明和实现，重新核验变量、阶段衔接及检查范围；来源说明不等于全部研究已获独立认证。','指定MCM_B_v9_建模修订与独立验证说明.docx；construction/water/joint证明及源码；本轮实际日志'),
 (range(12,13),'来源说明/物理假设','§2.2、§3.1','将指定physics_v9证明中的简化轨道和返回质量接口转成英文，保留圆形共面、瞬时脉冲及有限任务族边界。','指定proofs/physics_v9.md；chosen_mission及源码'),
 (range(13,29),'来源说明/解释','§2.2、§3.2–3.5、§6.2','将物理、日历、相关故障、供水、外部就绪与账本条件拆成可读英文；按对应证明复核，不导入旧目录路径。','指定construction/water/joint/cost证明与源码'),
 (range(29,31),'修改建议/解释','§2.2、Appendix B','保留s为有限目录决策，N、备用和期限为证书推导输出的分类；清除中文工作注。','share_catalogue与_route_plan；变量字典'),
 (range(31,33),'来源说明','§2.1、§3.5','核对365日物流和恒星日各自用途及实际数据生成链；不写未执行的插补、标准化或概率估计。','JPL；physics/joint/programming_handoff源码'),
 (range(33,34),'待核实问题','§5.1、Appendix D','在完整隔离副本复跑9命令，生成同批joint和阶段注册表、表图及补充结果，填补原始输出缺口。','replay_commands.json；result_manifest；6表比对'),
 (range(34,35),'来源说明','§4.1–4.4','所有差额、比例和日年转换先用原始精度计算再舍入；百分比保持对应基准分母。','report_facts.json；27项独立核算'),
 (range(35,36),'作者声明/状态','§5.1、Appendix D；中文验收范围','本轮实际重新获得41证书/20对照/625小例检查结果；仍区分项目检查、子Agent复核与未完成的人工作者签核。','本轮independent_v9.json；独立审阅记录；用户后续确认事项'),
 (range(36,44),'来源说明/数学解释','§3.1、Equations 1–3','逐项对照质量链与返程资源、全储存期损失、21点比较及5/15/20天分别取界；保持条件含义。','physics_v9.md、原始chosen_mission、NASA方程'),
 (range(44,49),'来源说明/数学解释','§3.2–3.3、Equation 5、Appendix A','重新核验串接定理、任意n日均衡日历、4Q整批扣除与有限份额目录；阶段下标改i，保留货损j。','Network Calculus §1.4.3；construction证明/代码'),
 (range(49,58),'来源说明/数学解释','§3.2–3.3、Equations 4及6–8、Appendix A','保留滚动部分窗口、三类损失、预部署备用、仿射下界及正斜率充分期限；v≤0不夸大为所有排程不可能。','construction_v9证明与_route_plan；整数证书与独立检查'),
 (range(58,63),'来源说明/结果解释','§4.1、Table 2','重核一般材料交付的计时终点和类别重选，保留26.357498%/29.063479%与并行瓶颈解释。','construction_summary及同批baseline；整数天数'),
 (range(63,69),'来源说明/结果解释','§4.2、Table 3、Figure 1','重核固定30%与类别重选口径、原始天数、42.07年/15.68%、地面关闭归因和245.32年重选结果。','同批fixed baselines及16行故障归因CSV'),
 (range(69,73),'结果解释/建议','§4.1、§6.1、Agency Letter','保留具名中央理想建设预算；按目标给条件行动；用独立容量松弛而非大上界排除50年目标。','同批建设成本；849500×50独立算术'),
 (range(73,75),'对齐说明','§4.2–4.4','明确300.72年一般建设与303.99年完整入住不同终点；完整策略须联合供水、预算与环境。','joint阶段时序；27项独立核算'),
 (range(75,76),'来源说明/敏感性','§5.2、Table 9','保留250000t是已测粗目录压力案例，结果为全R；补实际范围和目录区别，不称精确阈值。','本轮sensitivity warehouse_limit_250000'),
 (range(76,78),'管理建议/对齐','§6.1、Agency Letter','把建设结论接入完整决策层，并保留50年容量条件与新扩容研究需批准的边界。','完整策略；容量松弛；用户模型变更授权边界'),
 (range(78,84),'引用来源说明','References及§1–3','逐条复核6个一手来源与实际引用用途；NTRS使用20190032556，JPL按实际检索日；不把文献真实性扩张成全部模型认证。','references_web.json；citation_verification.json')
]
comments=[]
for c in P['comments']:
    i=int(c['id']);g=next(g for g in groups if i in g[0]);_,kind,newloc,handling,proof=g
    comments.append({'id':'C'+str(i),'source':'父稿Word批注','type':kind,'severity':'来源/解释记录，无独立缺陷等级'if '待核实'not in kind and '修改建议'not in kind else('P1'if i==33 else'P2'),
      'original_location':'；'.join(anchors(c['id'])),'original_comment':c['text'],'evidence':proof,'actual_action':handling,'new_location':newloc,
      'verification':'核对原批注所述对象与指定版本/本轮实际输出；正文位置及最终结构复核','result':'来源/声明经核对并妥善转化'if'待核实'not in kind else'缺口已补齐并核验',
      'status':'已修复并验证'if i==33 or'修改建议'in kind else'父稿说明已核查处理','owner':'待确认'})
assert len(comments)==84 and len({c['id']for c in comments})==84
dump('comment_dispositions.json',comments);csvwrite('comment_dispositions.csv',comments)

changes=[
 ('P0–8','Optimizing Agricultural Crop Allocation / December 15, 2025','原题p1–2；用户指定研究对象','封面','Lunar Colony Construction and First Year Water Supply / 29 November 2026','依据证据修正错误','研究对象纠正；原有效月球研究未变','题名/日期及模板扫描'),
 ('P50–61','Introduction / Problem Restatement / Data 与工作图混在长段','原题五问；教师Guideline','§1–2','业务问题→任务映射→输入身份→边界','调整结构或位置','否','章节映射与衔接检查'),
 ('表1 / P57–60','179000 t/year each harbour','原题歧义；ConstructionInputs原值','§2.1','Adopted per-harbour scenario; no official clarification claimed','仅改善表达','否；未改数值或假设','原题逐字边界与输入哈希'),
 ('P61 / 假设','Ready external services / excluded facility logistics','joint证明§5','§2.2、§6.1–6.2','Required readiness before first cargo; provider deployment remains outside ledger','调整结构或位置','否','保证前提与管理门槛对应'),
 ('表2 / P64','s是决策；N/S/H为辅助输出（含中文）','share_catalogue/_route_plan','§2.2、Appendix B','Separate decisions, states and derived certificate quantities','仅改善表达','否','变量字典及域/单位'),
 ('P76–80 / Eq1–3','AT/AL；ML/β；g/χ','模型原生式、physics证明与NASA方程','§3.1 / Eq1–3','保留原生质量链，清理内部书签，统一12pt','仅改善表达','否','原数学树与语义逐项检查'),
 ('P85 / Eq4','β_j stage index; comment 后续改i','服务串接定理；货损j另有意义','§3.2 / Eq5','β_i; min_i R_i; sum_i T_i','依据证据修正错误','否；仅消除符号冲突','只改阶段索引节点'),
 ('P92 / Eq5','b_B(n) rolling count','construction证明§1','§3.2 / Eq4','保留任意平移/部分窗口的同一包络','调整结构或位置','否','源式与条件比对'),
 ('P94–98 / Eq6–8','S(H), L(H), H=ceil((m+k)/v)','construction证明§3–4；源码','§3.3 / Eq6–8','保留充分上界；Eq8重排为原生分式/上取整；明示v/k量纲','仅改善表达','否','公式条件、整数复核与源式映射'),
 ('P88–99','4Q / cutoff / handoff','construction证明§5及命名常数','§3.3、Appendix A.1','4Q整批结算、5Q尾货、6Q排空、1天取整分别说明','基于已有结果补充分析','否','源码常数及证明逐项'),
 ('P102–109 / 5.4.1–4','Plain-text D, inventory, modules, tanks','water证明及代码','§3.4 / Eq9–12','同义转为可编辑Word数学；区分Q_w、s_mod及周期P','仅改善表达','否','守恒与48/23/14设备独立核算'),
 ('P112–118 / 5.5.1–2','budget / finite environment filter','joint/cost证明与补充筛选代码','§3.5 / Eq13–15','补5项代理公式及已实现的同时deadline/cap约束','基于已有结果补充分析','否；整理已实现筛选','68640×2账本评分独立重算'),
 ('P123–142 / Tables4–5','Time comparisons; construction cost in prose','同批construction_summary','§4.1–4.2 / Tables2–3','六行同时列份额、工期和成本，固定份额单列','基于已有结果补充分析','否','六路线及整数天核算'),
 ('P141','849500 t/year × 50','固定运力与日历情景','§4.1、§6.1','保持42.475Mt容量松弛论证，未从大上界推不可能','仅改善表达','否','独立算术'),
 ('P145–158 / 表6','gross 421356; normal net loss; initial usable water','water原输出','§4.3 / Table4','保留6代表设计及毛/净/初始区别；补包装比例','仅改善表达','否','年度与各代表数据反查'),
 ('P156–158','48 modules; tanks; 120+1 power','water/joint已实现配置','§4.3','960t+370t+726t安装需求；与保守采购上界分开','基于已有结果补充分析','否','独立设备/功率算术'),
 ('P53 / Q3','additional delivery cost and timeline 未集中回答','同路线construction与complete policy','§4.3 / Table5、Figure2','142.05/126.00/403.45 USD billion；1445/1096/2889.9967天准备及交接差额','基于已有结果补充分析','否','未舍入差额与时序恒等式'),
 ('P161–164','67.643 / 85.384 / 67.904 USD T','同批2904候选','§4.4 / Table6、Figure3','保持代表值；补17.74068T/26.2269%和732.3096年/70.6657%','基于已有结果补充分析','否','同分母、原始精度'),
 ('P168–173','environment proxy; sensitivity summary','cost环境账本；同约束补充CSV','§4.5 / Table7','350年/2.81Gt同域251/528/0与0可行解释','基于已有结果补充分析','否','独立遍历同一候选集合'),
 ('P171 / 表7','250000t/4000kW等定性敏感性','19个已运行点和粗目录','§5.2 / Table9','列实际输入范围、重选规则、粗细目录、离散案例而非精确阈值','基于已有结果补充分析','否','sensitivity19cases与代码声明'),
 ('P72 / C33/C35','saved checks; same-batch raw absent','本轮9命令与27独立检查','§5.1、Appendix D','引用本轮完整批次，项目检查/外部脚本/子Agent/人工验收分别说明','依据证据修正错误','否','实际命令、退出码、输入/输出哈希'),
 ('P175–193','conditional actions and limitations','当前数字与保证边界','§6–7、Agency Letter','保留局限并收束完整结论及一页信，实施前门槛明确','调整结构或位置','否','摘要、正文、信件反向证据链'),
 ('P196–201','6 references; old JPL retrieval date','本轮一手访问','References','APA、支持范围、NTRS准确标识、当前JPL检索日','依据证据修正错误','否','元数据/主张分别核验；双向引用'),
 ('整份父稿','旧目录/6纯文本式/8图/84批注','对象清单、批注逐项处置','全文及中文附录','13表/5图/18显示数学式；84批注清理；图像数量变化有去向','调整结构或位置','否','OOXML与所有最终页面'),
 ('原题179000解释/外部设施闭合','未确认官方口径及长期工程参数','明确情景可支撑本轮文稿；如要消除需新研究','后续计划','保持现有情景；双口径新实验或设施闭合另行批准','涉及实质研究变化，等待确认','未实施任何变化','未来按具体方案重算/复验'),
 ('候选5 §2.2、§3.5、Appendix A.1–A.2','impulses of 900 and 450 s；h_rx open-day service；部分下划线符号','原物理定义；proofs/water_v8_reference.md §4；reference/water_v8.py receiver_bound','§2.2、§3.5、Appendix A.1–A.2','specific impulses；h_rx为最小正日历日跨度，m_rx[h_rx−b_Brx(h_rx)]≥B_q且接收余量严格为正；行内数学下标原生化','依据证据修正错误','否；精确表述既有定义和条件，不改模型或输出','直接对照既有证明、receiver_bound实现和最终数学渲染')
]
keys=['original_location','original_expression','basis','new_location','new_expression','change_type','research_meaning_changed','verification']
change_rows=[dict(zip(keys,x))for x in changes];dump('core_content_changes.json',change_rows);csvwrite('core_content_changes.csv',change_rows)

objects=[]
imgs=json.loads((E/'parent_objects.json').read_text(encoding='utf-8'))
for i,img in enumerate(imgs,1):
    if i<=4:
        action='移除含中文的内部理解图；信息纳入§1–3的英文解释、任务映射与模型条件，不保留为科研结果图。'if i!=3 else'原图为英文模块依赖示意；其质量/时间、故障、交接与资源接口完整转入§2–3和附录，移除大面积深色概念图以避免重复并控制篇幅，未删数值结果。'
        new='§1–3及Appendix A/B'
    elif i==5:action='同批重新生成固定30%建设比较，口径保持；表中保留精确天数。';new='Figure 1 / Table 3'
    elif i==6:action='原初始水柱图信息完整保留为Table4；新增同批准备阶段图以回答额外时间。';new='Table 4 / Figure 2'
    elif i==7:action='采用同批预算—入住界图。';new='Figure 3 / Table 6'
    else:action='采用同批预算—环境代理图，并补同约束电网表。';new='Figure 4 / Table 7'
    objects.append({'type':'父稿图像','source':f'image{i} / P{img["parent_paragraph"]}','sha256':img['sha256'],'action':action,'destination':new})
for i,dest in enumerate(['Table 1及Appendix B/C','Appendix B','§3.2–3.3及Appendix A','Table 2','Table 3','Table 4','Table 6','Table 9','§6.1及Agency Letter'],1):
    objects.append({'type':'父稿表格','source':f'原始表对象{i}','sha256':'父稿哈希绑定','action':'保留经过核实的信息；合并、补充或改写并统一编号；原表行见parent.json。','destination':dest})
for i,dest in enumerate([1,2,3,5,4,6,7,8],1):
    action='保留数学含义；清理内部锚点并统一字号。'
    if i==4:action+='本式的阶段索引j改为i，避免与货损j冲突。'
    if i==8:action+='本式重排为可编辑原生分式和上取整。'
    objects.append({'type':'父稿原生公式','source':f'原生式{i}','sha256':'父稿数学对象绑定','action':action,'destination':f'Equation {dest}'})
for src,dest in [('5.4.1','9'),('5.4.2','10'),('5.4.3','11'),('5.4.4','12'),('5.5.1','13'),('5.5.2','15')]:objects.append({'type':'父稿纯文本公式','source':src,'sha256':'父稿段落绑定','action':'同义转为可编辑OMML；变量/范围与对应正文定义统一。','destination':'Equation '+dest})
objects.append({'type':'新增图像','source':'同批fault预算图','sha256':'见最终对象清单','action':'作为输入说明放复现附录，明确不是概率或结果验证。','destination':'Figure 5'})
objects.append({'type':'新增显示公式','source':'既有证明/实现','sha256':'指定证明与代码哈希绑定','action':'补环境5项代理、供水后缀包络、损失服务与充分储备，未增加新模型。','destination':'Equations 14,16–18'})
objects.append({'type':'行内数学与接收条件','source':'候选5 §3.5和Appendix A；既有receiver_bound证明','sha256':'既有证明与代码哈希绑定','action':'统一e系数、Q/r、n_site、H_op等真下标，精确给出日历日接收条件；没有新增显示式或研究变化。','destination':'§3.5、Appendix A.1–A.2'})
dump('object_dispositions.json',objects);csvwrite('object_dispositions.csv',objects)
print(json.dumps({'matrix':len(matrix),'comments':len(comments),'core_changes':len(changes),'object_rows':len(objects),'comments_with_missing_anchor':[c['id']for c in comments if'未找到'in c['original_location']]},ensure_ascii=False))
