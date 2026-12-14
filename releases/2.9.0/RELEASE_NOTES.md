# 2.9.0 更新说明

2026 年 12 月 14 日

## 写作时可以调用哪些经验

- [修订方法](skill/academic-paper-engineering-v2-5/references/revision_method.md)把多轮编辑经验接入起草、表达修订与版本管理。给出改哪里、先回查哪项证据、什么时候保留和停止的判断依据。
- [案例与反例](skill/academic-paper-engineering-v2-5/references/revision_cases.md)收录五组示范改写、七类失败和保留、待核两种处理。案例用新对象和示意数字呈现，原稿不公开。
- [完整历程](skill/academic-paper-engineering-v2-5/references/revision_history.md)逐轮列出 14 版记录，分开比较超线字数、分母、原文移动、重新分块和模型变化。两次换算的百分比保留各自精度。
- [跨论文验证](skill/academic-paper-engineering-v2-5/references/transfer_study.md)记录五篇公开研究的段落试用与首轮遗漏。修正后的比较应放回正文，不能只在修改说明里算对。

## 离线对照脚本

[review_paperrr.py](skill/academic-paper-engineering-v2-5/scripts/review_paperrr.py) 保留 2.8.0 的命令行参数和已有字段。双版 JSON 新增 `comparison.movement`。如果读取端限定只能出现旧字段，升级前请调整读取逻辑。

整块匹配的净变化与其余区域的净变化必须合计为全文差值。另列原文重分块字数、变分块数、跨线方向以及显示值与精算差。设置变化时给出提示。识别到旧版打印报告的版式差异时停止自动配对，转为核对原页。[字段说明](skill/academic-paper-engineering-v2-5/references/paperrr_review.md)

## 兼容性

安装路径和调用名不变。保留九个模块、六个角色、七个模板及现有检查流程。独立写作诊断仍需显式启用。Crossref 采集器未改，保留自身 2.7.0 标识。Skill 版本以入口的 `metadata.version` 为准。详见[安装与回退](INSTALL.md)和[验收记录](VALIDATION.md)。
