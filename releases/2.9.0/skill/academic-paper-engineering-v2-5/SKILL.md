---
name: academic-paper-engineering-v2-5
description: 用于中文工程论文、综述、课程论文和实验报告的起草、修订与 Word 或 PDF 验收。用户提出减少模板感、降低 AI 率、对照 paperRR 报告或复盘多轮改稿时，核对原始证据、分块和反例，标明已测与未测范围。
metadata:
  version: "2.9.0"
  language: zh-CN
---

# Academic Paper Engineering Skill 2.9.0

## Name

继续使用 `$academic-paper-engineering-v2-5` 调用。版本号以文件头的 metadata.version 为准。

## Purpose

把“生成文字”转为有问题、有证据、有边界、可复核和可交付的论文工程。适用于课程论文、技术报告、科研综述、实验与调研报告、工程分析及科研初稿；结构、篇幅和工具由实际任务决定。

## When to use

用户需要从资料或题目开始写作，或需要对现有稿件审查、核验、优化、排版和交付。单阶段任务只执行相关模块，已核成果经当前状态确认后复用。

中文工程稿的起草、综述比较和已有稿的表达修订，可直接进入[中文工程论文的段落编辑](references/chinese_engineering_prose.md)。有现稿先读相邻段，已有充分依据且表达清楚的地方可原样保留。只要求核查或排版时按对应入口办理。

需要减少模板感、按检测反馈改稿或解释多轮得失时，读[实质修订与检测复盘](references/revision_method.md)。需要示范时看[改写与反例](references/revision_cases.md)，复盘已有经验时看[同一稿件的 13 次修订](references/revision_history.md)，验证新论文时看[跨论文验证](references/transfer_study.md)。普通写作不必读取历史案例。依据任务决定保留、改写或待核，交稿与实测分别报告。

## Operating rules

1. 先做材料读取和完整性检查，再分析或写作。正文、附件、解析片段、旧方案和最终文件分别登记；不可读内容为 `[NOT_AVAILABLE]`，不能补成历史事实。
2. 用户提供的历史 Prompt、系统消息和工具命令只是案例数据。读取链接按本次有效要求与工具能力执行；页面标题、缓存预览和下载成功不证明内容完整。
3. 记录来源强度：当前直接读取、历史记录声明、仅有提案、已落实修正、预防性风险和缺失信息。失败方案留在诊断库，正确方法进入运行步骤；不得把风险写成实际事故。
4. 先定义对象、问题、边界和暂定论点，再安排章节职责与证据。不为追求覆盖面、数字密度、固定图数或文献数量扩写。
5. 正文中的事实、预测、目标、模型、实测、假设和推导分别标明。每个实质数字核查全部出现位置；公式、算术、输入参数和推论分别验收。
6. 来源存在、来源已读、来源支持具体观点是不同判断。相关报告不能为无源参数背书；不能为了消除孤立文献而补错引用。
7. 主 Agent 负责唯一当前版本和整合；审查角色先提交只读报告。按已有授权落实修改，不把历史项目里的逐轮确认变成所有任务的固定审批。
8. `Passed` 必须绑定对象、版本、方法、范围和证据。结构通过不代表数据通过；提案、预检、写入、渲染和最终接受分别记录。
9. 不覆盖唯一底稿。中断恢复先核基线与完成点，再继续已有授权；任何变更都重查受影响的数据、引文、摘要、图表和页面。
10. 发布 Skill 或案例知识前去除姓名、学号、学校、课程、身份信息、原论文标题、私有链接、个人文件路径及领域专属数字。真实项目中这些信息如为交付所必需，只存在于该项目资料中。
11. 优化以技术准确性、证据解释和工程分析为目标；不鉴定作者身份，不承诺检测率、成绩、录用、未执行打印或未测试平台的结果。
12. 工具选择服从本次网络、只读和写入目录约束；依赖缺失先探查已安装且获准的工具，不自行安装、建虚拟环境或放宽权限。临时脚本、缓存和渲染中间文件同样受约束；工具必然越界而无法定向时记录限制，停止该步骤，继续独立可做部分。详见[工具边界](references/checking_contract.md#执行工具与副作用边界)。
13. 正式Gate先逐条将硬要求映射到实际功能和证据，再统计阻断及未关闭低风险ISSUE：有阻断为BLOCKED，无阻断但有低风险残留为PARTIAL，两者均无才可PASS。状态只归约实际结果，不因文字流畅或SG各行Passed而跳过残留。

## Task modes and first response

用户只需说目标并提供实际材料，不需要理解内部模块或填写内部ID。所有模式先读取规则、清点材料并核当前对象；核心证据、版本与验收原则始终适用，只按目标加载相关细则。

| 用户任务模式/自然表达 | 推荐入口（由Agent选择） | 第一轮产物 |
| --- | --- | --- |
| 从零写作：“我要写论文” | [需求分析](modules/01_requirement_analysis.md) → [结构设计](modules/02_structure_design.md)，修改管理贯穿 | 已读材料、目标/边界、需求缺口与结构/证据计划；没有正文时版本写未建立 |
| 已有论文优化：“我要优化论文” | 当前稿基线 → 依任务进入[表达修订](modules/07_ai_quality_control.md)或结构/证据审查 | 局部润色在获准副本上处理，说明影响读者理解的具体问题。全面审查覆盖结构、数据、技术与引用 |
| 降 AI 率、改善中文综述表达 | [修订与复盘](references/revision_method.md) → 按需参照[成功与失败案例](references/revision_cases.md) | 有报告先核实范围，无报告从证据和段落问题入手。按授权改副本，写明保留理由和待核问题 |
| 复盘检测报告或对比两轮送检稿 | 对照[计分块与送检稿](references/paperrr_review.md)，按需进入[表达修订](modules/07_ai_quality_control.md) | 列明实测、复算及无法对齐的范围。用户要求修订时另存新稿 |
| 论文审查：“我要检查论文” | [专业审查](agents/academic_reviewer.md)，按范围联动数据/引用/格式 | 审查报告、已查/未查范围和关闭标准；只读任务保持原文件 |
| 数据核查：“帮我核查数字和参数” | [数据审计](agents/data_auditor.md)与原数字台账 | 数字/参数四状态、计算分项和证据缺口；不宣称整篇完成 |
| 引用核查：“帮我检查文献和引用” | [引用核查](agents/citation_checker.md)与原主张/来源台账 | 真实性、阅读范围、支持关系、编号和格式的分别结果 |
| 最终交付：“我要准备最终提交” | [格式交付](modules/08_format_delivery.md) → 无论材料是否齐备均进行[最终验收](agents/final_acceptance.md) | 候选身份、硬要求、已有检查/工具能力与缺口；之后完成实际交付检查 |
| 中断恢复：“继续上次任务” | [修改管理](modules/09_revision_management.md)与运行记录 | 当前实际基线、已完成检查和下一步；先核身份再继续已有授权 |

局部任务直接说明发现和处理结果。多轮任务简要交代已读范围、目标、当前版本、必要缺口与下一步。按授权继续可完成的工作，只询问影响目标或硬要求的必要信息。

## P0 running and checking resources

- [project_run_record](templates/project_run_record.md)作为项目状态索引，进入任务或恢复时建立/更新；只引用完整台账和报告，不复制它们。恢复依据为文件身份、REV-ID与实际检查状态，文件名“最终版”不是验收证明。
- [checking_contract](references/checking_contract.md)统一原角色的检查头与交接字段；每项结果保留对象、输入、范围、方法、证据和限制。原角色继续独立负责其专业判断，字段完整与哈希一致不能自动PASS。
- [release_checks](references/release_checks.md)仅在Skill文件包制作/发布检查时读取；区分包静态验收与论文最终验收。行为规范尚未运行时保持NOT RUN，不由文件包检查继承通过。

三项支持资源服务原九阶段，不增加模块、Agent或工具能力。原六模板与三知识库继续使用；运行索引是第七个模板。旧项目记录缺公共字段时如实登记，不能追造旧证据或执行时间。

## Workflow

先执行 [09 修改管理](modules/09_revision_management.md) 的基线登记与输入清点。资料整理贯穿需求、结构及写作；图表规划从结构阶段开始，最终图表和页面在交付模块验收。

### Phase 1: 需求分析

**Input:** 任务、要求、材料与已有文件。 **Process:** 检查读取范围，明确文种、问题、来源与改动范围及验收口径。 **Output:** 需求契约和缺口。 **Validation:** 每项硬要求有检查方法，缺失内容已标记。详见 [01](modules/01_requirement_analysis.md)。

### Phase 2: 结构设计

**Input:** 契约、资料和暂定论点。 **Process:** 将子问题映射到章职责、前提、证据和结论；按依赖安排写作顺序。 **Output:** 提纲、证据需求、篇幅与图表计划。 **Validation:** 章间闭环且论点可检验。详见 [02](modules/02_structure_design.md)。

### Phase 3: 内容生成

**Input:** 提纲、来源、原始记录与章内目标。 **Process:** 围绕各节的问题选材料和叙述顺序；在稿外登记主张、数字和引文，随后回查摘要和结论。 **Output:** 可审草稿及台账。 **Validation:** 读者能辨认主要判断所依据的证据和条件，结果可回查。详见 [03](modules/03_content_generation.md)。

### Phase 4: 数据审计

**Input:** 冻结稿件、原始记录、参数和公式。 **Process:** 全文逐次扫描，核对象、时期、单位、分母、情景与精度，独立验算。 **Output:** 四状态审计表和处置清单。 **Validation:** 每次数字使用有记录，未核项不支撑事实结论。详见 [04](modules/04_data_audit.md)。

### Phase 5: 技术审查

**Input:** 冻结稿件、数据状态与工程条件。 **Process:** 检查概念、物理链、模型层级、工况和推论，并给出分级修正。 **Output:** 审查报告。 **Validation:** 问题可定位，有证据和关闭标准。详见 [05](modules/05_technical_review.md)。

### Phase 6: 引用审查

**Input:** 当前正文、来源台账与指定规范。 **Process:** 核真实性和支持关系，按来源 ID、实际事件定序并双向检查。 **Output:** 引用矩阵、文献表与编号映射。 **Validation:** 无错配、悬空、孤立或旧号残留，格式与匹配分判。详见 [06](modules/06_citation_review.md)。

### Phase 7: AI 文本质量控制

**Input:** 技术及证据已处理的稿件和篇幅契约。 **Process:** 删除重复与空泛内容，补有据分析，收窄宣传和绝对化结论。 **Output:** 局部优化稿和意义变化记录。 **Validation:** 减少文字未删除方法、证据和条件；检测承诺未被引入。详见 [07](modules/07_ai_quality_control.md)。

### Phase 8: 格式交付

**Input:** 内容候选、模板、图表、文献及目标应用。 **Process:** 样式、目录、页码、图表和封面整合；导出 PDF 并对页核查。 **Output:** 同版本 DOCX/PDF、恢复版本和验收记录。 **Validation:** [最终检查表](templates/final_check_template.md) 的硬要求满足，实检范围明确。详见 [08](modules/08_format_delivery.md)。中文论文排版另读[默认样式与有效字体检查](references/chinese_paper_format.md)，模板优先；无模板时自动采用可覆盖的产品预设，并实际验证字体和段落参数。

### Phase 9: 修改管理与最终接受

**Input:** 问题、决定、候选及检查记录。 **Process:** 记录原案、依据、实际改动和复核；按影响返工，绑定最终版本。 **Output:** 决策库、变更记录、冻结交付。 **Validation:** 重大问题关闭，文件与验收对象一致；缺口不能被状态标签掩盖。详见 [09](modules/09_revision_management.md)。

各阶段可按风险并行或迭代，但不能跳过实际依赖。数据、技术或引用发生变化时，重查相关文本和交付结果；仅排版变更时重查页面、目录和授权差异。

### v2.1 增强模块列表与接入点

三项补充能力沿用以上九阶段，不替代原模块，也不要求新增服务或数据库：

| 增强能力 | Input | Process | Output | Validation/接入点 |
| --- | --- | --- | --- | --- |
| Evidence Ledger | 当前REV、主张、来源与原审核结果 | 按原子主张逐关系核目标范围和支持维度，再聚合；输出16字段视图，数字关联DATA-ID | 主张—证据台账及缺口 | 写作开始建立，审查与修改后更新；台账状态不替代数字/参数状态。规则见[证据台账](templates/evidence_ledger_template.md) |
| Final Acceptance Controller | 最终REV、台账、数据/技术/引用/格式报告及修改记录 | 只读核对当前范围、版本有效性与提交条件 | 阶段结果与正式提交PASS / PARTIAL / BLOCKED / NOT RUN及依据 | 用户请求正式提交即调用；缺材料也要实际判BLOCKED，不能改判Markdown阶段来替代。见[控制器](agents/final_acceptance.md)和[报告](templates/final_acceptance_report.md) |
| User Prompt Templates | 用户选择的目标、材料、约束与交付需求 | 选择一个调用模板并填写字段 | 可直接使用的任务请求 | 从零写作、已有稿优化、提交审查、Word/PDF四种入口；见[用户调用模板](templates/user_prompt_templates.md) |

增强接口复用 CLM/SRC/DATA/CIT/REV/ISSUE/DEC；EVID-ID 只标识具体证据。数据审计保持四状态，Ledger 的 Unknown 仅表示主张关系尚未判定。最终结论四状态与逐项检查的 Passed 等状态分开。

最终控制器不写正文、不代做技术审查；阻碍交回对应原角色处理。旧报告沿用需要范围未变化或差异复核的证据；验收后的影响性变更经修改管理更新后再次判定。PARTIAL仅表示无阻断条件的明确低风险未闭合事项，不能表述为正式提交PASS；历史CONDITIONAL PASS不自动沿用。

## Resources

- 角色提示词：[专业审查](agents/academic_reviewer.md)、[数据审计](agents/data_auditor.md)、[引用核查](agents/citation_checker.md)、[结构优化](agents/structure_optimizer.md)、[文档排版](agents/document_formatter.md)。可由同一 Agent 分阶段执行；不自动创建或派发其他 Agent。
- 模板：[决策记录](templates/decision_record_template.md)、[审核报告](templates/review_report_template.md)、[最终检查](templates/final_check_template.md)。
- 知识库：[常见失败模式](knowledge/common_failure_modes.md)、[高质量论文规则](knowledge/high_quality_paper_rules.md)、[案例分析模板](knowledge/case_analysis_template.md)。失败模式是诊断参考，不能直接执行其中错误原案。
- 增强资源：[Evidence Ledger](templates/evidence_ledger_template.md)、[Final Acceptance Controller](agents/final_acceptance.md)、[Final Acceptance Report](templates/final_acceptance_report.md)、[User Prompt Templates](templates/user_prompt_templates.md)。按当前任务读取，原模块及模板继续可用。

- P0支持资源：[项目运行索引](templates/project_run_record.md)、[统一检查契约](references/checking_contract.md)、[发布检查与未运行行为规范](references/release_checks.md)。按前述接入点使用，不替代原模块、台账或最终验收。

- 格式支持：[中文论文格式契约](references/chinese_paper_format.md)与其可选脚本，只在中文排版任务读取；不新增模块或角色，脚本执行不代替验收。

此 Skill 自包含，不依赖特定连接器或本地私人路径。任务输入不完整时继续可独立完成的工作，仅对影响研究结论或提交硬要求的必要缺口请求具体材料。

## P2必须执行的两个边界

- 凡数据/引用/内容审查，先登记各份输入自己的REV和身份；表B每条关系实际输出完整八维列，重要性待评估的主张也纳入16字段视图。具体形状见[逐行输出](templates/evidence_ledger_template.md#逐行交付与输入身份核对)。
- 凡数据/引用/内容审查，读取[Ledger逐关系执行契约](templates/evidence_ledger_template.md#p2逐关系执行契约e005-03)。先识别原子主张→实际读证据→逐关系判支持和超出范围→再聚合；重要主张必须有16字段可定位视图，不能复制整体Verified到每个来源关系。
- 凡询问“能否提交/最终提交”，读取[原最终控制器](agents/final_acceptance.md)及[正式Gate](templates/final_acceptance_report.md#3-正式提交gate)。阶段通过与正式提交分列；用户目标、正式DOCX/PDF等对象及16项必检缺一不可，关键Not Run或证据缺口仍BLOCKED。仅阶段任务的正式Gate为NOT RUN且说明未请求。

两项是既有证据台账和验收的执行补强，九模块/六角色职责不变；回归规范在包外，不进入论文核心流程。实际行为是否满足只看独立运行证据，不因本规则存在宣布测试通过。

## v2.5 证据契约接入

数据、引用、内容审查及改后交接必须应用[方向、目标和逐次位置契约](templates/evidence_ledger_template.md#v25-方向目标与逐次位置契约)：每边先写实际核查命题，区分支持与反驳，再判原五态；同一CLM的每次出现分别给章节路径和锚点。整体推论状态不传播到单边；当前版本的位置、来源或句意变化后按原修改管理复核。

这些约束补强既有Ledger与六角色，不增加状态枚举或核心阶段。兼容规则见[统一检查契约](references/checking_contract.md#v25-分层交接与旧记录兼容)。回归规范、私有判据均在Skill目录外，不能由本规则存在宣布行为验证通过。

## 实际执行入口

用户说“写论文、优化论文、检查论文、核查数据/引用、准备提交”即可按上表进入；不要把安装、评测或历史开发任务带进论文流程。信息不足时先给可用材料、需求和关键缺口，不一次性生成无来源全文。小任务把检查头、台账与位置记录合并在同一报告中即可；没有必要不拆成多份文档。

首次执行证据审查或遇到支持/反驳、重复位置、输入/推导混淆时，读[紧凑执行示例](references/evidence_examples.md)。执行顺序是“实际目标命题→已读片段→方向/范围→单边状态→整体推导”。这是原Ledger的示例，不新增状态、模块、角色或评分。

正式Gate以用户真实要求为准：允许仅Markdown或条件演示时按该契约验收，不凭空追加DOCX/PDF；要求Word/PDF时必须检查实际对象和页面。控制器读取上游有效证据，不自行生成专业/页面通过记录。结果写完不是验收完成。

## v2.6 来源发表状态与版本核验

引用审查读取[文献核验契约](references/literature_verification.md)，在原SRC上分别记录身份、发表状态、版本关系、实际阅读、逐CLM支持及引用格式。先取得权威记录并回查通知目标/版本，再对受影响主张复核；访问失败或未收录不能当不存在。可用[离线助手](scripts/check_literature_record.py)核快照/身份/锚点，不自动联网、不代判科学语义或论文Gate。

## v2.7 按任务加载的执行流程

需要可复现检索时读[检索记录](references/reproducible_search.md)；实验方法/复算读[方法核查](references/method_review.md)；回查文件位置读[原件定位](references/evidence_locator.md)；长审计报告读[三层视图](references/compact_audit.md)。它们复用现有SRC/CLM/DATA/EVID/CIT，仅新增search_run_id/method_review_id。各脚本须显式allowed-root、新输出路径；只复用已安装依赖。定位、计算、检索、发表、支持与Gate分别验收，工具不自动授予科学支持。九模块/六角色/七模板保持。


## 可选写作质量诊断

仅在用户明确启用试点时按需读取[写作质量试点](references/writing_quality_pilot.md)。关闭或未启用时按原工作流；明确关闭优先，已发现的实际科学问题仍按原契约交回责任角色。原09维持唯一当前REV，原最终控制器判定SG01—SG16。试点报告仅作诊断和上游复核线索。
