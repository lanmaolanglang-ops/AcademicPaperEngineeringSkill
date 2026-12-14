# Academic Paper Engineering Skill

**中文工程论文写作与审查 · v2.9.0**

用原始资料写论文，核对每项结论的依据。已有稿件可以只改一段，也可以把两次检测报告与 Word 对齐，查清哪些内容改了、哪些文字被重新分块。

[下载 v2.9.0 安装包](https://github.com/lanmaolanglang-ops/AcademicPaperEngineeringSkill/releases/download/v2.9.0/AcademicPaperEngineeringSkill-2.9.0.zip)　·　[安装说明](releases/2.9.0/INSTALL.md)　·　[本版变化](releases/2.9.0/RELEASE_NOTES.md)　·　[验证记录](releases/2.9.0/VALIDATION.md)　·　[MIT](releases/2.9.0/LICENSE)

## 新版从 13 次改稿中学到了什么

同一份稿件有一轮的超线字数减少了 1,022 字，占比却从 75.42% 升到 77.47%。因为计分正文同时少了 1,599 字，部分保留文字还被并入别的计分块。另一次，两版有 20 个文字和边界都相同的块，其中 10 个分数变了。

v2.9.0 让这些反例直接影响改稿决定。先看读者会误解哪个结论，找出需要补充的证据或比较条件。已有表述准确清楚时，就保留它。

| 你想解决的问题 | 阅读入口 |
| --- | --- |
| 收到“降低 AI 率”的要求，怎样选择改写范围 | [实质修订与停止条件](releases/2.9.0/skill/academic-paper-engineering-v2-5/references/revision_method.md) |
| 怎样从泛泛的小结改成可核实的判断 | [五组改写示范与七类反例](releases/2.9.0/skill/academic-paper-engineering-v2-5/references/revision_cases.md) |
| 哪些轮次出现下降、反弹或模型切换 | [R6 至 R6.13 的逐轮记录](releases/2.9.0/skill/academic-paper-engineering-v2-5/references/revision_history.md) |
| 换到其他学科还能做什么 | [五篇公开研究的段落验证](releases/2.9.0/skill/academic-paper-engineering-v2-5/references/transfer_study.md) |

历史数据来自同一篇稿件，期间检测模型发生过变化。跨论文试用核查了数字、条件、引文和结论范围，缺少五篇论文的配对检测成绩。任何单篇结果都不能保证新稿达到特定比例。

## 一个算例，看看它会查什么

假设草稿写着“改造后用电量下降了 8.3%”。你提供的记录如下。

| 统计期 | 用电量 | 产量 | 单位产品电耗 |
| --- | ---: | ---: | ---: |
| 改造前 | 120 kWh | 10 t | 12 kWh/t |
| 改造后 | 132 kWh | 12 t | 11 kWh/t |

这组示例数据里，总用电量增加了 10%，下降 8.3% 的是单位产品电耗。若把“节电 8.3%”写进摘要，读者很容易以为电表读数也降了。

可以这样改写这句话。

> 两个统计期内，产量由 10 t 增至 12 t，总用电量由 120 kWh 增至 132 kWh。折算到每吨产品，电耗由 12 kWh 降至 11 kWh，降幅约为 8.3%。

若还要把降幅归因于改造，需要继续核对产品规格、负荷和统计范围。你也可以让 Skill 找出摘要、正文、图注和结论中所有使用这一数字的位置，一次核对。

## 快速开始

1. 下载上方的独立 ZIP 并解压。仓库的 **Source code** 归档还包含历史版本。
2. 把解压后的 `skill/academic-paper-engineering-v2-5` 整个目录复制到项目的 `.agents/skills/`。已有同名版本时，先将旧目录备份到技能发现范围外，再整体替换。
3. 在该项目新开一次 Codex 会话，附上材料，复制下面的请求。

```text
请用 $academic-paper-engineering-v2-5 只读检查这篇综述和所附数据表。
先找出摘要中最影响结论的三个数字，逐项给出原句、来源位置、
计算过程和适用条件。列出证据不足的地方，保留原稿。
```

安装正确时，入口位于 `.agents/skills/academic-paper-engineering-v2-5/SKILL.md`。调用名保留了旧版后缀，实际版本以 [SKILL.md](releases/2.9.0/skill/academic-paper-engineering-v2-5/SKILL.md) 中的 `metadata.version` 为准。也可以直接指定这个文件让助手读取。

## 从手头的材料开始

| 现在有什么 | 可以直接提出的请求 | 适合查看的说明 |
| --- | --- | --- |
| 题目、课程要求和几篇文献 | 列出各节要回答的问题，标明哪些已有证据、哪些还缺数据 | [需求与结构](releases/2.9.0/skill/academic-paper-engineering-v2-5/modules/02_structure_design.md) |
| 一段读起来像文献清单的综述 | 按研究对象、对照条件和测量方法重组这段，保留相互矛盾的结果，另存副本 | [中文段落编辑](releases/2.9.0/skill/academic-paper-engineering-v2-5/references/chinese_engineering_prose.md) |
| 文献 PDF 和引用清单 | 回到原文逐条判断引用支持、反驳还是只提供背景，附页码或表号 | [文献核查](releases/2.9.0/skill/academic-paper-engineering-v2-5/references/literature_verification.md) |
| 实验记录或 Excel | 复算关键指标，写清单位、分母、异常值和无法复算的步骤 | [方法核查](releases/2.9.0/skill/academic-paper-engineering-v2-5/references/method_review.md) |
| 两轮 paperRR 报告及相应 Word | 标出哪些文字变了、哪些只改了分块，列出需要回查的句子 | [报告对照](releases/2.9.0/skill/academic-paper-engineering-v2-5/references/paperrr_review.md) |
| 定稿、模板和提交要求 | 按模板核对目录页码、公式、图表、引文和导出页面，单列未检查项 | [格式交付](releases/2.9.0/skill/academic-paper-engineering-v2-5/modules/08_format_delivery.md) |

任务可以只做一项。需要完整流程时，九个模块覆盖需求、结构、写作、数据、技术、引用、表达、排版和版本管理。[调用模板](releases/2.9.0/skill/academic-paper-engineering-v2-5/templates/user_prompt_templates.md)和[证据台账](releases/2.9.0/skill/academic-paper-engineering-v2-5/templates/evidence_ledger_template.md)可以直接复用。

## 已有两轮稿件，怎么用

```text
请用 $academic-paper-engineering-v2-5 比较两次 paperRR 报告和各自的送检 Word。
分别列出改写、原文重新分块和原文同界变分的地方，检查两版模型与计分范围。
用原资料核对最容易误读的两处比较，保留证据充分的原句，另存修订稿。
```

缺少报告时也能按论文证据修订。没有新检测结果时，检测状态保持“未测”。

### 对照检测报告和实际送检稿

为每轮准备一份中文 paperRR 检测 PDF 和当时提交的 DOCX。工具会在本地按计分块对齐原文、复算字数和均分，提示显示值冲突。旧版一个完整段落可能被新版拆入两个计分块，对应的分数属于各自整块。

如果要直接运行脚本，在安装后的 Skill 目录执行下列命令。把 `task` 替换为材料所在目录，四个文件名按实际情况替换。

```sh
python -B -X utf8 scripts/review_paperrr.py --allowed-root task --report new.pdf --docx new.docx --previous-report old.pdf --previous-docx old.docx --output check.json
```

双版输出的 `comparison.movement` 会列出整块匹配与其余范围各自的变化、重分块的原文字数，以及按报告显示值和原始字数复算的差异。两组超线净变化之和应等于全文超线字数的变化。[结果字段和用法](releases/2.9.0/skill/academic-paper-engineering-v2-5/references/paperrr_review.md)

单轮核查可省略两个 `--previous-*` 参数。输出文件须为新文件，父目录需支持硬链接。当前支持含文本层及逐块原文的中文三档报告。扫描件、其他平台或分档冲突需要人工核对。脚本不上传稿件，也不生成新检测分数。检测结果不能用于认定作者身份。

### 比较修订前后的文字

[可选写作诊断](releases/2.9.0/skill/academic-paper-engineering-v2-5/references/writing_quality_pilot.md)接受 UTF-8 Markdown 或 TXT 稿件。明确启用后，可以检查术语、数字和修改位置，在两个版本间追踪变化。科学依据、作者判断和最终提交仍需分别确认。

## 运行环境与资料边界

阅读工作流和模板无需安装 Python。脚本建议使用 Python 3.11 或更高版本，按任务准备依赖。实际打开 Word、导出 PDF 和核对字体取决于当前环境。

| 功能 | 所需工具 |
| --- | --- |
| PDF 定位与 paperRR 对照 | PyMuPDF |
| Excel 单元格与图像选区定位 | openpyxl、Pillow，按文件类型选用 |
| 中文 DOCX 样式处理 | lxml |
| 独立写作诊断、离线检索记录复核 | Python 标准库 |

[检索工具](releases/2.9.0/skill/academic-paper-engineering-v2-5/references/reproducible_search.md)显式运行时会把查询发送至 Crossref。处理保密资料时请明确限定本地核查范围，并避免将敏感内容放入联网查询。安装包不含第三方库、论文原件或检测报告。

[发布与校验](https://github.com/lanmaolanglang-ops/AcademicPaperEngineeringSkill/releases/tag/v2.9.0)　·　[依赖与许可说明](releases/2.9.0/THIRD_PARTY_NOTICES.md)　·　[历史版本](https://github.com/lanmaolanglang-ops/AcademicPaperEngineeringSkill/releases)　·　[反馈问题](https://github.com/lanmaolanglang-ops/AcademicPaperEngineeringSkill/issues)

提交问题时，请附上版本、复现步骤和脱敏示例，去掉个人信息、未发表稿件及私有数据。
