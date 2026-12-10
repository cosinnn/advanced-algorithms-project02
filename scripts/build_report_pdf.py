#!/usr/bin/env python3
"""Build a visually stable PDF edition of the course report."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = PROJECT_ROOT / "带收益的任务调度_课程大作业报告.pdf"

BODY_FONT = "SimSun"
HEADING_FONT = "SimHei"
BORDER = colors.HexColor("#D9D9D9")
HEADER_FILL = colors.HexColor("#D9E2F3")
ROW_FILL = colors.HexColor("#F5F7FA")


def register_fonts() -> None:
    pdfmetrics.registerFont(TTFont("SimSun", r"C:\Windows\Fonts\simsun.ttc", subfontIndex=0))
    pdfmetrics.registerFont(TTFont("SimHei", r"C:\Windows\Fonts\simhei.ttf"))


def styles() -> dict[str, ParagraphStyle]:
    sample = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "ReportTitle",
            parent=sample["Title"],
            fontName=HEADING_FONT,
            fontSize=23,
            leading=32,
            alignment=TA_CENTER,
            textColor=colors.black,
            spaceAfter=20,
        ),
        "subtitle": ParagraphStyle(
            "Subtitle",
            parent=sample["Normal"],
            fontName=BODY_FONT,
            fontSize=13,
            leading=20,
            alignment=TA_CENTER,
            spaceAfter=40,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=sample["BodyText"],
            fontName=BODY_FONT,
            fontSize=10.4,
            leading=16.3,
            alignment=TA_JUSTIFY,
            textColor=colors.black,
            spaceAfter=5,
            wordWrap="CJK",
        ),
        "cover_body": ParagraphStyle(
            "CoverBody",
            parent=sample["BodyText"],
            fontName=BODY_FONT,
            fontSize=11.2,
            leading=19,
            alignment=TA_CENTER,
            textColor=colors.black,
            wordWrap="CJK",
            leftIndent=0.65 * inch,
            rightIndent=0.65 * inch,
            spaceAfter=30,
        ),
        "cover_meta": ParagraphStyle(
            "CoverMeta",
            parent=sample["Normal"],
            fontName=BODY_FONT,
            fontSize=10.5,
            leading=18,
            alignment=TA_CENTER,
            spaceAfter=5,
        ),
        "h1": ParagraphStyle(
            "Heading1",
            parent=sample["Heading1"],
            fontName=HEADING_FONT,
            fontSize=14.5,
            leading=21,
            textColor=colors.black,
            spaceBefore=10,
            spaceAfter=5,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "Heading2",
            parent=sample["Heading2"],
            fontName=HEADING_FONT,
            fontSize=11.8,
            leading=17,
            textColor=colors.black,
            spaceBefore=7,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "pseudo": ParagraphStyle(
            "Pseudocode",
            parent=sample["Code"],
            fontName=BODY_FONT,
            fontSize=8.6,
            leading=12.5,
            leftIndent=12,
            spaceAfter=1.7,
            textColor=colors.black,
            wordWrap="CJK",
        ),
        "caption": ParagraphStyle(
            "Caption",
            parent=sample["Normal"],
            fontName=BODY_FONT,
            fontSize=9.3,
            leading=13,
            alignment=TA_CENTER,
            spaceBefore=3,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "cell": ParagraphStyle(
            "Cell",
            parent=sample["Normal"],
            fontName=BODY_FONT,
            fontSize=8.7,
            leading=12.2,
            wordWrap="CJK",
        ),
        "cell_center": ParagraphStyle(
            "CellCenter",
            parent=sample["Normal"],
            fontName=BODY_FONT,
            fontSize=8.7,
            leading=12.2,
            alignment=TA_CENTER,
            wordWrap="CJK",
        ),
    }


def P(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text, style)


def table(
    data: list[list[str]],
    widths: list[float],
    style_map: dict[str, ParagraphStyle],
    center_columns: set[int] | None = None,
) -> Table:
    center_columns = center_columns or set()
    rendered = []
    for row_index, row in enumerate(data):
        rendered_row = []
        for column_index, value in enumerate(row):
            cell_style = (
                style_map["cell_center"]
                if row_index == 0 or column_index in center_columns
                else style_map["cell"]
            )
            rendered_row.append(P(value, cell_style))
        rendered.append(rendered_row)

    result = Table(rendered, colWidths=[width * inch for width in widths], repeatRows=1)
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), HEADER_FILL),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.black),
        ("FONTNAME", (0, 0), (-1, -1), BODY_FONT),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    for row_index in range(1, len(data)):
        if row_index % 2 == 0:
            commands.append(("BACKGROUND", (0, row_index), (-1, row_index), ROW_FILL))
    result.setStyle(TableStyle(commands))
    return result


def add_page_number(canvas, document) -> None:
    canvas.saveState()
    canvas.setFont(BODY_FONT, 8.5)
    canvas.setFillColor(colors.black)
    canvas.drawCentredString(letter[0] / 2, 0.42 * inch, f"第 {canvas.getPageNumber()} 页")
    canvas.restoreState()


def build_story(style_map: dict[str, ParagraphStyle]) -> list:
    body = style_map["body"]
    story = [
        Spacer(1, 0.57 * inch),
        P("带收益的任务调度课程大作业报告", style_map["title"]),
        P("参考题 02&nbsp;&nbsp;任务调度与资源分配", style_map["subtitle"]),
        P(
            "本项目实现一个可运行的加权区间调度工具，采用排序与二分查找辅助的"
            "动态规划，在 100000 个任务的课程数据上给出可复现的最优调度结果。",
            style_map["cover_body"],
        ),
        Spacer(1, 0.38 * inch),
    ]
    for label, value in (
        ("课程名称", "高级算法设计与分析"),
        ("项目主题", "带收益的活动选择"),
        ("组号", "____________"),
        ("小组成员", "____________"),
        ("提交日期", "2026 年 11 月 30 日"),
    ):
        story.append(P(f"{label}：{value}", style_map["cover_meta"]))
    story.append(PageBreak())

    story.extend(
        [
            P("一 问题定义", style_map["h1"]),
            P(
                "输入包含 n 个任务，每个任务具有唯一标识、开始时间、结束时间和正收益。"
                "一台设备同一时刻只能执行一个任务；若前一任务的结束时间不大于后一任务的开始时间，"
                "则两个任务可以相邻执行。目标是选择一个互不冲突的任务子集，使收益总和最大。"
                "该目标不同于最大化任务数量，因为高收益长任务可能优于多个低收益短任务。",
                body,
            ),
            P(
                "输入文件 tasks.tsv 使用四列 task_id、start、end、value，均为整数且满足 "
                "start &lt; end、value &gt; 0。输出 result.tsv 只需要一行，依次给出 max_value、"
                "selected_count 和以英文逗号分隔的 selected_ids。若存在多个最优方案，"
                "程序输出其中任意一个。",
                body,
            ),
            P("二 算法设计", style_map["h1"]),
            P("2.1 排序与兼容前缀", style_map["h2"]),
            P(
                "将任务按结束时间升序排列，结束时间相同时依次按开始时间和任务标识排序。"
                "对第 i 个任务，记 P(i) 为结束时间不晚于其开始时间的任务数量。"
                "由于任务已按结束时间排序，所有与任务 i 兼容的较早任务恰好构成前 P(i) 个任务组成的连续前缀。"
                "程序在结束时间数组上调用二分查找 bisect_right，因此每个 P(i) 可在 O(log n) 时间内得到。",
                body,
            ),
            P("2.2 状态、转移与方案恢复", style_map["h2"]),
            P(
                "令 dp[i] 表示仅考虑排序后的前 i 个任务时可获得的最大收益，dp[0] = 0。"
                "对于第 i 个任务，最优方案要么不选择它，保留 dp[i - 1]；要么选择它，"
                "再接上前 P(i) 个任务的最优方案。因此状态转移为 "
                "dp[i] = max(dp[i - 1], value[i] + dp[P(i)])。",
                body,
            ),
        ]
    )
    for line in (
        "按 finish 升序排序任务 T[1..n]，并记录对应的 finish 数组",
        "dp[0] ← 0",
        "for i ← 1 to n:",
        "    p ← upper_bound(finish, start[i], 0, i - 1)",
        "    dp[i] ← max(dp[i - 1], dp[p] + value[i])",
        "i ← n; selected ← 空序列",
        "while i &gt; 0:",
        "    若 dp[i] &gt; dp[i - 1]，输出 T[i] 并令 i ← p；否则令 i ← i - 1",
        "反转 selected，使其按开始时间排列",
    ):
        story.append(P(line, style_map["pseudo"]))
    story.extend(
        [
            Spacer(1, 3),
            P(
                "恢复阶段只在选择当前任务能够严格改善收益时把任务加入方案，然后跳到兼容前缀的末尾。"
                "因此恢复过程至多处理 n 个任务，不会再次进行排序。",
                body,
            ),
            P("三 正确性", style_map["h1"]),
            P("3.1 最优子结构", style_map["h2"]),
            P(
                "考虑前 i 个任务的任一最优方案。若它不包含任务 i，则其收益不超过 dp[i - 1]。"
                "若它包含任务 i，则其余任务都必须与任务 i 兼容，并且全部来自前 P(i) 个任务；"
                "替换其中前 P(i) 个任务的部分为对应最优方案，不会减少总收益。"
                "所以该方案至多为 value[i] + dp[P(i)]。两类情况共同覆盖全部可行方案，转移不会遗漏最优解。",
                body,
            ),
            P("3.2 归纳证明与边界条件", style_map["h2"]),
            P(
                "基础情形 dp[0] = 0 正确。假设所有小于 i 的状态都等于相应前缀的最优收益。"
                "根据最优子结构，dp[i - 1] 和 value[i] + dp[P(i)] 分别是“不选任务 i”和"
                "“选任务 i”两类方案的最优值，取两者较大值后 dp[i] 即为前 i 个任务的最优值。"
                "归纳到 i = n，dp[n] 就是全局最大收益。恢复过程沿实现该最大值的转移逆向追踪，"
                "因此得到的任务集合合法且总收益等于 dp[n]。",
                body,
            ),
            P(
                "若任务开始时间等于前一任务结束时间，二分查找仍会把前一任务计入兼容前缀，"
                "正确对应题目允许的相邻执行。若 dp[i - 1] 等于选择任务 i 的收益，程序选择不选任务 i；"
                "这不会改变最优值，只固定一种确定性的并列处理方式。输出前还会检查任务是否存在、"
                "是否重复、区间是否冲突以及收益求和是否正确。",
                body,
            ),
            P("四 复杂度与参照实现", style_map["h1"]),
            P(
                "排序耗时 O(n log n)，每个任务执行一次二分查找并完成常数次动态规划转移，"
                "恢复方案耗时 O(n)，故总时间复杂度 O(n log n)。排序后的任务、结束时间数组、"
                "动态规划数组和选中结果共占 O(n) 空间。",
                body,
            ),
        ]
    )
    complexity = [
        ["实现方式", "时间复杂度", "空间复杂度", "用途"],
        ["排序 + 二分 + DP", "O(n log n)", "O(n)", "默认求解器"],
        ["二次时间 DP", "O(n²)", "O(n)", "小规模独立交叉验证"],
        ["穷举子集", "O(2ⁿ·n log n)", "O(n)", "极小规模正确性基准"],
        ["最早结束贪心", "O(n log n)", "O(n)", "反例与策略比较"],
    ]
    story.append(
        KeepTogether(
            [
                P("表 1&nbsp;&nbsp;不同实现方式对比", style_map["caption"]),
                table(complexity, [1.45, 1.05, 0.95, 2.18], style_map, {1, 2}),
            ]
        )
    )
    story.append(
        P(
            "默认求解器使用第一种实现。其余三种实现不替代主算法，而是用于提供彼此独立的验证依据。"
            "特别是在课程反例中，最早结束贪心选择 A、B、D，总收益为 3；"
            "动态规划选择 C、D，总收益为 11。",
            body,
        )
    )
    story.extend(
        [
            P("五 实验设计与结果", style_map["h1"]),
            P(
                "实验在 Windows 环境中使用 Python 3.12.14 单线程执行。每组实例先读取 TSV，"
                "再只对求解阶段计时；每组运行 5 次并取中位数，100000 任务组运行 3 次。"
                "峰值内存通过 Python tracemalloc 统计求解阶段的受跟踪内存，不包括解释器本身和输入文件读取。"
                "所有输出均经过区间冲突、任务唯一性和收益求和校验。",
                body,
            ),
        ]
    )
    experiments = [
        ["数据集", "任务数", "最大收益", "选中数", "时间 / ms", "峰值 / MiB"],
        ["medium_1k", "1 000", "12 607", "121", "1.631", "0.033"],
        ["large_10k", "10 000", "124 839", "1 251", "26.027", "0.717"],
        ["stress_100k", "100 000", "1 253 115", "12 460", "346.016", "8.270"],
        ["dense_10k", "10 000", "21 867", "188", "26.734", "0.717"],
        ["sparse_10k", "10 000", "503 480", "5 850", "26.749", "0.717"],
    ]
    story.append(
        KeepTogether(
            [
                P("表 2&nbsp;&nbsp;课程数据上的实验结果", style_map["caption"]),
                table(experiments, [1.00, 0.76, 1.03, 0.80, 0.97, 1.02], style_map, {1, 2, 3, 4, 5}),
            ]
        )
    )
    story.extend(
        [
            P(
                "任务数从 10000 增至 100000 时，中位求解时间由 26.027 ms 增至 346.016 ms，"
                "约为 13.3 倍；O(n log n) 在同规模比下约增长 12.5 倍，二者接近。"
                "峰值受跟踪内存由 0.717 MiB 增至 8.270 MiB，约为 11.5 倍，符合 O(n) 空间趋势。"
                "这些结果支持理论复杂度，同时仍会受到本机缓存状态和测量波动影响。",
                body,
            ),
            P(
                "dense_10k 与 sparse_10k 的任务数相同，但 dense 分布中大量区间互相覆盖，"
                "最终只选中 188 个任务，收益为 21867；sparse 分布可以容纳更多相邻任务，"
                "选中 5850 个任务，收益为 503480。两者的运行时间差异较小，说明本算法的瓶颈主要来自"
                "排序和逐任务状态更新；区间重叠程度会明显影响可选任务数量与总收益，"
                "但不改变 O(n log n) 的渐进复杂度。",
                body,
            ),
            P(
                "正确性验证分三层进行。第一，课程样例得到收益 11 和 T1、T2、T4；第二，"
                "150 个随机小实例上，快速动态规划、二次时间动态规划和穷举法得到完全相同的最大收益；"
                "第三，全部课程数据输出均通过独立合法解校验，三个 10000 任务实例的快速动态规划结果"
                "还与二次时间动态规划的最优值逐一相同。课程数据没有提供标准答案，因此报告不声称"
                "与隐藏答案逐项比对。",
                body,
            ),
        ]
    )
    story.extend(
        [
            P("六 改进与局限", style_map["h1"]),
            P(
                "当前实现以清晰和可验证为主。它把全部任务保存在内存中，100000 任务实例仍然只需"
                "约 8.3 MiB 的受跟踪求解内存，但输入规模继续增大时，Python 对象开销会成为主要限制。"
                "若任务已按结束时间排序，可跳过排序阶段；若只需最大收益而无需输出任务编号，"
                "还可以合并动态规划数组和兼容前缀，进一步降低常数空间。",
                body,
            ),
            P(
                "实际调度还可能涉及多台设备、任务优先级、延迟收益或执行期限。多设备扩展可以先按设备拆分，"
                "再处理跨设备分配；带截止时间的单设备问题则需要增加可用时间或拒绝任务的状态。"
                "这些扩展会改变状态定义和复杂度，不能直接使用当前单设备模型。",
                body,
            ),
            P("七 结论", style_map["h1"]),
            P(
                "本实现采用排序、二分查找和动态规划，在 O(n log n) 时间和 O(n) 空间内求出"
                "带收益区间调度的全局最优解。课程样例、随机穷举交叉验证和 100000 任务压力测试均通过。"
                "实验同时说明，最早结束贪心只适合最大化任务数量，不能直接用于最大化总收益。",
                body,
            ),
            P("八 成员贡献", style_map["h1"]),
        ]
    )
    contribution = [
        ["成员", "姓名与学号", "主要贡献"],
        ["组员 1", "待填写", "算法设计、核心实现"],
        ["组员 2", "待填写", "测试、结果校验"],
        ["组员 3", "待填写", "实验、数据整理"],
        ["组员 4", "待填写", "报告撰写、演示材料"],
        ["组员 5", "待填写", "复现验证、答辩准备"],
    ]
    story.append(
        KeepTogether(
            [
                P("表 3&nbsp;&nbsp;小组成员及贡献", style_map["caption"]),
                table(contribution, [0.75, 1.55, 2.84], style_map, {0}),
            ]
        )
    )
    return story


def build(output_path: Path = OUTPUT_PATH) -> None:
    register_fonts()
    style_map = styles()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    document = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        rightMargin=0.88 * inch,
        leftMargin=0.88 * inch,
        topMargin=0.74 * inch,
        bottomMargin=0.72 * inch,
        title="带收益的任务调度课程大作业报告",
        author="课程大作业小组",
        subject="加权区间调度的动态规划实现与实验",
    )
    document.build(
        build_story(style_map),
        onFirstPage=add_page_number,
        onLaterPages=add_page_number,
    )


if __name__ == "__main__":
    build()
