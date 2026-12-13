# 实验装置与技术路线图 — 作品提交说明

## 好任务

在实验方案设计、论文方法部分撰写、组会汇报与基金申请中，科研人员必须将“装置如何搭建、接口如何对接、物料/能量/信号如何流动、研究路线分哪几个阶段与判定门”精准绘制为可核验的工程与路线图。现有通用 Agent 在该任务中高频暴露五类问题：

1. **装置与接口错漏**：部件名称与数量对不上原文、随意补齐未记载的管路连接、混淆物理三通汇流点（junction）与无连接的管路交叉（crossover），或颠倒进料/排液/废料/回流方向。
2. **工艺与路线失序**：步骤编号与正文脱节、并行支路与串行依赖混为一谈、缺少判定条件分支与返工回流路径。
3. **图例与线型自相矛盾**：物料流、电源/热能、测控信号混用同色实线，图例未覆盖图面实际线型或颜色不匹配。
4. **破坏性改图与不可编辑**：仅交付栅格位图截图，或在修改既有 SVG 时整图重绘导致原分组 ID、几何与样式丢失。
5. **跨引擎导出崩坏**：使用 SVG 滤镜导致轻量渲染器发黑发糊，或文字转曲/中文字体缺失导致导出 PDF 无法二次编辑。

## 好作品

本作品交付一套完整、纯矢量、可独立复跑的实验装置与技术路线图 Skill（`experimental-setup-and-research-workflow`），由 6 个核心脚本、3 份工程与纯矢量模式指南及离线自测套件构成：

- **单命令证据摄取（`scripts/source_intake.py`）**：一次性计算 `/input` 全文件 SHA-256 哈希，提取带页码边界的 PDF 正文与图表标题，生成精简可读的 `intake_summary.md` 与 `intake_report.json`，支持定点单页渲染（`render-page`）与高 DPI 局部裁剪（`crop`），同步盘点 CSV/TSV/XLSX 表与已有 SVG。
- **双轨纯矢量装置与技术路线绘制（`scripts/roadmap.py` + `references/apparatus_svg_patterns.md`）**：
  - **结构化端口与交叉桥引擎（`scripts/roadmap.py`）**：原生支持 `apparatus`（实验装置）与 `workflow`（技术路线）双模式、15 类装置/流程符号、组件显式端口（`left`/`right`/`top`/`bottom` 及 `in`/`out`/`both` 角色校验）与 7 类冗余视觉编码连线（`material` 绿实线、`power` 橙长虚线、`signal` 蓝点线、`assembly` 物理关联、`sequence` 流程主序、`dependency` 依赖、`uncertain` 未知）；**自动在无连接交叉处生成短矢量断口并将真实三通汇流绘制为实心圆点**，同步检测 `route_contacts` 与 `overlapping_route_pairs`，输出分层可编辑 SVG 与完整元素级证据台账。
  - **期刊级原生纯矢量 SVG 模式库（`references/apparatus_svg_patterns.md`）**：针对复杂反应器、流体泵阀、局部放大插图（zoom inset）或阶段里程碑路线图，提供零 `<filter>`、零 `...` 截断的纯矢量 SVG 规范与可复用组件片段，支持自由编写高精度原生分层 SVG 并保留统一台账。
- **保真外科手术式 SVG 编辑、多子图拼装与多引擎导出（`scripts/artifact.py`）**：支持 `inspect`、单/批量文本与属性定点修订（`edit-text` / `edit-attr` / `edit-batch`，每次修改后回滚并校验规范化 XML `c14n` 一致，证实 `other_xml_changes: false`）、`<g transform>` 无冲突多子图矢量拼装（`compose`）与 `inkscape → rsvg-convert → cairosvg → pymupdf` 级联 1 页 PDF + 300 DPI PNG 渲染校验（`render`）。
- **源表驱动可编辑图表与动态契约封装（`scripts/chart.py` + `scripts/build_result.py`）**：直接由 CSV/TSV 生成可编辑数据子图（`svg.fonttype = 'none'`、Okabe-Ito 配色、行号 `svg_id` 血缘），并通过非阻塞 `build_result.py` 对齐 `/input/case.json` 的全部 `output_contract` 字段写入 `/app/output/result.json`。

**适用条件与边界**：`roadmap.py` 仅需 Python 3.9+ 标准库即可运行；完整摄取、渲染与绘图依赖 `lxml`、`PyMuPDF`、`Pillow`、`matplotlib`、`openpyxl`。不负责原始实验数据统计拟合或编造缺失装置参数；未定接口与不确定流向在图面与 JSON 中显式标注。

## 好效果

我们在完全离线的合成实验装置与多子图基准（`scripts/self_test.py`，基于 `examples/setup.json` 示踪剂观测实验台、合成工艺流程与数据表）上完成了端到端实测验证（正式测评分数由评测平台独立产生，此处不编造任何平台得分）：

1. **实验装置端口路由与纯矢量零滤镜校验**：`roadmap.py` 生成包含 5 个核心装置部件、8 个带角色端口、物理工作台框体、物料绿实线与测控蓝点线的分层可编辑 SVG，`filter_elements = 0`、`route_contacts = []`、`overlapping_route_pairs = []`，1 页矢量 PDF 与 200+ DPI RGB PNG 导出及文字抽取校验全通过。
2. **技术路线图阶段与回流路径验证**：同步验证 `mode: "workflow"` 多阶段编号流程、判定分支条件与返工回流环路无重叠生成与矢量导出。
3. **保真改图可逆校验、多子图拼装与契约合规**：`artifact.py edit-batch` 定点修改装置标签与属性，规范化 XML 回滚校验确认 `other_xml_changes = false`；`compose` 将装置图（Panel A）与实测响应曲线图（Panel B）无 ID 冲突拼装为单份分层可编辑 SVG 并验证导出；`build_result.py` 对齐全部 `output_contract` 必需字段且提交包严格满足纯 UTF-8 文本约束。
