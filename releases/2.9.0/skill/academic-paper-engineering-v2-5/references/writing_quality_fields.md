# 写作质量接口细则

所有字符偏移为原件 UTF-8 字节的半开区间，行列从一开始，列按码点计。先检查 `coverage`，再读两稿变化和 `pilot.upstream`。结构、未知行内对象、表格和容器只能按报告标明的范围解释。一般科学语义、数学等价、引文真实性和作者身份未评定。

- 可选 `--terms` 为最多 200 个术语的 JSON 数组。量值、单位、符号、引标、术语和局部语境作为差异提示。重复术语本身不报警。显示式、未知标记、跨段范围均由实际角色按需复核。
- `--snapshots` 指定 JSON，根有 `old/new`，每项有 `REV-ID`、`sha256`、`occurrences` 和 `relations`。出现行含 `id/CLM-ID/start_byte/end_byte/quote`，可选 `DATA-IDs/CIT-IDs`，或使用历史 `location`。关系含 `id/CLM-ID/SRC-ID/EVID-ID/target_atomic_clause/direction`，可选 `scope/source_sha256/strength/dimensions/status`。适配器比较提供的行，不读取原证据，未做全卷台账出具。历史状态及文件只读。
- `--decisions` 为 JSON 根含 `old/new` 的完整稿件身份对象（来自比较报告），及 `decisions` 数组。每项有 `DEC-ID/change_id/decision/reason/actor`，决定为 accept/reject/revise/defer。身份须与实际当前比较一致。
- 执行返回0表示生成指定报告，或关闭后明确跳过；返回2表示输入/路径/范围/输出检查失败。无报告、部分覆盖和旧报告不得冒充已执行范围。同一REV标两个不同稿件会拒绝。
- 每个输入最大512 KiB，最多800块，比较最多8,000保护事件，输出及核验报告最大32 MiB。按章拆分会损失部分跨章线索。新报告以同目录临时文件和无覆盖硬链接发布。强杀可能留下私有暂存文件；先核目标和稿件身份再使用新输出名恢复。无硬链接的平台可保留原流程并记录限制。
