# v2.8.0 发行说明

本版改进中文工程论文修订，新增独立写作诊断和 paperRR 报告对照。已有项目继续使用 `$academic-paper-engineering-v2-5`。

## 从 v2.7.0 升级

- 写综述时先核对研究条件和比较基准，再决定段落结构。对于用数学对象表示的变量，分别复核公式页面与纯文本中的语义。[中文工程论文编辑](skill/academic-paper-engineering-v2-5/references/chinese_engineering_prose.md)
- 新增可选的写作诊断。可定位术语与数字变化、复核修订记录和版本绑定。仅在明确启用时运行。[使用说明](skill/academic-paper-engineering-v2-5/references/writing_quality_pilot.md)
- 新增中文 paperRR 报告的离线对照。脚本复核分档总数、定位对应 Word 文本，识别原文保留但计分边界改变的情况。报告缺页、稿件错配或无法对齐时，按原页人工核定。[输入与结果字段](skill/academic-paper-engineering-v2-5/references/paperrr_review.md)
- 修复使用内置排版样式后 Word 标题定位丢失、Excel 空单元格与日期时间处理、旋转 PDF 页面选区映射。[证据定位](skill/academic-paper-engineering-v2-5/references/evidence_locator.md)

## 安装与回退

使用 Release 页的独立 ZIP。已安装旧版时，把原目录备份到技能发现范围外，按[安装说明](INSTALL.md)整体替换。保留原任务记录和文档，回退时恢复旧目录。[上一版 v2.7.0](https://github.com/lanmaolanglang-ops/AcademicPaperEngineeringSkill/releases/tag/v2.7.0)

## 已知范围

- 逐块核查需要已有检测报告与实际送检稿，无法预测新稿分数。仅完整、唯一的原文片段自动参与跨版对照。部分改写、重复文本及整节保留率须人工判断。
- 未改动的 Crossref 采集器沿用自身的 2.7.0 版本标识。判断 Skill 版本时查看 [SKILL.md](skill/academic-paper-engineering-v2-5/SKILL.md) 的 `metadata.version`。
- [验证记录](VALIDATION.md)说明本版实际测试的范围。[第三方依赖](THIRD_PARTY_NOTICES.md)按任务选用。
