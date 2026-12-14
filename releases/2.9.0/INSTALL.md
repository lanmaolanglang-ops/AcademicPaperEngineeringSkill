# Academic Paper Engineering Skill 2.9.0

## 在项目内使用

1. 解压后可从 [SKILL.md](skill/academic-paper-engineering-v2-5/SKILL.md) 手动加载。需要项目发现时，将 `skill/academic-paper-engineering-v2-5` 整个目录复制到项目的 `.agents/skills/` 下。确认 SKILL.md 直接位于该目录中。保留原调用名以兼容既有任务。
2. 如有同名目录，先把旧版整体备份到技能发现范围之外，再替换。回退时恢复该备份。也可在单独的项目试用。解压本身不安装任何组件。
3. 在新会话调用 `$academic-paper-engineering-v2-5`。例如，“用这两版检测报告和相应的 Word 查出实际变化，说明哪些原文被重新分块。只修改技术含义不清的段落，另存新稿。”

## 使用新增方法

“请用 $academic-paper-engineering-v2-5 核对这些段落里的分母、来源和例外。结合两次报告找出同文分数变化和改写范围，保留已经准确的原句，另存修订稿。”

- [实质修订与检测复盘](skill/academic-paper-engineering-v2-5/references/revision_method.md)
- [改写案例与失败经验](skill/academic-paper-engineering-v2-5/references/revision_cases.md)
- [连续 13 次修订记录](skill/academic-paper-engineering-v2-5/references/revision_history.md)
- [跨论文验证](skill/academic-paper-engineering-v2-5/references/transfer_study.md)

## 按任务选择工具

一般写作可直接读入口。脚本建议使用 Python 3.11 或更高版本，先确认本机依赖。核查 paperRR 和定位 PDF 用 PyMuPDF，定位 Excel 用 openpyxl，图像用 Pillow，Word 样式脚本用 lxml。独立写作诊断只用标准库。脚本不会自动安装依赖。

- [检测报告与送检稿逐块核对](skill/academic-paper-engineering-v2-5/references/paperrr_review.md)
- [文档证据定位](skill/academic-paper-engineering-v2-5/references/evidence_locator.md)
- [可选写作诊断](skill/academic-paper-engineering-v2-5/references/writing_quality_pilot.md)

MANIFEST.json 登记清单以外每个文件的相对路径、字节数和 SHA-256。可逐项核对解压后的副本。包中不附送检材料、评测样本或本机配置。许可条款见 LICENSE。
