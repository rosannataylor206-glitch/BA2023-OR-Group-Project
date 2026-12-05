# PR #28 Report Pro 只读评估

**结论：研究主线和 Q1–Q5 均已覆盖，主要数值复核通过。当前文件仍有课程提交缺口。** 封面缺必填信息，当前文件名缺组号和 Section，最终页数取决于实际提交版的分页，成本和排放的历史标尺需要补源。Q4 的路线间比较和图表可读性仍有可定位的缺口。

评估文件为 PR #28 的 `review/20261205_report_pro/Lunar_Colony_Report_pro.docx`。提交 `72b934019fadf2da6aa5ec786d85787a72b6c82a`。DOCX SHA-256 为 `810bb05f185922c1bec3105c848f0adf2563369057fb4e22660d8af5d60df971`。所有下述 p. 页码都以本次渲染的 **PDF 物理页** 为准，封面为 p.1，随后比印刷页脚多 1。课程依据为 BUS2003 Guideline，正文科学依据为指定建模与编程成果和 2026-11-29 21:08:47（北京时间）报告批次。

[PR #28](https://github.com/rosannataylor206-glitch/BA2023-OR-Group-Project/pull/28) · [Pro 原稿](https://github.com/rosannataylor206-glitch/BA2023-OR-Group-Project/blob/72b934019fadf2da6aa5ec786d85787a72b6c82a/review/20261205_report_pro/Lunar_Colony_Report_pro.docx) · [课程 Guideline](https://github.com/rosannataylor206-glitch/BA2023-OR-Group-Project/blob/72b934019fadf2da6aa5ec786d85787a72b6c82a/3.%20BUS2003_Group%20Assignment%20Guideline%20%284%29.docx) · [121 项清单](./OR_Report_Requirements_and_Checklist.md)

## 影响结论的发现

| 级别 | 位置 | 发现及影响 | 验收证据 |
| --- | --- | --- | --- |
| C / P1 | p.1，G05、G19 | 只有标题、项目类别、日期。缺组别、姓名、学号、Section Number，`Operations Research Group Project` 也未明确课程身份。当前文件名为内部版本名。 | 最终封面列齐真实课程、组别、姓名、学号、Section。提交文件名与组号和 Section 对应。 |
| C / P1 | p.2–27，G06、G07、F24 | PR 对同一 SHA 记录总计 38 页、计入 25 页。本次 LibreOffice 渲染实际 39 页，封面 1 页、References 1 页、Appendices 11 页，计入 26 页。正文字体被替代为 Liberation Serif，分页只能代表该渲染环境。 | 用最终提交环境生成的实际 Word/PDF，按相同排除规则计数 ≤25，检查英文正文 12 pt、双倍行距和 TNR，Letter 保持 1 页。 |
| C / P1 | p.3，F20 | 目录文字仍显示 §7、Letter、References 的页脚为 24、25、26，本次实际页脚为 25、26、27。多个后续目录项同样晚一页。书签可达，缓存页码仍错误。 | 对最终提交版逐项核对可见页码和跳转目的地。 |
| C / P1 | p.20、35–36，G16、G17、F21 | 建模组来源账本区分了 NASA Psyche 发射合同、EIA 美国工业电价和电网排放、FAA Falcon Heavy 排放历史标尺。Pro 的 Table 12–13 提供数值并披露情景属性，但未在表旁或 References 给出这四项外部来历。 | 报告能按数值找到原始机构、年份和表格/条款，历史标尺和组内外推取值分别明示。 |
| C / P2 | p.2、5、27，M03 | `confirmed` 容易让读者读成 COMAP 的口径确认。Table 1 注释提示是研究选项，报告未点明由项目组确认每港解读。该口径与组员 v9 一致。 | 每港 179,000 t/年明确标为本研究采用的团队口径，与 COMAP 原题和现有模型分开追溯。 |
| C / P2 | §4.5，p.19–21，Q04 | 有 E 建设的最低预算方案、混合建设的最短入住方案、全目录排放代理最低值，以及同约束的电网比较。最低代理约 1.176 Gt 对应全 R 建设，但文中未标明路线，也未在同一比较规则下明确列出 E、R、ER。 | 使用现有目录明确可比的筛选条件，报告各路线的候选或空集合，并连到表图证据。 |
| C / P2 | p.12–16、20–21、31–36、38–39，F08–F13 | 13 张表都有竖线网格。Table 2、4、7 在本次渲染跨页，Table 4、7 各剩一条数据行。Table 10–12 续页有表头，续表身份未标明。Figure 5 的注释落下一页。Figures 2、3、5 没有正文编号导读。 | 项目排版质量检查以通栏可读、短表同页、长表续表清晰、图注可连读、正文有编号引用为准。三线表属于项目清单要求。 |
| C / P2 | p.30，F19 | 式 (16)–(17) 的 min/max 数学样式和正文式 (5) 的正体不一致，A.2 的队列递推以普通文本承载；式 (1)、(3) 的斜杠分式可读但较紧。 | 终版按同一规则显示算子、变量、下标和分式，保留原生数学及原公式语义。 |
| B / P2 | p.5、15、23–25，C07、M02 | 9.62 kg/人/日的分项来源仍缺证据。Pro 已明确它是生活医疗基准、20% 是规划余量，设备额定值为设计假设。数值结论的用水解释因此只在既定需求场景下成立。 | 如果作为现实需求依据，需给出分项、来源与适用范围。场景分析可保留明确声明并据此解读。 |

**分页证据。** PR 记录 `38 − 1 − 1 − 11 = 25`，本次替代字体渲染 `39 − 1 − 1 − 11 = 26`。本次统计 Abstract、Contents、正文和 Agency Letter。没有取得 Pro 在课程提交环境中的最终 PDF 实物。文件的两段页面设置均为 A4、四边 1 英寸（2.54 cm），Normal 为 Times New Roman 12 pt 和双倍行距。本次 PDF 中常规英文呈现为 12 pt Liberation Serif。数学符号由独立字体及数学排版处理。没有把替代字体 PDF 当正式提交件。 [PR 分页记录](https://github.com/rosannataylor206-glitch/BA2023-OR-Group-Project/blob/72b934019fadf2da6aa5ec786d85787a72b6c82a/review/20261205_report_pro/evidence/public_validation_summary.json)

## 核心数字与证据

| 项目 | Pro 数值与复核 | 来源定位 |
| --- | --- | --- |
| Q1 建材 | 理想 R 320.12 年、E 893.76 年、ER 235.77 年。对应预算 93.783、55.713、83.770 万亿美元。故障组 423.75、1,032.08、300.72 年。 | Table 2，结果表 `q1/q2` 的 `construction_delivery_upper`、`central_construction_budget`，`joint_v9.json#construction_summary`。 |
| Q2 固定份额 | 30% E 时 97,935 → 113,289 天，差 15,354 天，即 42.07 年、15.68%。取消地面关闭后固定该故障最优份额的时间不变，重选为 23.69% E 时约 245.32 年，比基准少 55.41 年。 | Table 3、Figure 1、§4.2。`construction_baselines` 及 `q2_fault_attribution.csv` 的 `no_ground_site_closures` 两行。 |
| Q3 水量 | 日服务量 1,154.4 t，全年 421,356 t。98% E 初始可用水 21,654.4 t，比含隔舱损失的 422,356 t 全预存基准低 94.87%。对应 48 模块、23 个净水舱、14 个原水舱。 | Table 4、§4.3。`water_catalogues`；论文组结果表 `q3` 的 `gross_service_water_*`、`initial_usable_water_on_moon`。 |
| Q3 准备 | 最低预算代表需 1,445 天、增量 142.05 十亿美元，最短入住代表 1,096 天、126.00 十亿美元；计入交接等待为 1,542、1,193 天。 | Figure 2、Table 5，同批 `additional_preposition_upper`、`incremental_central_budget_vs_matched_construction_only`、物资交付与入住界差。 |
| Q4 联合筛选 | 350 年和 2.81 Gt 同时约束，中央、低碳、高碳分别剩 251、528、0。中央方案 86.87 万亿美元、321.99 年、2.797 Gt，低碳 85.11 万亿美元、314.61 年、2.102 Gt。 | Table 7。`q4_q5_joint_screening_custom.csv` 的 2.81 行及 low/high carbon CSV 的 `joint_eligible_count` 和 `selected_*`。 |
| Q5 取舍 | 最低预算 67.643 万亿美元、1,036.30 年，最短界 85.384 万亿美元、303.99 年。50 年毛产能放宽界 42.475 Mt。 | Table 6、Figure 3、§6、Letter，冻结结果表 `q5` 的两组 `central_complete_policy_budget`、`habitation_upper`，以及 §4.1 的算式。 |

复跑使用 PR 中保存的 11 月 29 日程序副本。按 Git blob 校验源码，并按批次记录还原 CRLF 后验证 18 个生产和入口模块的 SHA-256。隔离环境 Python 3.12.16，NumPy 2.3.5、SciPy 1.17.0、Matplotlib 3.10.8。原报告记录的 Python 为 3.12.14（Windows）。本次 5 阶段、原有验证器、份额 LP、导出、四组联合筛选命令、故障归因及绘图执行完成。7 张保存的 CSV 在原批次 CRLF 下匹配归档哈希。复跑数值按保存表的语义行在相对 10⁻⁹、绝对 10⁻⁶ 容差内一致。政策 ID、任务键及 6 行敏感性代表的架构或包装标签有差异，这 6 行的预算、入住界等数值字段仍一致。正文所述 4,000 kW 选满年预存、250,000 t 对应中央最低预算建设路线换至全 R 的结论保留。ODE 最大端点差异约 1.65×10⁻⁶ km，Pro 的 1.61×10⁻⁶ km 对应归档运行记录。复跑支持已列指标和证书范围内的结论。正式独立签核、课程 Rubrics、相似度及工程外部验证均无本轮通过证据。

图 1–5 的嵌入 PNG 与 11 月 29 日归档五图的 Git blob 分别相同。五图宽 1,890 px，成稿宽约 5.91 英寸，约 320 ppi。Figure 1 用点型区分理想与故障，Figure 2 有纹理，Figure 3 和 4 用点和线表达有限目录与前沿。目视核对本次渲染 39 页，未发现空白页、越过纸边的文本或图表遮盖。前沿图轴字较小，Figure 4 的 CO₂ 与程序表中的 CO₂ 当量代理表述需要统一。13 张原生表都有重复表头和整行跨页保护，18 个编号式、5 个图号和 13 个表号连续。82 个书签唯一，REF/PAGEREF 可找到目标。 [归档程序与结果](https://github.com/rosannataylor206-glitch/BA2023-OR-Group-Project/tree/72b934019fadf2da6aa5ec786d85787a72b6c82a/review/20261129_205900_report_plus/isolated/program) · [系数来源账本](https://github.com/rosannataylor206-glitch/BA2023-OR-Group-Project/blob/72b934019fadf2da6aa5ec786d85787a72b6c82a/MCM_B_v9_建模/MCM_B_v9/evidence/cost_environment_v9_sources.json)

## 121 项对照

PASS 表示所列证据支持通过。FAIL 表示条目有实际缺口，部分通过的细节见证据。BLOCKED 表示缺最终版本或关键来源。NOT_RUN 表示本次无该项核验。N/A 表示条目只适用于其他提交条件。

### G 课程与提交

| ID | 状态 | 证据 |
| --- | --- | --- |
| G01 | PASS | §1 以 MCM Agency 资源分配开题，§6.1 把成本、期限和环境约束转成行动。 |
| G02 | PASS | Appendix D 的 Python 五阶段，隔离复跑完成。 |
| G03 | PASS | p.1–39 正文、图表、附录和建议书为英文，未发现批注和修订痕迹。 |
| G04 | PASS | 封面 p.1，摘要 p.2 起。 |
| G05 | FAIL | p.1 缺组号、姓名、学号、Section 和明确课程身份。 |
| G06 | BLOCKED | 本次渲染计入 26 页。PR 的原环境记录计入 25 页，待最终实物定案。 |
| G07 | PASS | 摘要、目录、正文和 Letter 均计入。 |
| G08 | PASS | 两个 Word section 和本次 PDF 均为 A4。 |
| G09 | PASS | 上下左右均为 1,440 twips，即 2.54 cm。 |
| G10 | PASS | 正文 Normal 为 480/240 双倍行距，表格和题注沿用正文段落样式。 |
| G11 | BLOCKED | 原稿常规英文设定 TNR 12 pt。本次 PDF 以替代字体显示，最终文件的实际字体待核。 |
| G12 | PASS | 未发现通过缩小正文表格、题注或文献字号及行距压页。目录个别缓存段标注 11 pt，本次显示 12 pt，终版连同目录核验。 |
| G13 | FAIL | p.28 六条有 APA 作者—年份、斜体和悬挂缩进，大部分做法合规。重要外部系数缺对应文内及文末条目。 |
| G14 | PASS | References 占 p.28 一页。 |
| G15 | PASS | References 无 Wikipedia。 |
| G16 | FAIL | §4.5、Tables 12–13 的历史标尺缺近处引文，9.62 分项来源未核。主体结果可在冻结批次复核。 |
| G17 | FAIL | 六条列出来源有正文对应，NASA/EIA/FAA 历史标尺未列全。 |
| G18 | PASS | PR 候选是可打开的电子 DOCX，符合允许文件类型。 |
| G19 | FAIL | 当前文件名 `Lunar_Colony_Report_pro.docx` 缺组号及 Section。 |
| G20 | NOT_RUN | Guideline 给 Week 13 周末。具体教学日历和提交时间未核。 |
| G21 | N/A | 属实际提交时间政策。Guideline 写迟交扣总分 30%，超过一周不收。 |
| G22 | NOT_RUN | 核查现有来源身份与部分支持范围。相似度及正式诚信审核未执行。 |

### C 报告内容

| ID | 状态 | 证据 |
| --- | --- | --- |
| C01 | PASS | p.4 §1 给决策者、规模、起点、路线和问题。 |
| C02 | PASS | §1、式 (13)–(15) 给成本、时间、排放的优化对象。 |
| C03 | PASS | §2.2 给建设、准备、供水、包装四组可控选择。 |
| C04 | PASS | §3.1–3.5 给组件、约束、输出、求解链。 |
| C05 | PASS | §3.5 给充分证书与有限枚举的选择理由，LP 子检另说明。 |
| C06 | PASS | §5.1、Table 8、Appendix D 给验证数量、场景与范围，可复跑。 |
| C07 | FAIL | §2.1、Table 1 解释各输入身份，9.62 的分项和成本排放历史标尺在报告中缺来源链。 |
| C08 | FAIL | Appendix B Tables 10–11 有变量字典和参数表，部分符号合并，出处与取值域没有逐项对应。课程要求的字典已存在。 |
| C09 | FAIL | §2.1 给换算和不插补的理由，§3.5 给构造和筛选。报告未明确记录关键字段完整性和空值处理规则。 |
| C10 | PASS | §4 基于实际算出的样例和全目录，条件性计算身份清楚。 |
| C11 | PASS | §4.1–4.5 解释并行瓶颈、重选、设备替代与电网约束。 |
| C12 | PASS | §6 和 Letter 给 50 年运力门槛、订约先决条件、期限和排放联合筛选。 |
| C13 | PASS | §2.1 将预算、上下界和排放写为条件性响应量。 |
| C14 | PASS | §6.2 将轨道、服务就绪、水量、价格及环境缺口连到结果解释。 |
| C15 | PASS | §1–6 构成目标、选择、约束、输入、比较和决策的链条。 |

### Q 原题任务

| ID | 状态 | 证据 |
| --- | --- | --- |
| Q01 | PASS | §4.1 Table 2 比较理想与故障下 E/R/ER 时间成本。 |
| Q02 | PASS | §4.2 Figure 1、Table 3 保持份额，另报故障重选。 |
| Q03 | PASS | §3.4、§4.3、Tables 4–5 分开需求、库存、设备和准备增量，范围限定生活与医疗。 |
| Q04 | FAIL | §4.5 已说明环境代理及如何改变决策，三类路线的同口径对照未完整呈现。 |
| Q05 | PASS | p.27 一页 English Agency Letter，给出建设、水与环境的决策准则。 |
| Q06 | PASS | Figure 3 与独立的一页 Letter 角色清楚。 |
| Q07 | PASS | 一页 Abstract 承担 Summary Sheet 功能。目录、解答、Letter、文献均有。 |
| Q08 | PASS | p.4 把 2050 写为启动年，§4.1 把 50 年单设为容量查询。 |

### M 数学模型和口径

| ID | 状态 | 证据 |
| --- | --- | --- |
| M01 | FAIL | §2.1 分类基本成立，Table 12–13 的历史标尺及 M03 的确认主体需明确。 |
| M02 | PASS | 125 t、250 次、生活医疗需求、故障、设备和价格按各自情景说明。 |
| M03 | FAIL | 三港每港 179,000 t/年与建模组一致，确认主体和题面解读边界表述不足。 |
| M04 | PASS | Table 1 Note、§3.1 和式 (2)–(3) 区分毛提升和净货。 |
| M05 | PASS | §3.5 式 (15) 与 `joint_v9.py` 为证书与有限目录枚举。 |
| M06 | PASS | §3.5、Appendix D 将 LP 限于两线平衡子题，隔离运行完成。 |
| M07 | PASS | §2.2、Appendix B 说明决策和派生值。 |
| M08 | PASS | §3.5、§4.3 和 A.1 区分阶段、交接、结算和入住后 365 天。 |
| M09 | PASS | Tables 2、5、6 分别给出建材、准备和入住时间。 |
| M10 | PASS | 全文关键结论限定为条件性的充分上界。 |
| M11 | PASS | §4.1 保留固定 849,500 t/年毛容量放宽，Table 9 另列扩容扰动。 |
| M12 | PASS | §2.2、§3.2 明确滚动事件支持及可相关，Figure 5 是输入。 |
| M13 | PASS | §3.2–3.3、A.1 给失败尝试、货损、提前备用与永久损失。 |
| M14 | PASS | §3.1 的 5/15/20 天接口与 A.1 的独立返程、结算尾部相符。 |
| M15 | PASS | §2.1、§3.5 把普通建材与新增设备的质量及件数分开。 |
| M16 | PASS | §4.4 Table 6 分别列建设份额、准备与运营补水路线。 |
| M17 | PASS | §3.4 和 §4.3 明确总服务、净耗损、初始可用水。 |
| M18 | PASS | §4.3 明确生活医疗范围及农业、工业、额外冷却除外。 |
| M19 | PASS | §3.4 和 Appendix B 给 103.618/125，清水重量与载荷分别理解。 |
| M20 | PASS | 式 (10)–(12)、A.2、Table 4 给三个状态、缓冲、净/原水设施。 |
| M21 | PASS | §3.5、Appendix C 给 USD、成本系数范围与恒技术非折现预算。 |
| M22 | PASS | §3.5、A.1、C 注释披露分开记账和完整尝试/尾部承诺。 |
| M23 | PASS | Appendix C 将系数盒限定为固定非负向量的声明范围，并无概率覆盖。 |
| M24 | PASS | §3.5、§4.5、§6.2 列明代理量只覆盖指定项。 |
| M25 | PASS | 式 (15)、Table 7 用相同期限/上限和目录，只改地球电网系数。 |
| M26 | PASS | §3.5 和 §6.2 说明有限目录最优。 |
| M27 | PASS | §4.1 单独给 50 年容量放宽界，§4.5 的空候选限定目录。 |
| M28 | PASS | §5.2 的 19 点、粗目录和重选身份明确。 |
| M29 | PASS | Table 9 注释说明零计数仍可能保留抖动和损耗。 |
| M30 | PASS | §2.2、§6.1、A 和 C 说明服务首需前就绪和部署账本边界。 |
| M31 | PASS | §6.2 明确老化、水质等外部工程缺口。 |
| M32 | PASS | §2.2、§6.2 声明圆形共面、二体、脉冲及简化边界。 |

### E 证据、数据与复现

| ID | 状态 | 证据 |
| --- | --- | --- |
| E01 | PASS | Appendix D 运行时间、版本、哈希与已存程序和图表可绑定。 |
| E02 | FAIL | 核心数字能从归档恢复，报告中的多处 `common-batch` 未给足可直接定位的字段、策略或行。 |
| E03 | PASS | Appendix D 给出跨批策略内容比对，实际复跑 ID 不同而主要量一致。 |
| E04 | PASS | §§4–5 和 Table 6–9 的任务、情景、筛选、份额可定位。 |
| E05 | FAIL | 原题、设计、生成故障身份明确。成本排放历史标尺和用水来源见 G16。 |
| E06 | PASS | 365 天年、千克吨换算、十亿美元/万亿美元、kg/Gt 主要例复算一致。 |
| E07 | PASS | §4.1、§4.3、Tables 5–6 区分毛净、总量增量和阶段。 |
| E08 | FAIL | 代码含非负、例外、账本与候选检查，正文未系统说明未选策略空值、输入校验和并列数量口径。 |
| E09 | PASS | 数值复核证实 Q2、Q3 和 §4.4 的差额百分比基于未舍入值。 |
| E10 | PASS | 抽对式 (1)–(18) 的功能及关键单位、阶段、库存和评分与源码/证明一致，见范围说明。 |
| E11 | PASS | 原批次元数据、冻结源码、原命令和退出状态有记录。本次复跑复核主要数字。 |
| E12 | PASS | 文稿采用确定性证书，生成路径的验证身份明确。 |
| E13 | PASS | 原有验证器复跑通过，包含 41 建设证书、625 小日历、192 年水路径及全目录账本。 |
| E14 | PASS | Table 8 及 Appendix D 单列 LP、数值代回、内部程序与工程有效性。 |
| E15 | N/A | 与 Plus 比较只调整文字、题注/目录内容及指定输入表文字，计算输入未改变。 |
| E16 | PASS | Pro 历史运行绑定到归档。PR 独立审核留空状态，本次保存另一次复跑证据。 |
| E17 | PASS | 13,728 记录、2,904 默认候选、19 输入点和生成路径分开说明。 |
| E18 | PASS | 本次抽核摘要、§4、图表、结论和 Letter 的同口径数值一致。 |
| E19 | NOT_RUN | 未对具体组员的现场解释和答辩进行检查。 |

### F 写作、形式和终检

| ID | 状态 | 证据 |
| --- | --- | --- |
| F01 | PASS | Introduction → 模型 → 结果 → 条件建议可贯通。 |
| F02 | PASS | §3.1–3.5 各组件说明其用途及对后续输入。 |
| F03 | FAIL | 多数关键主张有证据、机制和行动，Q4 路线排序和系数来源链仍有空缺。 |
| F04 | FAIL | §§4.1–4.4 已量化比较，Q4 缺同口径三路线输出。 |
| F05 | PASS | 上界、目录、服务条件和现实工程分开。M03 的措辞歧义单列。 |
| F06 | PASS | 摘要与 §7 主要数字、条件、取舍、建议一致，摘要一页。 |
| F07 | PASS | §6.2 将假设缺口映射到使用边界，§6.1 给具体核验。 |
| F08 | FAIL | 13 张表为浅灰全网格，项目清单采用三线表。 |
| F09 | FAIL | Table 2、4、7 短表跨页，Table 5 天数显示整数及两位小数混用。 |
| F10 | FAIL | Table 10–12 有重复表头并保留完整数据行，缺续表身份，Table 12 后页只剩一行。 |
| F11 | FAIL | 图题及邻近正文给部分情景和数据来源，Figure 3–4 缺更直接的批次或数据字段指向。 |
| F12 | FAIL | 自动编号连续，Figures 2、3、5 缺正文带号引导。 |
| F13 | FAIL | 图下图题、表上表题规则合规，Figure 5 注释在 p.39，标题在 p.38。 |
| F14 | PASS | Figure 5 是扰动输入，Figure 2 是阶段，Figures 1、3、4 是模型输出。 |
| F15 | PASS | Figure 1 同轴且点型有区分，Figure 2 有纹理，前沿图用点/线区分。 |
| F16 | PASS | Figures 3–4 注释说明展示有限策略，连接线为阅读服务。 |
| F17 | PASS | 5 幅 1,890 像素宽 PNG，以成稿尺寸约 320 ppi。前沿图轴字偏小，整体可读。 |
| F18 | PASS | 已定义主要公式和适用条件，详细部署、水量与队列证明在 A。 |
| F19 | FAIL | Appendix A.2 式 (16)–(17) 算子体例和正文不一致，队列递推存在普通文本数学。 |
| F20 | FAIL | 交叉引用目标完整，p.3 显示目录页码在本次渲染中滞后一页。 |
| F21 | FAIL | 六条文献的机构/作者题名可查，历史系数的完整 APA 溯源未达成。 |
| F22 | PASS | 对照当前来源，未见把优秀论文样例列为本研究数据或整套文献。诚信审查边界见 G22。 |
| F23 | PASS | 当前源文件遵循课程正文版式，实际最终 PDF 字体/页数见 G06、G11。 |
| F24 | BLOCKED | 本次渲染页面无越界或空白页，发现断页和目录问题。缺针对最终提交文件的实物核验。 |
| F25 | N/A | 审核对象是课程允许的 Word，有原生公式和自动交叉引用。TeX 编译不适用。 |

### 复核范围

所有页码对应本次 PDF 渲染。公式核对侧重物理质量比、服务界、整数工期、水量和目标函数的符号、单位与代码输出。现有验证器及附带计算用于核实报告采用的模型及范围，未逐条重证所有理论推导和全部故障历程。外部来源核对涉及六项已列文献的身份、关键支持位置，以及报告漏列的四项历史标尺。9.62 分项证据仍未取得。单次审查报告使用课程 Guideline 和已给清单，未取得老师单独评分量表。报告、模型、代码和 GitHub PR 均以只读方式审阅，复跑产物落在隔离副本。

- [COMAP 原始题面](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_B.pdf)
- [NASA Psyche 合同](https://www.nasa.gov/news-release/nasa-awards-launch-services-contract-for-the-psyche-mission/) · [EIA 工业电价](https://www.eia.gov/electricity/annual/table.php?t=epa_01_01.html) · [EIA 发电碳强度](https://www.eia.gov/tools/faqs/faq.php?id=74&t=11) · [FAA 发射环境评估](https://www.faa.gov/sites/faa.gov/files/space/environmental/nepa_docs/SpaceX_Falcon_Program_Final_EA_and_FONSI.pdf)
