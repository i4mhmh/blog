---
title: 文献阅读笔记- An Efficient Ensemble Framework to Assist Profiled Side-Channel Analysis by Machine Learning
subtitle:
date: 2026-05-25T23:13:00+08:00
slug: ensemble-framework-sca
draft: false
description: 
keywords: side-channel-analysis, ensemble-learning, autoencoder, elite-voting, profiled-attack
license: CC 4.0
comment: false
weight: 0
tags:
  - 基于机器学习的侧信道分析
  - 集成学习
categories:
  - 笔记
math: true
password:
---

<!--more-->

## 论文信息

| **标题** | An Efficient Ensemble Framework to Assist Profiled Side-Channel Analysis by Machine Learning |
| :------- | ------------------------------------------------------------ |
| **作者** | Yaoling Ding, Yuwei Zhang, An Wang, Shaofei Sun, Congming Wei, Liehuang Zhu |
| **单位** | Beijing Institute of Technology; Beijing University of Posts and Telecommunications |
| **期刊** | IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems (TCAD), Vol. 45, No. 1, January 2026 |
| **DOI**  | 10.1109/TCAD.2025.3580344 |

## 核心贡献

1. 提出一个 **集成学习框架**，结合卷积自编码器（CAE）去噪与集成学习，用于对带防护措施的密码设备进行 Profiled SCA，无需搜索最优 CNN 架构;
2. 提出新的投票方法 **Elite Voting**：选取概率排名前20%的候选密钥进行投票，利用 Pareto 原则加权，显著加速 GE 收敛;
3. 在三个数据集（ASCAD、AES-mask、Sakura-G）上验证，Elite Voting 将 ASCAD 所需攻击轨迹从 260 条降至 40 条，Sakura-G 仅需 2 条。

## 研究动机

- **超参数搜索困难**：ML-based SCA 需要大量实验寻找最优 CNN 架构（层数、卷积核大小、激活函数等），耗时且不具备跨数据集泛化性;
- **防护措施挑战**：随机延迟（random delay）、时钟抖动（clock jitter）等对策导致能量迹不对齐，传统 ML 方法难以有效恢复密钥;
- **集成学习优势**：通过组合多个具有差异性的基分类器，无需找到单一最优模型即可获得更好性能。

## 研究方法

### 整体框架

框架分两阶段：**CAE 去噪预处理** → **集成学习密钥恢复**。

<center><img src="./img/image-20260525231932937.png" alt="image-20260525231932937" style="zoom:50%;" /></center>

### 第一阶段：CAE 去噪

- 使用卷积自编码器（CAE）对带 desynchronization 的原始能量迹进行去噪;
- 训练目标：最小化 $\lVert T - (\phi \circ \varphi)T \rVert^2$，即输入（含噪迹）与输出（干净迹）之间的距离;
- 效果：显著提升 SNR，使波峰对齐（见下图）。

<center><img src="./img/image-20260525232046464.png" alt="image-20260525232046464" style="zoom:33%;" /><img src="./img/image-20260525232107183.png" alt="image-20260525232107183" style="zoom:33%;" /></center>

CAE 结构参数（Table I）：

- 编码器：多层 Conv + MaxPooling，逐步压缩至 latent space;
- 解码器：多层 Deconv + UpSampling，从 latent space 重建干净迹;
- Latent space 维度 $S_{latent} = S_{clean} \cdot \prod_i S_{pool,i} \cdot N_{filter0}$。

<img src="./img/image-20260525232249861.png" alt="image-20260525232249861" style="zoom:50%;" />

### 第二阶段：集成学习

从搜索空间（Table II，含 channels、kernel size、neurons、层数等）中**随机采样** 50 个不同架构的神经网络;使用 Bagging 方法：随机有放回地从训练集抽取子集，训练每个模型; 这里作者发现发现：**激活函数 ReLU 对性能影响最大**。含 ReLU 的 ensemble 效果远超 ELU/SeLU/Tanh;最后作者集成 50 个模型的结果。

<img src="./img/image-20260525232319825.png" alt="image-20260525232319825" style="zoom:50%;" />

### Elite Voting 方法

核心思想来自 **Pareto Principle（二八定律）**：约 80% 效果来自 20% 原因。

算法流程（Algorithm 1）：

1. 对每条攻击迹 $T_{idx}$，用所有模型计算每个候选密钥 $k_{can}$ 的对数似然得分 $score[k_{can}]$;
2. **筛选 Top 20%**：只保留得分排名前 20% 的候选密钥;
3. **投票计数**：为这些精英候选密钥各投一票 $vote[k_{can}] += 1$;
4. 按投票数排序候选密钥，记录正确密钥的排名即为 GE。

<img src="./img/image-20260525232427762.png" alt="image-20260525232427762" style="zoom:50%;" />

阈值选择实验表明（Fig. 4）：20%~30% 阈值时 GE 最小；阈值过低引入噪声模型干扰，过高则精英筛选失效。

**PS： 这里我问了丁老师，vote表示一个计数器，用于在最后决定候选密钥的rank（这里再次感谢丁老师的耐心回复）**

与传统投票对比：

| 投票方法 | 描述 |
| :------- | :--- |
| Model Averaging | 各模型概率求和，取最大均值概率 |
| Weighted Averaging | 为性能更好的模型分配更高权重 |
| Plurality Voting | 每个模型投票一个类别，取最多票数 |
| **Elite Voting (本文)** | 筛选 Top 20% 候选密钥加权投票 |

## 实验与结果

### 数据集

| 数据集 | 平台 | 防护 | 迹数量 | 每迹点数 |
| :----- | :--- | :--- | :----- | :------- |
| **ASCAD** | 8-bit AVR (软件AES) | 50样本窗口抖动 | 60,000 (50k train + 10k test) | 700 PoI |
| **Trace-AES-mask** | 32-bit STM (软件AES) | Mask + 100点人工desync | 50,000 | 1,000 PoI (1500-2500区间) |
| **Trace-Sakura-G** | Sakura-G FPGA (硬件AES) | 时钟desync (48MHz) | 20,000 (15k train + 5k test) | 600 PoI |

### ASCAD 数据集

<img src="./img/image-20260525231738645.png" alt="image-20260525231738645" style="zoom:35%;" />



<img src="./img/image-20260525231754518.png" alt="image-20260525231754518" style="zoom:35%;" />

<img src="./img/image-20260525231808161.png" alt="image-20260525231808161" style="zoom:35%;" />

- MLP / VGG16 单独使用：500 条迹内 GE 无法降至 0;
- Autoencoder + MLP/VGG16：有所改善但仍未归零;
- **本文 Ensemble Framework**：260 条迹 GE 永久为 0;

<img src="./img/image-20260525232858235.png" alt="image-20260525232858235" style="zoom:50%;" />

- 采用**Elite Voting**的方法，仅需 **~40 条迹** GE 即可将猜测熵收敛到0，相比 Model Averaging（260 条）提升约 6.5x。

### Trace-AES-mask 数据集

<img src="./img/image-20260525232945689.png" alt="image-20260525232945689" style="zoom:33%;" /><img src="./img/image-20260525233001535.png" alt="image-20260525233001535" style="zoom:33%;" /><img src="./img/image-20260525233012720.png" alt="image-20260525233012720" style="zoom:33%;" />

- MLP / VGG16 单独使用：500 条迹内无法恢复密钥;
- Autoencoder + MLP/VGG16：500 条迹内可恢复;
- Ensemble all 50 models 反而差于 Best Single Model（劣质模型拖累）;

<img src="./img/image-20260525233056990.png" alt="image-20260525233056990" style="zoom:50%;" />

- **Elite Voting 方法**：仅需 **67 条迹** GE 归零（Model Averaging 需 ~450 条），提升约 6.7x。

### Trace-Sakura-G 数据集

<img src="./img/image-20260525233116314.png" alt="image-20260525233116314" style="zoom:33%;" /><img src="./img/image-20260525233129248.png" alt="image-20260525233129248" style="zoom:33%;" /><img src="./img/image-20260525233142037.png" alt="image-20260525233142037" style="zoom:33%;" />

- MLP / VGG16 单独使用：200 条迹内无法恢复;
- Autoencoder + MLP/VGG16：200 条内可恢复;
- **Ensemble Framework**：仅需 **21 条迹** GE 归零;
- **Elite Voting**：仅需 **4 条迹**（Model Averaging 需 ~10 条），最终优化至 **2 条迹**恢复密钥。

### 与 Perin et al. (CHES 2020) 对比

![image-20260525231657754](./img/image-20260525231657754.png)

| 数据集 | 本文方法 | Perin et al. [31] |
| :----- | :------ | :---------------- |
| ASCAD | ~20 traces 恢复 | ~60 traces 恢复 |
| AES-mask | ~10 traces 恢复 | 500 traces 内 GE > 80 |
| Sakura-G | ~2 traces 恢复 | 50 traces 内 GE > 80 |

### 训练时间开销

| 数据集 | CAE 训练 | Ensemble 训练 | 总计 |
| :----- | :------- | :------------ | :--- |
| 三组数据集 | 8-20 min | 10-40 min | **< 1 小时** |

## 总结

本文针对深度学习侧信道分析中面临的超参数搜索困难以及侧信道防御对策等问题，提出了一种CAE+Ensemble的两段式攻击方法，首先采用CAE 解决 desynchronization导致的不对齐的问题，其次，利用集成学习方法随机构建区分器，直接跳过超参数搜索方法。在本文中有以下两个小点需要关注：

1. **激活函数选择**：ReLU 的稀疏激活和非饱和梯度特性在 SCA 任务中远优于 ELU/SeLU/Tanh;
2. **Elite Voting **：基于 Pareto 原则的 Top 20% 筛选 + 加权投票，显著优于传统 Model Averaging / Plurality Voting;

