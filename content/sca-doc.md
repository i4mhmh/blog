+++
date = '2026-03-12T14:31:11+08:00'
draft = false
title = '基于深度学习的侧信道分析指北'

+++


> *Learn to Start Roughly.* 
{.blockquote-center}


>[!CAUTION]  读前必看
>由于本人研究方向是偏硬件的 AI侧信道分析，因此该指北仅适用于基于深度学习的侧信道分析研究者食用，其他方向的读者请谨慎观看，如有不适，请立即退出。

侧信道分析（Side-Channel Analysis, SCA）是一种针对硬件设备的分析手段：设备在加密时往往会有温度、加密时间、电压以及电磁辐射等侧信息泄漏，侧信道分析者通过对这些侧信息进行分析，从而恢复秘密信息。二战以后，美国` TEMPEST `计划从 1950 年代开始研究、管控电磁泄漏。现代密码学意义上的侧信道分析正式起源公认是[**Paul C. Kocher** ](https://paulkocher.com/)在 1996 年 CRYPTO 会议提出的**时序攻击**。随后，侧信道分析研究者开始提出各种攻击方法，从攻击所使用的泄漏信息来划分，侧信道分析分为缓存侧信道和**纯硬件侧信道**。

* 缓存侧信道属于面向现代处理器架构的侧信道，泄漏根源不是晶体管功耗本身，而是 CPU 缓存的状态的差异所导致的时间上的差异。缓存命中与缓存缺失会造成明显的访问时延差别，攻击者利用这个时间旁路推断被攻击进程的秘密信息，经典方案有 Flush+Reload、Prime+Probe、Evict+Time 等。
* 纯硬件侧信道则依赖于芯片硬件运行过程中所产生的物理信息，其典型代表包括时序攻击、功耗分析（SPA、DPA、CPA、MIA、**模板攻击**）、电磁分析 EMA，还包括温度、声学、光泄露等。这类攻击大多需要相应的探头、示波器以及电磁线圈等硬件采集设备，直接获取执行加密运算时对应的物理泄漏，目标通常是硬件设备中的密钥。

模板攻击凭借其高效的攻击效率，已成为侧信道分析中应用最广泛的方法之一。模板攻击遵循两阶段的攻击方法：在建模（profiling）阶段，分析者构建一个与被攻击设备**同型号或相同构造**的副本设备，在该副本设备上采集泄漏的能量迹，并针对每个可能的中间值分别估计能量迹的均值向量与协方差矩阵，进而构建高斯模板；在攻击阶段，将目标设备上采集的实测能量迹逐一代入各模板，计算其似然或判别得分，并选取得分最高者所对应的中间值作为恢复结果，最终推导出密钥。

<img src="./image-20261208233824816-6744589.png" alt="image-20261208233824816" style="zoom:50%;" />

中间值 sbox。

设能量迹$\mathbf{t}\in\mathbb{R}^{N}$包含*n*个样本点，对应中间值为 v，这里中间值就是与采集泄漏相关的值，通常，分析者会刻画一个泄漏模型 $l(\cdot)$（汉明重量、汉明距离或身份泄漏模型），对中间值进行刻画，得到$y=l(v)$，这里把$y$记为能量迹对应的标签。假设标签为$y_{1}$的能量迹为$m$条,则有均值$\boldsymbol{\mu}_{y_1}$和方差$\mathbf{C}_{y_1}$:
$$
\boldsymbol{\mu}_{y_1}=\frac{1}{L}\sum_{i=1}^{m}\mathbf{t}_{y_{1},i}
$$

$$
\mathbf{C}_{y_1}=\frac{1}{m-1}\sum_{i=1}^{m}\left(\mathbf{t}_{{y_1},i}-\boldsymbol{\mu}_{y_1}\right)\left(\mathbf{t}_{{y_1},i}-\boldsymbol{\mu}_{y_1}\right)^{\mathrm{T}}
$$

由此,可以得到对应的多元高斯模板，

需要指出的是，模板攻击的效力高度依赖于副本设备与目标设备在工艺偏差、噪声特性及运行环境上的一致性；从本人目前的实验以及读过的文献中来看，模板攻击对于**随机延迟**场景是高度敏感的。设采集的能量迹中包含 *n* 个样本点，





## 经典与早期工作 (1999-2018)

| 论文题目                                                     | 笔记链接 | 类别     | 公开年份 |
| ------------------------------------------------------------ | -------- | -------- | -------- |
| Differential Power Analysis                                  | -        | 传家宝   | 1999     |
| Towards sound approaches to counteract power-analysis attacks |          | 传家宝   | 1999     |
| Timing Attacks on Implementations of Diffie-Hellman, RSA, DSS, and Other Systems |          | 传家宝   | 2001     |
| Template Attacks                                             |          | 模板攻击 | 2003     |
| A machine learning approach against a masked AES             |          | 机器学习 | 2014     |
| Side-channel analysis and machine learning: A practical perspective |          | 机器学习 | 2017     |
| Applying Horizontal Clustering Side-Channel Attacks on Embedded ECC Implementations |          | 聚类     | 2018     |
| Breaking Cryptographic Implementations Using Deep Learning Techniques |          | 模型构造 | 2016     |
| Convolutional neural networks with data augmentation against jitter-based countermeasures - profiling attacks without pre-processing. |          | 特征工程 | 2017     |
| Leakage Detection with the x2-Test                           |          | 泄漏检测 | 2018     |

## 2020年

| 论文题目                                                     | 笔记链接 | 类别     | 公开年份 |
| ------------------------------------------------------------ | -------- | -------- | -------- |
| On What to Learn: Train or Adapt a Deeply Learned Profile? |          | 迁移学习 | 2020     |
| A Comprehensive Study of Deep Learning for Side-Channel Analysis |          | 综合研究 | 2020     |
| On the Influence of Optimizers in Deep Learning-Based Side-Channel Analysis |          | 优化器研究 | 2020     |
| Methodology for Efficient CNN Architectures in Profiling Attacks |          | baseline | 2020     |
| Revisiting a Methodology for Efficient CNN Architectures in Profiling Attacks |          | baseline | 2020     |
| Deep Learning based Side-Channel Attack: a New Profiling Methodology based on Multi-Label Classification |          | 多标签分类 | 2020     |
| SCARL: Side-Channel Analysis with Reinforcement Learning on the Ascon Authenticated Cipher |          | 强化学习 | 2020     |

## 2021年

| 论文题目                                                     | 笔记链接 | 类别     | 公开年份 |
| ------------------------------------------------------------ | -------- | -------- | -------- |
| SoK: Deep Learning-based Physical Side-channel Analysis |          | 系统综述 | 2021     |
| Autoencoder Assist: An Efficient Profiling Attack on High-dimensional Datasets |          | 自编码器 | 2021     |
| Pay Attention to Raw Traces: A Deep Learning Architecture for End-to-End Profiling Attacks |          | 端到端架构 | 2021     |
| Whispering MLaaS: Exploiting Timing Channels to Compromise User Privacy in Deep Neural Networks |          | 时序侧信道 | 2021     |

## 2022年

| 论文题目                                                     | 笔记链接 | 类别     | 公开年份 |
| ------------------------------------------------------------ | -------- | -------- | -------- |
| Don't Learn What You Already Know: Scheme-Aware Modeling for Profiling Side-Channel Analysis against Masking |          | 方案感知建模 | 2022     |
| Exploring Feature Selection Scenarios for Deep Learning-based Side-Channel Analysis |          | 特征选择 | 2022     |
| Model design and parameter optimization of CNN for side-channel cryptanalysis |          | CNN优化 | 2022     |

## 2023年

| 论文题目                                                     | 笔记链接 | 类别     | 公开年份 |
| ------------------------------------------------------------ | -------- | -------- | -------- |
| LightSCA: Lightweight Side-Channel Attack via Discrete Cosine Transform and Residual Networks |          | 轻量化模型 | 2023     |
| Portability profiled power analysis based on deep domain adaptation |          | 域适应   | 2023     |
| From Black Box to Glass Box: A Practical Review of Explainable Artificial Intelligence (XAI) |          | 可解释性 | 2023     |
| Lightweight but Not Easy: Side-channel Analysis of the Ascon Authenticated Cipher on a 32-bit Microcontroller |          | 后量子密码 | 2023     |
| Don't Learn What You Already Know: Scheme-Aware Modeling for Profiling Side-Channel Analysis against Masking (TCHES) |          | 方案感知建模 | 2023     |

## 2024年

| 论文题目                                                     | 笔记链接 | 类别     | 公开年份 |
| ------------------------------------------------------------ | -------- | -------- | -------- |
| Creating from Noise: Trace Generations Using Diffusion Model for Side-Channel Attack |          | 扩散模型 | 2024     |
| EstraNet: An Efficient Shift-Invariant Transformer Network for Side-Channel Analysis |          | Transformer网络 | 2024     |
| UNIDLE: A Unified Framework for Deep Learning-based Side-channel Analysis |          | 统一框架 | 2024     |
| Design of Deep Learning Techniques for Side-Channel Attacks on Masked 128-bit AES Implementations |          | 掩码防护 | 2024     |
| Domain-Adaptive Power Profiling Analysis Strategy for the Metaverse |          | 元域应用 | 2024     |

## 2025年

| 论文题目                                                     | 笔记链接 | 类别     | 公开年份 |
| ------------------------------------------------------------ | -------- | -------- | -------- |
| SoK: Deep Learning-based Side-channel Analysis Trends and Challenges |          | 系统综述 | 2025     |
| 基于深度学习的侧信道分析综述 |          | 中文综述 | 2025     |
| Machine Learning and Side-Channel Attacks on Post-Quantum Cryptography |          | 后量子密码 | 2025     |
| LeakDiT: Diffusion Transformers for Trace-Augmented Side-Channel Analysis |          | 扩散Transformer | 2025     |
| Perceived Information Revisited II: Information-Theoretical Analysis of Deep-Learning Based Side-Channel Attacks |          | 信息论分析 | 2025     |
| Multi-byte side-channel attacks on chaotic block cipher: Autoencoder-based feature selection and CNN-Transformer collaborative attack framework |          | 混沌密码 | 2025     |
| FL-DPCSA: Federated learning with differential privacy for cache side-channel attack detection in edge-based smart grids |          | 联邦学习 | 2025     |
| Striving for understanding: Deconstructing neural networks in side-channel analysis |          | 可解释性 | 2025     |
| LD-PA: Distilling Univariate Leakage for Deep Learning-Based Profiling Attacks |          | 泄漏蒸馏 | 2025     |
| Enhancing Model Generalization for Efficient Cross-Device Side-Channel Analysis |          | 跨设备泛化 | 2025     |
| Optimal Dimensionality Reduction using Conditional Variational AutoEncoder |          | 变分自编码器 | 2025     |
