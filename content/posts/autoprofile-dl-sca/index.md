---
title: 文献阅读笔记-AutoProfile Automated Profiling in Deep Learning-Based Side-Channel Analysis
subtitle:
date: 2026-05-22T12:40:00+08:00
slug: autoprofile-dl-sca
draft: false
description: 
keywords: side-channel-analysis, Bayesian-optimization, deep-learning, profiling-attack
license: CC 4.0
comment: false
weight: 0
tags:
  - 基于深度学习的侧信道分析
  - 贝叶斯优化
categories:
  - 笔记
math: true
password:
---

<!--more-->

## 论文信息

| **标题** | AutoProfile: Automated Profiling in Deep Learning-Based Side-Channel Analysis |
| :------- | ------------------------------------------------------------ |
| **作者** | Yimeng Chen, Bo Wang, Changshan Su, Ao Li, Gen Li, Yuxing Tang (Phytium Technology), An Wang (Beijing Institute of Technology) |
| **期刊** | Neural Networks, Vol. 193, 2026                              |
| **DOI**  | 10.1016/j.neunet.2025.108009                                 |

## 1. 研究背景与动机

侧信道分析 (SCA) 利用密码设备在处理敏感数据时无意泄露的物理信息（功耗、电磁辐射、执行时间等）来提取密钥，是一种强大的攻击手段。相比于直接攻击密码算法本身的数学弱点，SCA 针对的是实现层面的缺陷，适用范围更广。

近年来，深度学习 (DL) 在 SCA 领域的应用取得了显著进展，尤其在攻击带有掩码 (masking)、随机延迟 (random delay) 等防护措施的目标时表现突出。然而，**核心挑战在于：不同密码系统的侧信道测量信号模式差异巨大**（受平台、算法、实现细节、采集设备等因素影响），需要针对每种场景定制网络架构。手工调参工作量极大，且随着防护措施增强，需要更大容量的网络来检测微弱泄露信号，这进一步加重了安全评估者的调参负担。

现有的超参数搜索方法各有局限：

- **网格搜索 / 随机搜索**：仅适用于小规模网络和少量超参数
- **贝叶斯优化 (BO)**、**强化学习**、**进化算法**：搜索效率更高，但耗时过长（数天），或每轮迭代需训练大量子模型（如 ASCAD 上恢复一个子密钥需 256 个子模型，单轮搜索超 4 小时）

---

## 2. 本文方法

AutoProfile 提出了一种**专为 SCA 定制的贝叶斯优化框架**，核心创新在于定制了 BO 的两个组件：

### 2.1 建模策略— 基于 TPE 的改造

传统的贝叶斯优化方法（Bayesian optimization， BO）直接建模 $p(y|\mathbf{x})$（给定超参数的目标值分布），AutoProfile 改为建模 $p(\mathbf{x}|y)$ 和 $p(y)$，采用 Tree-structured Parzen Estimator (TPE) 思路：

$$
p(\mathbf{x}|y, \mathcal{D}) := 
\begin{cases}
p(\mathbf{x}|\mathcal{D}^{(l)}) & (y \leq y^*) \\
p(\mathbf{x}|\mathcal{D}^{(g)}) & (y > y^*)
\end{cases}
$$

- $\mathcal{D}^{(l)}$：目标函数值 $\leq y^*$ 的"好"观察组
- $\mathcal{D}^{(g)}$：目标函数值 $> y^*$ 的"差"观察组

**关键优势**：TPE 选择代表 top-quantile 的 $y^*$，优先聚焦于**历史表现优异的子区域**（exploitation 导向），而非像传统 BO 那样使用激进的阈值，这使 AutoProfile 能在更少迭代中找到有效配置。

### 2.2 训练目标

AutoProfile 使用**验证集上的平均交叉熵损失**作为训练目标。理由：交叉熵损失与 Perceived Information (PI) 直接关联，而 PI 是泄露信号与目标密钥之间互信息的下界，因此交叉熵损失能有效量化神经网络从 profiling traces 中提取泄露的能力。

### 2.3 双阈值方法 (Dual-Threshold Method)

确定分割阈值 $y^*$ 是 TPE 建模的关键。AutoProfile 合并两种阈值：

$$
y^* := \min(y_\gamma, y_f)
$$

- **分位数阈值** $y_\gamma$：取 $\gamma$-分位数，$\gamma \in (0,1]$，$y_\gamma = y_{\lfloor \gamma N \rfloor}$
- **固定阈值** $y_f := y_g - \alpha$：其中 $y_g$ 是随机猜测密钥时的交叉熵（均匀分布输出），$\alpha$ 为小常数

**作用**：分位数阈值将搜索聚焦于最有希望的局部区域；固定阈值排除那些不提供有效密钥信息的差配置。这对攻击带有强防护的密码实现尤为重要——只有更严格的子空间才可能产生有效攻击。

### 2.4 Expected Improvement function

AutoProfile 将传统 EI 函数适配到 TPE 建模框架下。推导得到 EI 与 $\frac{p(\mathbf{x}|\mathcal{D}^{(l)})}{p(\mathbf{x}|\mathcal{D}^{(g)})}$ 成正比——即选择在"好"组中概率高、在"差"组中概率低的参数点。

每次迭代的时间复杂度为 $\mathcal{O}(|\mathcal{D}|)$，与观察记录数和变量数线性关系。

> **注意**：AutoProfile 不保证在有限迭代内找到全局最优，但其目标是在给定 trace 预算内攻破目标设备。

---

## 3. 网络架构与搜索空间

### 3.1 网络架构

采用 **CNN + MLP** 级联结构（参考 VGG/ResNet 风格）：

- **CNN 部分**：提取侧信道信号的泄露特征（卷积 → 激活 → BN → 池化）
- **MLP 部分**：将特征映射到目标中间值（MLP → 激活 → Dropout，最后一层除外）

<center><img src="image-20260522204818065.png" alt="image-20260522204818065" style="zoom:50%;" /></center>

使用 Kaiming 初始化（卷积层）和截断正态分布初始化（MLP 层），Adam 优化器 + One Cycle 学习率调度。

### 3.2 搜索空间（约 9000 亿种组合）

| 参数 | 搜索范围 |
|------|----------|
| 卷积核大小 | $3 + 9i, i \in \{0,1,\dots,16\}$ |
| 起始通道数 | $2^i, i \in \{0,\dots,6\}$ |
| CNN 深度 | $\{1,2,\dots,9\}$ |
| 池化核大小 | $3 + 9i, i \in \{0,1,\dots,16\}$ |
| 池化步长 | $\{1,2,3,4\}$ |
| MLP 深度 | $\{1,2,3,4,5\}$ |
| MLP 宽度 | $2^i, i \in \{3,\dots,8\}$ |
| Dropout 率 | $[0.0, 0.4]$ |
| 激活函数 | {selu, relu, elu, leaky_relu, swish} |
| 训练轮数 | $\{10,20,\dots,200\}$ |
| 学习率 | $(0, 0.01]$ |

对比 SOTA 方法 Wu et al. (2022) 约 500 万搜索空间，AutoProfile 扩展了约 1800 倍。

---

## 4. 实验评估

### 4.1 数据集

| 数据集 | 平台 | 防护措施 |
|--------|------|----------|
| **ASCADf / ASCADr** | 8-bit AVR 微控制器 | Boolean 掩码 AES-128 + 去同步 (0/50/100 偏移) |
| **AES_HD** | Xilinx Virtex-5 FPGA | 无防护 AES-128 硬件实现 |
| **CHES CTF 2018** | 32-bit STM 微控制器 | 掩码 AES-128 |

共 8 种实验设置（ASCAD: 2 密钥模式 × 3 同步水平 + AES_HD + CHES CTF 2018）。

### 4.2 评估指标

- **$T_{ge0}$**：使 Guessing Entropy 降至 0 所需的最少 traces 数量（100 次独立攻击模拟取平均），越小越好。

### 4.3 与 SOTA 方法对比

AutoProfile 在所有 8 个数据集上均优于 6 个 SOTA 方法，**平均性能提升 78.4%**。

| 方法/数据集 | ASCADf_n0 | ASCADf_n50 | ASCADf_n100 | ASCADr_n0 | ASCADr_n50 | ASCADr_n100 | AES_HD | CHES CTF |
|---|---|---|---|---|---|---|---|---|
| Benadjila et al. (2020) | 703 | 920 | 974 | 322 | >5000 | >5000 | – | – |
| Wouters et al. (2020) | 150 | 210 | 240 | – | – | – | 558 | – |
| Acharya et al. (2022) | 130 | 310 | 470 | 120 | 880 | 960 | >3000 | – |
| Gupta et al. (2023) | 128 | 510 | 482 | 2930 | 1554 | 2914 | 1464 | >1000 |
| Wu et al. (2022) | 158 | – | – | >5000 | – | 1500 | – | 1400 |
| Eng et al. (2024) | 201 | 1311 | – | 1568 | – | – | 1030 | 82 |
| **AutoProfile** | **47** | **68** | **103** | **46** | **36** | **67** | **335** | **257** |

**对强防护目标效果最显著**：ASCADr_n50/n100（掩码 + 去同步 + 密钥变化）从 SOTA 需要数千条 traces 降至仅需数十条。例如 ASCADr_n50：SOTA >5000 → AutoProfile 36 条。

### 4.4 搜索策略消融实验

固定其他实验因素，仅改变搜索策略，对比 Random Search (RS)、Naive BO、AutoProfile：

- AutoProfile 在几乎所有数据集和迭代次数下均优于 RS 和 Naive BO
- RS 表现意外地好于 Naive BO——作者推测因为搜索空间中有大面积区域对应较好的目标函数值，而 Naive BO 在高维空间中的 GP 建模准确性受限
- AutoProfile 在仅 20 轮迭代内就能在所有数据集上攻破目标

<center><img src="./img/image-20260522205424618.png" alt="image-20260522205424618" style="zoom:50%;" /></center>

### 4.5 效率评估

**训练目标效率**：AutoProfile 的验证损失分布始终低于 RS 和 Naive BO，最优验证损失（蓝色星标）始终最优。

> ![image-20260522205602399](./img/image-20260522205602399.png)

**攻击结果效率**：随 profiling 时间推移，AutoProfile 的 $T_{ge0}$ 下降最快。特别在 ASCADr_n50 上，Naive BO 在 700 分钟后仍无法找到有效配置，AutoProfile 在 50 分钟内即成功。

![image-20260522205627321](./img/image-20260522205627321.png)

**计算开销**（Table 5）：BO 特有步骤（更新后验、选择参数、更新数据集）每次迭代仅为 0.0028 秒，相对于模型训练评估的 68-83 秒可忽略不计。

<img src="./img/image-20260522205659816.png" alt="image-20260522205659816" style="zoom:50%;" />

---

## 5.总结

本文提出了一种自动化超参数搜索的框架，主要贡献如下：

1. **AutoProfile 框架**：首个专为 SCA 定制的 BO 框架，支持在超大搜索空间（9000 亿+）中自动高效搜索网络配置
2. **TPE 建模策略 + 双阈值**：将 BO 的 exploration-exploitation 平衡重新调校，优先聚焦历史 top-quantile 区域，适合 SCA 场景
3. **显著性能提升**：平均性能提升 78.4%，对强防护目标效果最为突出（从数千 traces → 数十 traces）
4. **极低计算开销**：BO 特有步骤开销可忽略不计，搜索效率远高于 SOTA

---

---

## 思考（结合了ai）

1. **TPE 策略的合理性**：论文将 TPE 的 exploitation 偏向解释为"适合 SCA"——因为密码泄露信号通常集中在特定参数子区域，而非均匀分布。这一直觉合理，但缺乏理论证明。

2. **双阈值的工程价值**：固定阈值 $y_f$ 的设计简洁有效，确保"不比随机猜更差"的配置不被纳入好组，在强防护场景下尤为重要。这是典型的领域知识注入 (domain knowledge injection) 到通用优化框架中的范例。

3. **与 AutoML 的对比空间**：论文未深入讨论与通用 NAS 方法（如 ENAS、DARTS、ProxylessNAS）的对比。虽然这些方法面向计算机视觉，但其效率-效果权衡值得在 SCA 场景中进一步探索。

4. **实用化问题**：每轮迭代需完整训练一个网络（约 70-80 秒 GPU 时间），100 轮约 2 小时。对于安全评估场景可能可接受，但若进一步扩展到更大的模型、搜索空间或更多数据集，early stopping 和多保真度优化可能是必要的扩展方向。