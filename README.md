# 24 点游戏求解结果集（四则运算版 / 含乘方版）

本仓库收录 1~13（对应扑克牌点数）全部四数组合的 24 点求解结果，包含可解组合的全部本质算式与小学脱式（递等式）分步计算。仓库**同时保留两个独立版本**，互不覆盖：

| 版本 | 运算范围 | 目录位置 |
| --- | --- | --- |
| **版本一：四则运算版** | 仅加、减、乘、除 | 仓库根目录 `pdf/`、`src/`、`data/`、`scripts/` |
| **版本二：含乘方版** | 四则 + 乘方 \(a^b\) | `pow/`（剔除平凡幂）、`pow-keep/`（保留平凡幂） |

> 两个版本的原始数据、手册 PDF、LaTeX 源码与脚本均完整保留在各自目录下。

## 总览统计（三口径对照）

| 项目 | 版本一 · 四则 | 版本二 · 乘方（剔平凡幂 `pow/`） | 版本二 · 乘方（保留平凡幂 `pow-keep/`） |
| --- | ---: | ---: | ---: |
| 不重复四元组合总数 | 1820 | 1820 | 1820 |
| 可解组合 | 1362 | 1390 | 1414 |
| 无解组合 | 458 | 430 | 406 |
| 本质算式条数 | 4458 | 14494 | 16624 |

---

## 版本一：四则运算版（仓库根目录）

### 规则

- 四个数字取值范围为 `1 ~ 13`，可重复出现，不计顺序。
- 仅使用加、减、乘、除四则运算，每个数字恰好使用一次，可任意添加括号，除数不为零。
- 允许出现分数中间值；所有中间结果按精确有理数（约分分数）计算，不使用浮点近似。
- 目标结果为 `24`。

### 统计

| 项目 | 数量 |
| --- | ---: |
| 不重复四元组合总数 | 1820 |
| 可解组合 | 1362 |
| 无解组合 | 458 |
| 全部本质算式条数 | 4458 |

> 本质解口径：交换律左右对称、结合律括号位置等视为同一算式；`×1`、`÷1` 等簿记变形按数据源口径保留为独立算式。

### 目录结构

```
.（根目录，四则版）
├── pdf/
│   └── 24point_deq.pdf        # 双栏脱式版全解手册（编译产物）
├── src/
│   └── 24point_deq.tex        # ctexbook LaTeX 源码
├── data/
│   ├── all_data.json          # 全部组合元数据与官方全解算式
│   └── all_deq.json           # 脱式递等行数据（由算式解析生成）
└── scripts/
    ├── solve24.py             # 本地穷举引擎（表达式树 + 精确有理数求值）
    ├── deq.py                 # 算式解析与脱式递等行生成
    ├── build_deq.py           # 批量生成脱式数据
    ├── generate_deq_tex.py     # 由数据生成 LaTeX 源码
    ├── fetch_all.py           # 从公开解接口断点续拉全解
    └── merge_all.py           # 合并元数据与全解并校验解数一致性
```

### 复现方法

```bash
python scripts/fetch_all.py      # 可选，data/ 内已附结果
python scripts/merge_all.py
python scripts/build_deq.py
python scripts/generate_deq_tex.py
xelatex 24point_deq.tex && xelatex 24point_deq.tex
```

### 数据来源与复核

- 算式与解数基准来自 24Point 公开解数据集（精确有理数求解引擎）。
- 全部可解组合另经本地 Python 穷举引擎独立复核，均可得到 24；4458 条算式末步结果均为 24。

---

## 版本二：含乘方版（`pow/` 与 `pow-keep/`）

在四则运算基础上新增乘方 \(a^b\)，按是否保留平凡幂分为两个口径。

### 扩展规则

- 运算为加、减、乘、除与乘方 \(a^b\)，每个数字恰用一次，可加括号，除数不为零。
- 乘方指数须为正整数（可为子表达式算出的正整数）；不允许分数、负、零指数。
- 中间结果按精确有理数计算，绝对值超过 \(100000\) 的分支不予保留。
- 两口径差异：`pow/` **剔除**平凡幂 \(1^n\)、\(a^1\)；`pow-keep/` **保留**这类等价于乘 \(1\) 的簿记写法。

> 算式条数按本地穷举口径统计（仅做交换律/结合律对称去重，未消除 `×1`/`÷1` 簿记及部分等价变体），故偏多；乘方无官方对照数据集。
>
> 乘方相对四则净新增：剔除平凡幂口径为 **28 组**原本无解、靠真实幂构造算出的组合；保留平凡幂口径为 **52 组**，其中多出的 24 组仅由 \(1^n\)、\(a^1\) 平凡幂构成，并无真实幂构造，本质是 `×1`/`÷1` 簿记变形。

### `pow/` 目录结构（剔除平凡幂）

```
pow/
├── pdf/
│   └── 24point_pow.pdf          # 双栏脱式版乘方全解手册
├── src/
│   └── 24point_pow.tex          # ctexbook LaTeX 源码
├── data/
│   └── all_deq_pow.json         # 乘方版脱式递等行数据
└── scripts/
    ├── solve24_pow.py           # 含乘方穷举引擎（KEEP_TRIVIAL 开关）
    ├── ast_deq.py               # 表达式树 → 脱式递等行
    ├── build_pow.py             # 批量生成乘方脱式数据（剔平凡幂）
    ├── generate_pow_tex.py      # 由数据生成乘方版 LaTeX 源码
    └── diff_pow.py              # 四则 / 乘方可解集合对比
```

### `pow-keep/` 目录结构（保留平凡幂）

```
pow-keep/
├── pdf/
│   └── 24point_pow_keep.pdf      # 双栏脱式版（保留平凡幂）全解手册
├── src/
│   └── 24point_pow_keep.tex      # ctexbook LaTeX 源码
├── data/
│   └── all_deq_pow_keep.json     # 保留平凡幂口径脱式递等行数据
└── scripts/
    ├── solve24_pow.py             # 含乘方穷举引擎（KEEP_TRIVIAL 开关）
    ├── ast_deq.py               # 表达式树 → 脱式递等行
    ├── build_pow_keep.py         # 批量生成保留平凡幂脱式数据
    └── generate_pow_keep.py       # 由数据生成保留平凡幂 LaTeX 源码
```

### 复现方法

```bash
# 剔除平凡幂口径
python pow/scripts/build_pow.py
python pow/scripts/generate_pow_tex.py
xelatex 24point_pow.tex && xelatex 24point_pow.tex

# 保留平凡幂口径
python pow-keep/scripts/build_pow_keep.py
python pow-keep/scripts/generate_pow_keep.py
xelatex 24point_pow_keep.tex && xelatex 24point_pow_keep.tex
```

---

## 说明

- 仓库内 PDF 为编译好的全解手册；TeX 源码可自行修改排版后重新编译。
- 本项目仅用于数学练习与算法研究。
