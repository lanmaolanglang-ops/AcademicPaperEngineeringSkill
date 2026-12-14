# 实际文件定位

沿用 Ledger 的 F06 定位契约。工具按 SHA-256 复核原件，修改后须重新定位。输入 EVID-ID、source（SRC-ID、kind、description、document_ref 或外部来源绑定）、format、locator、quote。外部 source 沿用方法核查接口，来源归属与位置准确分别输出。

在 Skill 根目录运行下列命令，将 task-root 替换为实际授权目录。输入和输出均按命令执行目录解析，输出须为新路径。

```text
python -B scripts/locate_evidence.py --allowed-root task-root --input task-root/locator.json --output task-root/new-location.json
```

| format | locator | 实际边界 |
|---|---|---|
| markdown/txt | line_start、可选line_end | UTF-8实际物理行，摘录核对 |
| pdf | physical_page(从1开始)，可选page_label/section/region[x0,y0,x1,y1] | 文本和选区使用 PyMuPDF 未旋转页坐标，左上角为原点。渲染选区随页面旋转。页标签与印刷页码分别核对 |
| image | region_pixels | PIL实际像素区域，只返回区域和OCR未运行 |
| docx | kind=paragraph/paragraph/section_path 或 kind=table_cell/table/row/cell | 支持正文直接子段落和简单表格。章节路径识别 Heading1–9 与本包排版样式 APEHeading1–3。段落号随版本复核 |
| xlsx | sheet/range及可选headers(标签→单元格地址) | openpyxl 最多 100 格。保留空格位并以 null 表示空值。日期和时间采用 ISO 格式，时长用 Python timedelta 字符串。formula、value、cached_value 分开，recalculated 始终为 false |

PDF默认Partial/EXTRACTED_NOT_VISUALLY_CHECKED。扫描/图像默认Partial/REGION_ONLY_OCR_NOT_RUN，不执行OCR。输出render_sha256用于把真实图像检查绑定当前原件/页/区域。PDF图像按PyMuPDF 1.5倍、alpha=false生成PNG，独立图像按选区RGB像素哈希；实际查看后另存visual_review_ref(context_sha256/render_sha256/reviewer/reviewed_at/scope/reason/matches)。一致可记录Passed/实际视觉确认，不一致Failed/VISUAL_CONFLICT；未提供或过时不能继承确认。审核者真实性不由本脚本认证。

DOCX嵌套文本框、嵌套/合并表、脚注、页眉脚等未实现对象拒绝并交人工；不改任何XML或样式。没有渲染不得编DOCX页码。XLSX缓存值可能缺失/过时，没有公式重算。OCR、跨平台、隐藏文本与全部复杂版式没有通用自动保证。证据成功定位始终claim_support Unknown；需原引用与语义审查才能建立支持关系。
