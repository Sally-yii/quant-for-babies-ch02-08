# 代码与复现入口

[仓库首页](../README.md) · [番外全部源码](../extras/README.md) · [运行结果](../notebooks/README.md)

| 文件 | 用途 |
|---|---|
| [reproduce_ch01.py](reproduce_ch01.py) | 第一章原始 Python 代码和 MA5 片段复现 |
| [verify_ch01.py](verify_ch01.py) | 第一章源代码覆盖、数值与行情快照核验 |
| [reproduce.py](reproduce.py) | 主线第 2—8 章完整复现；支持 `--chapter 4` |
| [reproduce_extras.py](reproduce_extras.py) | 番外第 1—2 讲；保留逐段 Python/SQL 输出 |
| [reproduce_extra_labs.py](reproduce_extra_labs.py) | 番外第 3—5 讲原版实验和绘图；支持 `--lecture 3` |
| [exercises.py](exercises.py) | 主线补充实操 |
| [verify.py](verify.py) | 主线结果核验 |
| [verify_extras.py](verify_extras.py) | 番外第 1—2 讲结果核验 |
| [verify_extra_labs.py](verify_extra_labs.py) | 番外全部源码完整性、第 3—5 讲结果和目录链接核验 |
| [verify_formula_markdown.py](verify_formula_markdown.py) | 核对公式说明位于代码块前，且原有输出保持一致 |
| [extra01_formulas.py](extra01_formulas.py) | 第一讲补充公式演示 |
| [extra02_examples.py](extra02_examples.py) | 第二讲完整课件示例导出 |

`ch01_original.py` 至 `ch08_original.py` 保存各章代码；公式与知识点说明放在 Notebook 对应代码块前的 Markdown 单元中。番外原版实验、绘图和逐段代码放在 `extras/lecture-01/` 至 `lecture-05/`；本目录的四个 `build_lecture*_standalone.py` 用于将代码和资源重新内置到课件 HTML。
