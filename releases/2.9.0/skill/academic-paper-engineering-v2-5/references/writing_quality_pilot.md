# 写作质量试点

## 工作方式

只有本次用户明确启用才运行。明确关闭优先，未启用继续既有流程。适用输入为允许根内、实际读取的 UTF-8 Markdown/TXT 稿件。诊断、比较、记录均在独立副本上操作。术语/语言建议、数字字面检查、证据语义、作者决定和正式提交是不同检查。任何情况下都保留原作者的真实事实、实验、文献和贡献。检测分数只可依任务授权作为独立观察记录。

- **新稿**。03 已有章职责、实际证据和当前副本时，用 `draft` 诊断一次，把明确章职责或表达问题交07。缺证交04–06。
- **已有稿**。先按09登记REQ、原REV及原件身份。独立 `diagnose` 只读，按规则、位置和限制报告，不自动修改。合格文字可以原样保留。
- **作者修订**。作者决定是否补有据分析、收窄主张或保留语句，并给理由。只有实际产生独立候选才用 `revision`。每份冻结候选一次比较，检查完成后报告或转专业复核。禁止按风格评分循环改写。后续候选属于另一个已授权REV。

## 运行入口

在 Skill 根目录用 Python 3 执行以下命令，路径按任务替换。此诊断工具只用标准库。若 Windows 上用 python 启动 Python 3，将示例中的 python3 换成 python。报告路径必须新建，父目录必须存在。允许根由用户控制，稿件和报告留在获准范围。

```bash
python3 -B scripts/writing_quality_pilot.py draft --enabled --allowed-root task --req REQ-01 --rev REV-01 --current draft.md --output draft-notes.json
python3 -B scripts/writing_quality_pilot.py diagnose --enabled --allowed-root task --req REQ-01 --rev REV-01 --current draft.md --output diagnosis.json
python3 -B scripts/writing_quality_pilot.py revision --enabled --allowed-root task --req REQ-01 --old-rev REV-01 --before draft.md --rev REV-02 --current revision.md --output revision-notes.json
```

`revision` 可带 `--snapshots` 和 `--decisions`。两个快照分别以REV和稿件SHA绑定 `old/new`，`occurrences` 带现有CLM、稳定出现ID和已读原文字节范围。旧 `location` 文本只登记缺口。逐边保留SRC/EVID、原子目标、方向、范围及原状态。DEC 必须引用实际差异ID、理由和主体，本工具只记录。详见[接口细则](writing_quality_fields.md)，仅在传侧车或处理异常时读取。

## 证据交接与正式验收

1. 09 保存REQ、当前稿件路径、REV、SHA、报告路径和实际报告SHA，将报告链接到运行索引。已检查对象变化或报告不符时，原报告只保留历史；新对象重跑或按原规则明确复核。
2. `pilot.upstream` 是线索。任何稿件字节或格式变化触发04–06范围筛查；同字面、同引标或同段落仍可能失去跨段限定。已知变化按原ISSUE、DEC和逐边关系重审。无变化或无检测发现也不能授予证据状态。作者拒绝修改、暂停或关闭试点均不关闭实际科学问题。
3. 09 可用下述 `verify` 核登记的报告和当前稿件。该命令只核输入身份，不能核 PDF/DOCX 的同版性或实际页面。正式对象及转换对应关系继续由08检查。
4. 最终控制器使用原SG01–SG16、正式对象及上游有效证据。试点观察和核验收据没有任何SG授予权。已发现的关键缺口仍按既有规则判断；可选试点未执行本身不阻断。如工具缺失、退出失败、稿件格式未知或中断，记录实际范围及其 Not Run，按既有流程继续。重试使用新的报告名，保持旧稿与历史报告。

```bash
python3 -B scripts/writing_quality_pilot.py verify --enabled --allowed-root task --req REQ-01 --rev REV-02 --current revision.md --report revision-notes.json --report-sha256 REGISTERED_SHA256 --output binding.json
```
