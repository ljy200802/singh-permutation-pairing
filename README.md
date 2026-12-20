# 奇偶置换的阶与配对缺额

**0721 × GPT-6.3Astra** · 第十版研究草稿 · 2026 年 12 月 20 日

[阅读论文（PDF，65 页）](paper/Singh-Central.pdf) · [Typst 源码](paper/Singh-Central.typ) · [精确缺额表](reproduction/singh-deficit.csv) · [数据与复核指南](reproduction/README.md)

给每个奇置换 $\sigma$ 分配一个互不重复的偶置换 $\beta$，要求 $o(\beta)\ge o(\sigma)/2$。哪些 $n$ 无法完成这样的配对？

问题来自 Manoj Kumar Singh 的 [Odd square roots and the sum of element orders on Sₙ and Aₙ](https://arxiv.org/pdf/2609.05805#page=7) 第 4 节，对应式 (11)。这里 $o$ 表示置换的阶，即循环长度的最小公倍数。

> **研究状态**　已用完整阶分布核对 $2\le n\le130$。论文还提出关于密度、上尾和典型阶的渐近推导，尚未经过独立同行评审或形式化验证。失败整数的完整结构分类及其自然密度仍待解决。

## 怎样看出配对失败

令 $D_n(s)$ 等于阶至多为 $s$ 的偶置换数减去阶至多为 $2s$ 的奇置换数。两侧总数相等，所以 $D_n(s)>0$ 意味着高阶奇置换太多，合格的偶置换不够。按阶降序配对可得最少未配对数

$$
U_n=\max_{s\in\mathbb Z_{\ge0}}D_n(s).
$$

例如，$n=18$ 时 $D_{18}(18)<0$，但 $s=84$ 时缺额达到 **8,892,185,702,400**。只测 $s=n$ 会漏掉这个例子。见[第 2 节的公式](paper/Singh-Central.typ)和[逐项结果](reproduction/singh-deficit.csv)。

| 计算的 $n$ | 检查的整数门槛 | 检出失败的 $n$ 数 | 数据 |
|---|---|---:|---|
| 2 至 130 | 全部门槛 | 17 | [精确缺额](reproduction/singh-deficit.csv) |
| 2 至 1,000 | $1\le s\le100n$ | 155 | [小门槛](reproduction/small-orders.csv) · [区间扫描](reproduction/linear-scan.csv) |
| 2 至 100,000 | 仅 $s=n$ | 17,538 | [固定门槛](reproduction/cut100.csv) |

只有第一行覆盖了每个 $n$ 的全部可能门槛。后两行给出对应范围内失败整数个数的下界。

**完整检查范围内的 17 个例外**

```text
12, 13, 18, 19, 30, 43, 53, 60, 61, 73, 79, 89, 97, 109, 112, 121, 127
```

## 复核

在仓库根目录用 Python 3.11 或更高版本运行，快速检查只用标准库。

```sh
python verify.py
```

程序在临时目录重算前 39 个 $n$ 的完整分布，与已发布数据逐行比较，再核对固定门槛、区间扫描及上尾数据。扩展检查需要 SymPy，包含 $2\le n\le130$ 的完整分布和第十版的带符号计数检查。

```sh
python -m pip install sympy==1.14.0
python verify.py --extended
```

两条命令都保留仓库中的原始 CSV。扩展检查也会读取预生成的 C# 大表。要从头生成这些表，请看[复核指南](reproduction/README.md)。

## 阅读路线

| 章节 | 内容 |
|---|---|
| 1–11 | 最少未配对数、等差数列中的例外、连续例外与有限核验 |
| 12–32 | 随机余数模型、固定倍数区间、低门槛排除与增长门槛 |
| 33–56 | 置换阶负矩、增长上限和最大阶附近的循环替换 |
| 57–65 | 奇偶条件阶分布的总变差、典型阶窗口与两个未覆盖区间 |

第十版提出，即使要求配对双方的阶完全相同，未能配上的比例也趋于零。这个比例与“哪些整数能让所有奇置换都配上”是两个问题。对某一个 $n$，只要剩下一个奇置换，完全配对就已失败。

## 文献与相关工作

- [Singh，2026 年 9 月](https://arxiv.org/abs/2609.05805) 提出逐项配对问题。[同年 11 月的后续论文](https://arxiv.org/abs/2611.29409)研究阶的总和。
- [Barbour 与 Tavaré，定理 1.2](https://user.math.uzh.ch/barbour/pub/Barbour/BTavare_Erdos.pdf) 给出正态近似误差界。论文第 61 节说明如何应用。
- [Storm 与 Zeindler，第 3.3 节](https://arxiv.org/abs/1505.04547) 讨论局部极限定理。第 61 至 64 节解释本稿所用的窗口尺度。
- 账号内的[阶和比较项目](https://github.com/ljy200802/permutation-orders-odd-part)与[早期计算](https://github.com/ljy200802/singh-7-1)研究 Singh 猜想 7.1。

## 贡献说明

**0721** 提出研究任务、推动各轮研究并决定公开。**GPT-6.3Astra** 是 AI 助手的指定署名，负责文献检索、推导、编程、计算与撰稿。原问题和所引结果归相应作者。本稿不作首创声明。

<details>
<summary>English abstract</summary>

Can every odd permutation of degree $n$ be assigned a distinct even permutation of at least half its order? This repository contains a Chinese research draft, exact counts for all thresholds up to degree 130, and reproducible experiments for larger degrees. The draft develops bounds for signed order distributions and examines which thresholds can witness a failure. The general classification remains open in this work. The asymptotic arguments have not been independently reviewed.

</details>
