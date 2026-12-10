#!/usr/bin/env python3
"""Build the editable course report for the scheduling assignment."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


BLACK = "000000"
LIGHT_BORDER = "D9D9D9"
HEADER_FILL = "D9E2F3"
PALE_FILL = "F5F7FA"
BODY_FONT = "宋体"
HEADING_FONT = "Microsoft YaHei"
LATIN_FONT = "Times New Roman"


def set_run_fonts(run, east_asia: str, latin: str = LATIN_FONT) -> None:
    run.font.name = latin
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), latin)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), latin)
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), east_asia)


def set_style_font(style, east_asia: str, size: float, bold: bool = False) -> None:
    style.font.name = LATIN_FONT
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor(0, 0, 0)
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    rfonts.set(qn("w:ascii"), LATIN_FONT)
    rfonts.set(qn("w:hAnsi"), LATIN_FONT)
    rfonts.set(qn("w:eastAsia"), east_asia)


def shade_cell(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)
    shd.set(qn("w:color"), "auto")


def set_cell_border(cell, color: str = LIGHT_BORDER) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "6")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_cell_margins(cell, top: int = 90, start: int = 100, bottom: int = 90, end: int = 100) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    margins = tc_pr.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        tc_pr.append(margins)
    for side, width in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = margins.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            margins.append(node)
        node.set(qn("w:w"), str(width))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    tr_pr.append(repeat)


def prevent_row_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    no_split = OxmlElement("w:cantSplit")
    tr_pr.append(no_split)


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("第 ")
    set_run_fonts(run, BODY_FONT)
    run.font.size = Pt(9)
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")
    field_run = paragraph.add_run()
    field_run._r.append(fld_char_begin)
    field_run._r.append(instr_text)
    field_run._r.append(fld_char_end)
    set_run_fonts(field_run, BODY_FONT)
    field_run.font.size = Pt(9)
    suffix = paragraph.add_run(" 页")
    set_run_fonts(suffix, BODY_FONT)
    suffix.font.size = Pt(9)


def add_body(document, text: str, space_after: float = 6) -> None:
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(space_after)
    paragraph.paragraph_format.line_spacing = 1.35
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = paragraph.add_run(text)
    set_run_fonts(run, BODY_FONT)
    run.font.size = Pt(11)


def add_pseudocode(document, lines: list[str]) -> None:
    for index, line in enumerate(lines):
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.left_indent = Inches(0.22 if not line.endswith(":") else 0.08)
        paragraph.paragraph_format.space_after = Pt(2 if index < len(lines) - 1 else 7)
        paragraph.paragraph_format.line_spacing = 1.16
        run = paragraph.add_run(line)
        set_run_fonts(run, BODY_FONT, "Consolas")
        run.font.size = Pt(9.5)


def add_caption(document, text: str) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(4)
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.paragraph_format.keep_with_next = True
    run = paragraph.add_run(text)
    set_run_fonts(run, BODY_FONT)
    run.font.size = Pt(9.5)
    run.font.bold = True


def add_data_table(
    document,
    headers: list[str],
    rows: list[list[str]],
    widths: list[float],
    font_size: float = 9.2,
    alignments: list[WD_ALIGN_PARAGRAPH] | None = None,
):
    table = document.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.allow_autofit = False
    table_pr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    table_pr.append(layout)

    for index, (cell, header, width) in enumerate(zip(table.rows[0].cells, headers, widths)):
        cell.width = Inches(width)
        shade_cell(cell, HEADER_FILL)
        set_cell_border(cell)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(header)
        set_run_fonts(run, HEADING_FONT)
        run.font.size = Pt(font_size)
        run.font.bold = True
    set_repeat_table_header(table.rows[0])
    prevent_row_split(table.rows[0])

    for row_index, row_values in enumerate(rows):
        row = table.add_row()
        prevent_row_split(row)
        for column_index, (cell, value, width) in enumerate(zip(row.cells, row_values, widths)):
            cell.width = Inches(width)
            if row_index % 2 == 1:
                shade_cell(cell, PALE_FILL)
            set_cell_border(cell)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            paragraph = cell.paragraphs[0]
            if alignments:
                paragraph.alignment = alignments[column_index]
            else:
                paragraph.alignment = (
                    WD_ALIGN_PARAGRAPH.LEFT if column_index == 0 else WD_ALIGN_PARAGRAPH.CENTER
                )
            paragraph.paragraph_format.space_after = Pt(0)
            paragraph.paragraph_format.line_spacing = 1.12
            run = paragraph.add_run(value)
            set_run_fonts(run, BODY_FONT)
            run.font.size = Pt(font_size)
    return table


def add_heading(document, text: str, level: int = 1) -> None:
    paragraph = document.add_paragraph(style=f"Heading {level}")
    paragraph.paragraph_format.keep_with_next = True
    paragraph.paragraph_format.space_before = Pt(10 if level == 1 else 7)
    paragraph.paragraph_format.space_after = Pt(4 if level == 1 else 3)
    run = paragraph.add_run(text)
    set_run_fonts(run, HEADING_FONT)
    run.font.size = Pt(15 if level == 1 else 12.5)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0, 0, 0)


def configure_document(document: Document) -> None:
    section = document.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(0.82)
    section.bottom_margin = Inches(0.78)
    section.left_margin = Inches(0.92)
    section.right_margin = Inches(0.92)
    section.header_distance = Inches(0.35)
    section.footer_distance = Inches(0.35)

    normal = document.styles["Normal"]
    set_style_font(normal, BODY_FONT, 11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.35

    title = document.styles["Title"]
    set_style_font(title, HEADING_FONT, 24, bold=True)
    title.paragraph_format.space_after = Pt(8)

    for level, size in ((1, 15), (2, 12.5)):
        style = document.styles[f"Heading {level}"]
        set_style_font(style, HEADING_FONT, size, bold=True)
        style.font.color.rgb = RGBColor(0, 0, 0)

    add_page_number(section.footer.paragraphs[0])


def add_cover(document: Document) -> None:
    for _ in range(2):
        document.add_paragraph()
    paragraph = document.add_paragraph(style="Title")
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("带收益的任务调度课程大作业报告")
    set_run_fonts(run, HEADING_FONT)

    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(38)
    run = subtitle.add_run("参考题 02  任务调度与资源分配")
    set_run_fonts(run, HEADING_FONT)
    run.font.size = Pt(14)
    run.font.bold = True

    summary = document.add_paragraph()
    summary.alignment = WD_ALIGN_PARAGRAPH.CENTER
    summary.paragraph_format.left_indent = Inches(0.75)
    summary.paragraph_format.right_indent = Inches(0.75)
    summary.paragraph_format.line_spacing = 1.45
    summary.paragraph_format.space_after = Pt(54)
    run = summary.add_run(
        "本项目实现一个可运行的加权区间调度工具，采用排序与二分查找辅助的"
        "动态规划，在 100000 个任务的课程数据上给出可复现的最优调度结果。"
    )
    set_run_fonts(run, BODY_FONT)
    run.font.size = Pt(11.5)

    metadata = [
        ("课程名称", "高级算法设计与分析"),
        ("项目主题", "带收益的活动选择"),
        ("组号", "____________"),
        ("小组成员", "____________"),
        ("提交日期", "2026 年 11 月 30 日"),
    ]
    for label, value in metadata:
        paragraph = document.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_after = Pt(7)
        label_run = paragraph.add_run(f"{label}：")
        set_run_fonts(label_run, HEADING_FONT)
        label_run.font.size = Pt(10.5)
        label_run.font.bold = True
        value_run = paragraph.add_run(value)
        set_run_fonts(value_run, BODY_FONT)
        value_run.font.size = Pt(10.5)

    document.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def build_report(output_path: Path) -> None:
    document = Document()
    configure_document(document)
    add_cover(document)

    add_heading(document, "一 问题定义")
    add_body(
        document,
        "输入包含 n 个任务，每个任务具有唯一标识、开始时间、结束时间和正收益。"
        "一台设备同一时刻只能执行一个任务；若前一任务的结束时间不大于后一任务的开始时间，"
        "则两个任务可以相邻执行。目标是选择一个互不冲突的任务子集，使收益总和最大。"
        "该目标不同于最大化任务数量，因为高收益长任务可能优于多个低收益短任务。",
    )
    add_body(
        document,
        "输入文件 tasks.tsv 使用四列 task_id、start、end、value，均为整数且满足 "
        "start < end、value > 0。输出 result.tsv 只需要一行，依次给出 max_value、"
        "selected_count 和以英文逗号分隔的 selected_ids。若存在多个最优方案，程序输出其中任意一个。",
    )

    add_heading(document, "二 算法设计")
    add_heading(document, "2.1 排序与兼容前缀", level=2)
    add_body(
        document,
        "将任务按结束时间升序排列，结束时间相同时依次按开始时间和任务标识排序。"
        "对第 i 个任务，记 P(i) 为结束时间不晚于其开始时间的任务数量。由于任务已按结束时间排序，"
        "所有与任务 i 兼容的较早任务恰好构成前 P(i) 个任务组成的连续前缀。"
        "程序在结束时间数组上调用二分查找 bisect_right，因此每个 P(i) 可在 O(log n) 时间内得到。",
    )

    add_heading(document, "2.2 状态、转移与方案恢复", level=2)
    add_body(
        document,
        "令 dp[i] 表示仅考虑排序后的前 i 个任务时可获得的最大收益，dp[0] = 0。"
        "对于第 i 个任务，最优方案要么不选择它，保留 dp[i - 1]；要么选择它，"
        "再接上前 P(i) 个任务的最优方案。因此状态转移为 "
        "dp[i] = max(dp[i - 1], value[i] + dp[P(i)])。",
    )
    add_pseudocode(
        document,
        [
            "按 finish 升序排序任务 T[1..n]，并记录对应的 finish 数组",
            "dp[0] ← 0",
            "for i ← 1 to n:",
            "    p ← upper_bound(finish, start[i], 0, i - 1)",
            "    dp[i] ← max(dp[i - 1], dp[p] + value[i])",
            "i ← n; selected ← 空序列",
            "while i > 0:",
            "    若 dp[i] > dp[i - 1]，输出 T[i] 并令 i ← p；否则令 i ← i - 1",
            "反转 selected，使其按开始时间排列",
        ],
    )
    add_body(
        document,
        "恢复阶段只在选择当前任务能够严格改善收益时把任务加入方案，然后跳到兼容前缀的末尾。"
        "因此恢复过程至多处理 n 个任务，不会再次进行排序。",
    )

    add_heading(document, "三 正确性")
    add_heading(document, "3.1 最优子结构", level=2)
    add_body(
        document,
        "考虑前 i 个任务的任一最优方案。若它不包含任务 i，则其收益不超过 dp[i - 1]。"
        "若它包含任务 i，则其余任务都必须与任务 i 兼容，并且全部来自前 P(i) 个任务；"
        "替换其中前 P(i) 个任务的部分为对应最优方案，不会减少总收益。"
        "所以该方案至多为 value[i] + dp[P(i)]。两类情况共同覆盖全部可行方案，转移不会遗漏最优解。",
    )
    add_heading(document, "3.2 归纳证明", level=2)
    add_body(
        document,
        "基础情形 dp[0] = 0 正确。假设所有小于 i 的状态都等于相应前缀的最优收益。"
        "根据上面的最优子结构，dp[i - 1] 和 value[i] + dp[P(i)] 分别是“不选任务 i”和"
        "“选任务 i”两类方案的最优值，取两者较大值后 dp[i] 即为前 i 个任务的最优值。"
        "归纳到 i = n，dp[n] 就是全局最大收益。恢复过程沿实现该最大值的转移逆向追踪，"
        "因此得到的任务集合合法且总收益等于 dp[n]。",
    )
    add_heading(document, "3.3 边界条件与独立校验", level=2)
    add_body(
        document,
        "若任务开始时间等于前一任务结束时间，二分查找仍会把前一任务计入兼容前缀，"
        "正确对应题目允许的相邻执行。若 dp[i - 1] 等于选择任务 i 的收益，程序选择不选任务 i；"
        "这不会改变最优值，只固定一种确定性的并列处理方式。输出前还会检查任务是否存在、"
        "是否重复、区间是否冲突以及收益求和是否正确。",
    )

    add_heading(document, "四 复杂度与参照实现")
    add_body(
        document,
        "排序耗时 O(n log n)，每个任务执行一次二分查找并完成常数次动态规划转移，"
        "恢复方案耗时 O(n)，故总时间复杂度 O(n log n)。排序后的任务、结束时间数组、"
        "动态规划数组和选中结果共占 O(n) 空间。",
    )
    add_caption(document, "表 1  不同实现方式对比")
    add_data_table(
        document,
        ["实现方式", "时间复杂度", "空间复杂度", "用途"],
        [
            ["排序 + 二分 + DP", "O(n log n)", "O(n)", "默认求解器"],
            ["二次时间 DP", "O(n²)", "O(n)", "小规模独立交叉验证"],
            ["穷举子集", "O(2ⁿ·n log n)", "O(n)", "极小规模正确性基准"],
            ["最早结束贪心", "O(n log n)", "O(n)", "反例与策略比较"],
        ],
        [1.45, 1.10, 1.05, 1.95],
        alignments=[
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.LEFT,
        ],
    )
    add_body(
        document,
        "默认求解器使用第一种实现。其余三种实现不替代主算法，而是用于提供彼此独立的验证依据。"
        "特别是在课程反例中，最早结束贪心选择 A、B、D，总收益为 3；动态规划选择 C、D，总收益为 11。",
        space_after=3,
    )

    add_heading(document, "五 实验设计与结果")
    add_body(
        document,
        "实验在 Windows 环境中使用 Python 3.12.14 单线程执行。每组实例先读取 TSV，"
        "再只对求解阶段计时；每组运行 5 次并取中位数，100000 任务组运行 3 次。"
        "峰值内存通过 Python tracemalloc 统计求解阶段的受跟踪内存，不包括解释器本身和输入文件读取。"
        "所有输出均经过区间冲突、任务唯一性和收益求和校验。",
    )
    add_caption(document, "表 2  课程数据上的实验结果")
    add_data_table(
        document,
        ["数据集", "任务数", "最大收益", "选中数", "时间 / ms", "峰值 / MiB"],
        [
            ["medium_1k", "1 000", "12 607", "121", "1.631", "0.033"],
            ["large_10k", "10 000", "124 839", "1 251", "26.027", "0.717"],
            ["stress_100k", "100 000", "1 253 115", "12 460", "346.016", "8.270"],
            ["dense_10k", "10 000", "21 867", "188", "26.734", "0.717"],
            ["sparse_10k", "10 000", "503 480", "5 850", "26.749", "0.717"],
        ],
        [1.12, 0.82, 1.02, 0.82, 0.95, 0.95],
    )
    add_body(
        document,
        "任务数从 10000 增至 100000 时，中位求解时间由 26.027 ms 增至 346.016 ms，"
        "约为 13.3 倍；O(n log n) 在同规模比下约增长 12.5 倍，二者接近。"
        "峰值受跟踪内存由 0.717 MiB 增至 8.270 MiB，约为 11.5 倍，符合 O(n) 空间趋势。"
        "这些结果支持理论复杂度，同时仍会受到本机缓存状态和测量波动影响。",
    )
    add_body(
        document,
        "dense_10k 与 sparse_10k 的任务数相同，但 dense 分布中大量区间互相覆盖，"
        "最终只选中 188 个任务，收益为 21867；sparse 分布可以容纳更多相邻任务，"
        "选中 5850 个任务，收益为 503480。两者的运行时间差异较小，说明本算法的瓶颈主要来自"
        "排序和逐任务状态更新；区间重叠程度会明显影响可选任务数量与总收益，"
        "但不改变 O(n log n) 的渐进复杂度。",
    )
    add_body(
        document,
        "正确性验证分三层进行。第一，课程样例得到收益 11 和 T1、T2、T4；第二，"
        "150 个随机小实例上，快速动态规划、二次时间动态规划和穷举法得到完全相同的最大收益；"
        "第三，全部课程数据输出均通过独立合法解校验，三个 10000 任务实例的快速动态规划结果"
        "还与二次时间动态规划的最优值逐一相同。课程数据没有提供标准答案，因此报告不声称"
        "与隐藏答案逐项比对。",
    )

    add_heading(document, "六 改进与局限")
    add_body(
        document,
        "当前实现以清晰和可验证为主。它把全部任务保存在内存中，100000 任务实例仍然只需"
        "约 8.3 MiB 的受跟踪求解内存，但输入规模继续增大时，Python 对象开销会成为主要限制。"
        "若任务已按结束时间排序，可跳过排序阶段；若只需最大收益而无需输出任务编号，"
        "还可以合并动态规划数组和兼容前缀，进一步降低常数空间。",
    )
    add_body(
        document,
        "实际调度还可能涉及多台设备、任务优先级、延迟收益或执行期限。多设备扩展可以先按设备拆分，"
        "再处理跨设备分配；带截止时间的单设备问题则需要增加可用时间或拒绝任务的状态。"
        "这些扩展会改变状态定义和复杂度，不能直接使用当前单设备模型。",
    )

    add_heading(document, "七 结论")
    add_body(
        document,
        "本实现采用排序、二分查找和动态规划，在 O(n log n) 时间和 O(n) 空间内求出"
        "带收益区间调度的全局最优解。课程样例、随机穷举交叉验证和 100000 任务压力测试均通过。"
        "实验同时说明，最早结束贪心只适合最大化任务数量，不能直接用于最大化总收益。",
    )

    add_heading(document, "八 成员贡献")
    add_caption(document, "表 3  小组成员及贡献")
    add_data_table(
        document,
        ["成员", "姓名与学号", "主要贡献"],
        [
            ["组员 1", "待填写", "算法设计、核心实现"],
            ["组员 2", "待填写", "测试、结果校验"],
            ["组员 3", "待填写", "实验、数据整理"],
            ["组员 4", "待填写", "报告撰写、演示材料"],
            ["组员 5", "待填写", "复现验证、答辩准备"],
        ],
        [0.85, 1.70, 2.65],
        alignments=[
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.LEFT,
        ],
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(output_path)


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[1]
    build_report(project_root / "带收益的任务调度_课程大作业报告.docx")
