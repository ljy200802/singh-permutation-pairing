# 数据与复核指南

[返回项目首页](../README.md) · [阅读第十版论文](../paper/Singh-Central.pdf)

建议先在仓库根目录运行 `python verify.py`。需要重算更多表时可运行 `python verify.py --extended`。这两个入口都会在临时目录运行程序，结束后自动清理临时副本。请使用 Python 3.11 以上版本并保持断言开启。

## 数据索引

表格中的大整数应按文本或任意精度整数读取。用电子表格直接打开可能丢失有效位数。完整阶分布递推函数 `distributions` 返回的奇置换字典以**阶的一半**为键，偶置换字典以实际阶为键。

| 文件 | 数据行 | 含义与对应章节 |
|---|---:|---|
| [singh-deficit.csv](singh-deficit.csv) | 129 | 第 2、10 节。最小缺额、首次达到最大值的整数门槛和 $s=n$ 时的计数差 |
| [fixed-cut.csv](fixed-cut.csv) | 19,999 | 第 11 节。固定门槛 $s=n$ 的早期计算 |
| [cut100.csv](cut100.csv) | 99,999 | 第 19 节。固定门槛扩展至十万，与早期表逐行核对 |
| [bands.csv](bands.csv) | 129 | 第 19 节。完整分布在五个倍数区间上的精确最大值 |
| [small-orders.csv](small-orders.csv) | 998 | 第 22 节。$3\le n\le1000$ 的小门槛最大差及单步差 |
| [linear-scan.csv](linear-scan.csv) | 6,993 | 第 32 节。每个 $n$ 七个倍数上限，含首个确定正差和最大差上下界 |
| [upper-tail.csv](upper-tail.csv) | 129 | 第 38 节。最大阶附近一个指定门槛的奇偶上尾计数 |
| [high-switch.csv](high-switch.csv) | 6,400 | 第 38 节。循环替换的长度、阶及概率比 |
| [moment-switch.csv](moment-switch.csv) | 1,245 | 第 48 节。负矩恒等式及对边界位置取最小值后的扰动余量 |
| [upper-grid.csv](upper-grid.csv) | 120 | 第 56 节。五种局部替换。最后两列是展示用小数 |
| [central-tv.csv](central-tv.csv) | 129 | 第 65 节。第三列除以第二列给出总变差，第四列除以第二列给出未配对比例 |

在固定门槛表里，$D_n(n)/n!$ 落在以 `center / scale` 为中心、`radius / scale` 为半径的区间内。论文的 $\Delta_n$ 还要再乘 $n$。区间扫描表中，`first_positive_s` 为零表示未找到严格正的下界。跨零区间另外用完整分布核对。具体做法见 `verify_scan.py`。

## 从头生成数据

以下命令在本目录运行。直接执行生成程序会改写同名 CSV，建议在独立副本中操作。自动扩展检查会逐行比较七个重算表，包括完整缺额、分段最大值、上尾、两种循环替换、负矩与总变差表。它不会重新运行 C# 程序或生成千阶小门槛表。

### 完整阶分布

```sh
python audit_singh.py 130 60
python verify_bands.py
python top_cut.py
python check_central.py
```

第一个参数为完整分布的上限，第二个参数为用整除计数和反演独立核对的上限。至 8 还会直接遍历排列。第一个程序应输出 17 个例外，其中固定门槛检出 8 个。

### 固定门槛与线性区间

使用带 C# 编译器的 Windows 开发者 PowerShell。保留溢出检查选项，十万阶的计算耗时较长。三个程序分别编译。

```powershell
csc /checked+ /optimize+ FixedCut.cs
.\FixedCut.exe 20000 fixed-cut.csv
csc /checked+ /optimize+ FixedCut100.cs
.\FixedCut100.exe 100000 cut100.csv
csc /checked+ /optimize+ LinearScan.cs
.\LinearScan.exe
python verify_triple.py
python verify100.py
python verify_scan.py
```

### 其余有限核验

```sh
python small_orders.py 1000
python check_small.py
python verify_candidates.py
python check_switch.py
python verify_upper.py
python check_moment.py
python -m pip install sympy==1.14.0
python check_grid.py
```

其中只有 `check_grid.py` 依赖 SymPy。局部循环替换程序验证具体样例中的代数条件。由这些样例不能推断渐近不等式从某个指定整数开始成立。

## 编译论文

在仓库根目录运行以下命令。发布稿使用 Python 的 `typst` 包 0.15.2。排版使用 Libertinus Serif、Noto Serif SC 和 Noto Sans SC，中文候选字体还包括 SimSun。字体环境不同可能改变分页。

```sh
python -m pip install typst==0.15.2
python -c "import typst; typst.compile('paper/Singh-Central.typ', output='paper/Singh-Central.pdf')"
```
