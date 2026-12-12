# 带收益的任务调度工具

仓库地址：https://github.com/cosinnn/advanced-algorithms-project02

本项目实现课程大作业参考题 02。输入一组带开始时间、结束时间和收益的任务，选择互不冲突的任务，使总收益最大。两个任务兼容的条件为前一个任务的 `end <=` 后一个任务的 `start`。

## 运行环境

- Python 3.10 或更高版本
- 核心程序仅使用 Python 标准库，无需安装第三方依赖

## 数据说明

本仓库只保留参考题 02 使用的 `student_data/02_scheduling/` 数据；课程数据包中的其他题目数据未上传。实验结果使用的 5 组数据都在该目录下，报告生成不依赖其他题目数据。

## 快速运行

在项目根目录执行：

```bash
python main.py schedule --tasks examples/tasks.tsv --out results/example_result.tsv
```

输出示例：

```text
max_value=11 selected_count=3 method=dp
```

`results/example_result.tsv` 的内容为：

```text
max_value	selected_count	selected_ids
11	3	T1,T2,T4
```

处理课程数据：

```bash
python main.py schedule --tasks student_data/02_scheduling/medium_1k/tasks.tsv --out results/medium_1k_result.tsv
python main.py schedule --tasks student_data/02_scheduling/large_10k/tasks.tsv --out results/large_10k_result.tsv
python main.py schedule --tasks student_data/02_scheduling/stress_100k/tasks.tsv --out results/stress_100k_result.tsv
```

输入格式为制表符分隔的 `tasks.tsv`：

```text
task_id	start	end	value
T0000001	1820	1855	61
```

`task_id` 是非空且唯一的字符串，`start`、`end`、`value` 为整数，满足 `0 <= start < end`、`value > 0`。

输出文件有一行表头和一行数据，各列用制表符分隔。表头如下：

```text
max_value	selected_count	selected_ids
```

`selected_ids` 按任务开始时间排列，多个 ID 用英文逗号分隔。程序在输出前会检查所选任务是否存在、是否重复、区间是否冲突，以及收益总和是否与报告值一致。

## 算法

默认方法按结束时间排序，然后使用动态规划：

- `dp[i]` 表示只考虑前 `i` 个任务时的最大收益。
- 对排序后的第 `i` 个任务（从 1 开始），用 `bisect_right` 在前 `i - 1` 个结束时间中找出不晚于当前开始时间的任务数，保存为 `P[i]`。
- `dp[0] = 0`，转移为 `dp[i] = max(dp[i - 1], value[i] + dp[P[i]])`。
- 从 `i = n` 开始，若 `dp[i] > dp[i - 1]`，选中任务并跳到 `P[i]`；否则跳到 `i - 1`。最后反转选中序列。

排序和 `n` 次二分查找合计 `O(n log n)`。回溯直接查表，每一步下标严格减小，最多 `n` 步，耗时 `O(n)`。总时间为 `O(n log n)`，包括兼容前缀数组在内的额外空间为 `O(n)`。

为验证核心实现，程序还提供三种参照方法：

```bash
python main.py schedule --tasks examples/tasks.tsv --out results/quadratic.tsv --method dp-quadratic
python main.py schedule --tasks examples/tasks.tsv --out results/exhaustive.tsv --method exhaustive
python main.py schedule --tasks examples/tasks.tsv --out results/greedy.tsv --method greedy
```

其中 `dp-quadratic` 和 `exhaustive` 只适合小规模实例，用于测试；`greedy` 按最早结束时间选择任务，不保证总收益最大。

## 测试

```bash
python -m unittest discover -s tests -v
```

测试覆盖课程样例、相邻区间、空输入、非法任务、输出格式，以及 150 个随机小实例上与二次时间动态规划和穷举法的最优值交叉验证。`student_data/02_scheduling/greedy_counterexample.tsv` 中，最早结束贪心得分为 3，动态规划最优值为 11，说明本例不能直接用最大化任务数的贪心规则代替收益动态规划。

## 复现实验

```bash
python scripts/run_experiments.py
```

脚本会运行 `medium_1k`、`large_10k`、`stress_100k`、`dense_10k` 和 `sparse_10k`，在 `results/` 下生成各实例的结果文件与汇总表 `experiments.tsv`。汇总表记录任务数、最优收益、选中任务数、求解时间中位数和 `tracemalloc` 峰值内存。计时只统计求解阶段，不包含读取 TSV 文件的时间；时间测量和内存测量分开执行，避免内存追踪开销放大运行时间。

数据只提供输入，不提供标准答案。本项目的正确性依据包括合法解校验、点对点小样例、随机穷举交叉验证，以及同一最优值在 `O(n^2)` 参照动态规划上的验证。

## 报告

项目根目录提供 PDF 报告和可编辑的 DOCX 报告。修订版包含兼容前缀数组和线性回溯的实现说明：

```text
带收益的任务调度_课程大作业报告_修订版.pdf
带收益的任务调度_课程大作业报告_修订版.docx
```

以下命令按模板生成报告，会覆盖不带“_修订版”后缀的同名文件。请先备份或在项目副本中运行，生成后核对成员信息：

```bash
python -m pip install -r requirements-dev.txt
python scripts/build_report.py
python scripts/build_report_pdf.py
```
