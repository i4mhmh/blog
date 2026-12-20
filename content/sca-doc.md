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

模板攻击凭借其高效的攻击效率，已成为侧信道分析中应用最广泛的方法之一。模板攻击遵循两阶段的攻击方法：在建模（profiling）阶段，分析者构建一个与被攻击设备**同型号或相同构造**的副本设备，在该副本设备上采集泄漏的能量迹，并通过对应的的标签估计能量迹的均值向量与协方差矩阵，进而构建高斯模板；在攻击阶段，将目标设备上采集的实测能量迹逐一代入各模板，计算其似然或判别得分，并选取得分最高者所对应的中间值作为恢复结果，最终推导出密钥。

![image-20261209235914680](./image-20261209235914680.png)

设能量迹$\mathbf{t}\in\mathbb{R}^{N}$包含*n*个样本点，对应中间值为 v，这里中间值就是与采集泄漏相关的值，通常，分析者会刻画一个泄漏模型 $l(\cdot)$（汉明重量、汉明距离或身份泄漏模型），对中间值进行刻画，得到$y=l(v)$，这里把$y$记为能量迹对应的标签。假设标签为$y_{1}$的能量迹为$m$条,则有均值$\boldsymbol{\mu}_{y_1}$和协方差矩阵$\mathbf{C}_{y_1}$:
$$
\boldsymbol{\mu}_{y_1}=\frac{1}{L}\sum_{i=1}^{m}\mathbf{t}_{y_{1},i}
$$

$$
\mathbf{C}_{y_1}=\frac{1}{m-1}\sum_{i=1}^{m}\left(\mathbf{t}_{{y_1},i}-\boldsymbol{\mu}_{y_1}\right)\left(\mathbf{t}_{{y_1},i}-\boldsymbol{\mu}_{y_1}\right)^{\mathrm{T}}
$$

由此,可以得到对应的多元高斯模板，其似然函数为：
$$
p\!\left(\mathbf{t}\mid {y_1}\right)=\frac{1}{\left(2\pi\right)^{n/2}\sqrt{\det\mathbf{C}_{y_1}}}\,
\exp\!\left[-\frac{1}{2}\left(\mathbf{t}-\boldsymbol{\mu}_{y_1}\right)^{\mathrm{T}}\mathbf{C}_{y_1}^{-1}\left(\mathbf{t}-\boldsymbol{\mu}_{y_1}\right)\right]
$$
对于 AES-128，在身份泄漏模型下中间值取值为0-255，构造 256 个中间值对应的模板。在所有模板构建完成后，将目标设备上的能量迹$\bold{t}_a$逐一代入各模板，对每个候选标签 $\hat{y}$，计算似然值 \(p(\mathbf t_a\mid\hat y)\)，随后在所有模板中取一个最大的似然值：
$$
\hat{y}_{pre}=\arg\max_{\hat{y}}\; p\!\left(\mathbf{t}_a\mid\hat{y}\right)
$$
这是单条能量迹攻击的方法，在实际计算猜测熵的时候，当攻击时使用的能量迹数量为 Q 条时，可根据似然值对应进行排名，得到：
$$
\hat{y}_{pre}=
\arg\max_{\hat{y}}
\sum_{j=1}^{Q}\log p(\mathbf{t}_j\mid \hat{y})
$$
需要指出的是，模板攻击高度依赖于副本设备与目标设备在工艺偏差、噪声特性及运行环境上的一致性；从本人目前的实验以及读过的文献中来看，模板攻击对于**随机延迟**场景是高度敏感的，且从数学公式角度推导，协方差矩阵必须可逆，样本点/兴趣点（POI）的数量必须手动去选择。具体实现代码：https://github.com/i4mhmh/mlscat/blob/main/mlscat/attacks.py

>  目前我并不清楚模板攻击在真实的工作场景的应用频率，但是我感觉 CPA 应该用的比较多。但本指南不讲。

随着深度学习的发展，侧信道分析者开始尝试用神经网络模型代替原来的高斯模板进行建模，Maghrebi 等人[^1] 2016 年首次把深度网络用于 profiled 攻击；Benadjila 等人[^2]的 ASCAD 则提供了公开数据集，后续工作大多都基于此实施实验。在本指南中，此类攻击统称为基于深度学习的侧信道分析（Deep learning based side-channel analysis, DLSCA）。

从整体攻击流程来讲，DLSCA 包含：泄漏模型构造、特征提取、模型构建以及损失函数设计等方向：

1. 在实施分析之前，侧信道分析者需要将中间值 v 映射为标签 \(y=L(v)\)，随后，选择身份模型（\(L(v)=v\)，256 类）、汉明重量（9 类）、汉明距离或多标签泄漏模型等进行刻画，泄漏模型的选择直接决定了后续的效果，因此，对不同泄漏场景，选择或设计对应的泄漏模型至关重要。
2. 特征提取。传统模板攻击需要先用 SNR、SOSD 或互信息逐点打分选出兴趣点（POI），DLSCA 保留了这一步，但更常见的是把它交给网络：原始能量迹直接送入卷积层，第一层卷积的感受野等价于在时域上滑动选点，后续层完成组合。因此从“人工选点 + 全连接”到“原始迹端到端”构成一条光谱，中间还夹着对齐、降噪（滤波、小波、自编码器）、降维（PCA、LDA、UMAP）与数据增强（平移、加噪、混合）等预处理，以及把明文、密文等先验信息拼进特征的做法。需要提醒的是，自动化程度并非越高越好：样本量小、抖动严重时人工选点往往更稳，端到端方法的收益主要体现在 ASCAD 这类对齐良好的数据集上。

3. 模型构建。早期工作以多层感知机为主，2017 年 Cagli 等人把 CNN 引入之后，卷积结构逐渐成为默认选择：卷积层提取时域上的局部泄漏模式，池化层提供一定的平移容忍度，全连接层完成分类。此后的改进大致集中在三处：结构本身（VGG 式堆叠、残差连接、空洞卷积、注意力与 Transformer，如 EstraNet）、训练策略（集成、多任务、迁移与域适应），以及自动化（NAS 与超参搜索）。结构要与场景匹配：单点泄漏、强对齐时浅层 MLP 已经够用；存在抖动、需要多个 POI 联合判断时，卷积的局部权重共享才有意义；跨设备场景下模型容量过大，反而更容易拟合副本设备的工艺特征。

4. 损失函数设计。最直接的做法是把 DLSCA 当作 256 类分类问题，用交叉熵训练，取 softmax 输出作为似然的代理。但交叉熵优化的是分类准确率，侧信道真正关心的是猜测熵（GE）与成功率（SR），两者并不等价：一条能量迹排在第 2 位还是第 200 位，对交叉熵的惩罚差别很大，对 GE 的影响却几乎可以忽略。因此后续工作引入了排序损失（直接优化正确密钥的排名）、focal loss（缓解类别不平衡与易分样本主导）、标签相关性建模（利用中间值之间的汉明重量/距离结构）以及多损失联合（分类 + 排序 + 重构）等。损失函数与评估指标不对齐，就会出现“验证集准确率很高、实际攻击失败”的典型现象。

上述四个方面并不是流水线式的四个步骤，而是互相耦合：泄漏模型决定标签空间的大小与结构，标签空间决定损失函数的形式，损失函数又反过来决定网络需要提取什么样的特征。也正因如此，DLSCA 的性能提升很少来自单一模块的替换，更多来自这几处选择之间的一致性。




下面按年份梳理 2016 年至今与 DLSCA 直接相关的工作。需要说明的是，表中的每一篇并不覆盖上述全部四个环节：多数工作只改动其中一处，其余沿用当时的主流配置，type 列标注的就是它主要解决的那一环。因此读这张表时，把同一 type 的条目横向连着看，比按年份逐年读更容易看出某一环是怎么推进的。

**表 1**　DLSCA 相关期刊与会议文献

| title | year | type | publication |
|---|---|---|---|
| [Breaking Cryptographic Implementations Using Deep Learning Techniques](https://doi.org/10.1007/978-3-319-49445-6_1) | 2016 | Baseline | SPACE 2016 |
| [Optimal side-channel attacks for multivariate leakages and multiple models](https://doi.org/10.1007/s13389-017-0170-9) | 2017 | Template | J. Cryptogr. Eng. |
| [Template attack versus Bayes classifier](https://doi.org/10.1007/s13389-017-0172-7) | 2017 | Template | J. Cryptogr. Eng. |
| [Convolutional Neural Networks with Data Augmentation Against Jitter-Based Countermeasures](https://doi.org/10.1007/978-3-319-66787-4_3) | 2017 | Preprocessing | CHES 2017 |
| [An Efficient SCA Leakage Model Construction Method Under Predictable Evaluation](https://doi.org/10.1109/TIFS.2018.2837644) | 2018 | Leakage Model | IEEE TIFS |
| [Efficient, Portable Template Attacks](https://doi.org/10.1109/TIFS.2017.2757440) | 2018 | Template | IEEE TIFS |
| [Template attacks versus machine learning revisited and the curse of dimensionality in side-channel analysis: extended version](https://doi.org/10.1007/s13389-017-0162-9) | 2018 | Template | J. Cryptogr. Eng. |
| [On the Performance of Convolutional Neural Networks for Side-Channel Analysis](https://doi.org/10.1007/978-3-030-05072-6_10) | 2018 | Network | SPACE 2018 |
| [Deep Learning to Evaluate Secure RSA Implementations](https://doi.org/10.46586/tches.v2019.i2.132-161) | 2019 | Scenario | IACR TCHES |
| [Make Some Noise. Unleashing the Power of Convolutional Neural Networks for Profiled Side-channel Analysis](https://doi.org/10.46586/tches.v2019.i3.148-179) | 2019 | Network | IACR TCHES |
| [Non-Profiled Deep Learning-based Side-Channel attacks with Sensitivity Analysis](https://doi.org/10.46586/tches.v2019.i2.107-131) | 2019 | Scenario | IACR TCHES |
| [The Curse of Class Imbalance and Conflicting Metrics with Machine Learning for Side-channel Evaluations](https://doi.org/10.46586/tches.v2019.i1.209-237) | 2019 | Metric | IACR TCHES |
| [A Highly Efficient Side Channel Attack with Profiling through Relevance-Learning on Physical Leakage Information](https://doi.org/10.1109/TDSC.2018.2864727) | 2019 | Preprocessing | IEEE TDSC |
| [Challenges in Deep Learning-Based Profiled Side-Channel Analysis](https://doi.org/10.1007/978-3-030-35869-3_3) | 2019 | Survey | SPACE 2019 |
| [One Trace Is All It Takes: Machine Learning-Based Side-Channel Attack on EdDSA](https://doi.org/10.1007/978-3-030-35869-3_8) | 2019 | Scenario | SPACE 2019 |
| [How Secure are Deep Learning Algorithms from Side-Channel based Reverse Engineering?](https://doi.org/10.1145/3316781.3322465) | 2019 | Extraction | DAC 2019 |
| [X-DeepSCA: Cross-Device Deep Learning Side Channel Attack](https://doi.org/10.1145/3316781.3317934) | 2019 | Cross-Device | DAC 2019 |
| [A Comprehensive Study of Deep Learning for Side-Channel Analysis](https://doi.org/10.46586/tches.v2020.i1.348-375) | 2020 | Benchmark | IACR TCHES |
| [A Novel Evaluation Metric for Deep Learning-Based Side Channel Analysis and Its Extended Application to Imbalanced Data](https://doi.org/10.46586/tches.v2020.i3.73-96) | 2020 | Metric | IACR TCHES |
| [Methodology for Efficient CNN Architectures in Profiling Attacks](https://doi.org/10.46586/tches.v2020.i1.1-36) | 2020 | Network | IACR TCHES |
| [Plaintext: A Missing Feature for Enhancing the Power of Deep Learning in Side-Channel Analysis?](https://doi.org/10.46586/tches.v2020.i4.49-85) | 2020 | Preprocessing | IACR TCHES |
| [Remove Some Noise: On Pre-processing of Side-channel Measurements with Autoencoders](https://doi.org/10.46586/tches.v2020.i4.389-415) | 2020 | Preprocessing | IACR TCHES |
| [Revisiting a Methodology for Efficient CNN Architectures in Profiling Attacks](https://doi.org/10.46586/tches.v2020.i3.147-168) | 2020 | Network | IACR TCHES |
| [Strength in Numbers: Improving Generalization with Ensembles in Machine Learning-based Profiled Side-channel Analysis](https://doi.org/10.46586/tches.v2020.i4.337-364) | 2020 | Network | IACR TCHES |
| [On the Exact Relationship Between the Success Rate of Template Attack and Different Parameters](https://doi.org/10.1109/TIFS.2019.2928506) | 2020 | Metric | IEEE TIFS |
| [Applications of machine learning techniques in side-channel attacks: a survey](https://doi.org/10.1007/s13389-019-00212-8) | 2020 | Survey | J. Cryptogr. Eng. |
| [Deep learning for side-channel analysis and introduction to ASCAD database](https://doi.org/10.1007/s13389-019-00220-8) | 2020 | Dataset | J. Cryptogr. Eng. |
| [Deep learning mitigates but does not annihilate the need of aligned traces and a generalized ResNet model for side-channel attacks](https://doi.org/10.1007/s13389-019-00209-3) | 2020 | Preprocessing | J. Cryptogr. Eng. |
| [Encoding Power Traces as Images for Efficient Side-Channel Analysis](https://doi.org/10.1109/HOST45689.2020.9300289) | 2020 | Preprocessing | HOST 2020 |
| [Deep Learning Multi-Channel Fusion Attack Against Side-Channel Protected Hardware](https://doi.org/10.1109/DAC18072.2020.9218705) | 2020 | Network | DAC 2020 |
| [Learning From A Big Brother - Mimicking Neural Networks in Profiled Side-channel Analysis](https://doi.org/10.1109/DAC18072.2020.9218520) | 2020 | Network | DAC 2020 |
| [Neural Network-Based Side Channel Attacks and Countermeasures](https://doi.org/10.1109/DAC18072.2020.9218511) | 2020 | Defense | DAC 2020 |
| [Cross-Device Profiled Side-Channel Attack with Unsupervised Domain Adaptation](https://doi.org/10.46586/tches.v2021.i4.27-56) | 2021 | Cross-Device | IACR TCHES |
| [DL-LA: Deep Learning Leakage Assessment](https://doi.org/10.46586/tches.v2021.i3.552-598) | 2021 | Metric | IACR TCHES |
| [Efficiency through Diversity in Ensemble Models applied to Side-Channel Attacks](https://doi.org/10.46586/tches.v2021.i3.60-96) | 2021 | Network | IACR TCHES |
| [Keep it Unsupervised: Horizontal Attacks Meet Deep Learning](https://doi.org/10.46586/tches.v2021.i1.343-372) | 2021 | Scenario | IACR TCHES |
| [Pay Attention to Raw Traces: A Deep Learning Architecture for End-to-End Profiling Attacks](https://doi.org/10.46586/tches.v2021.i3.235-274) | 2021 | Network | IACR TCHES |
| [Ranking Loss: Maximizing the Success Rate in Deep Learning Side-Channel Analysis](https://doi.org/10.46586/tches.v2021.i1.25-55) | 2021 | Loss | IACR TCHES |
| [Reinforcement Learning for Hyperparameter Tuning in Deep Learning-based Side-channel Analysis](https://doi.org/10.46586/tches.v2021.i3.677-707) | 2021 | HPO | IACR TCHES |
| [Back to the Basics: Seamless Integration of Side-Channel Pre-Processing in Deep Neural Networks](https://doi.org/10.1109/TIFS.2021.3076928) | 2021 | Preprocessing | IEEE TIFS |
| [Imbalanced Data Problems in Deep Learning-Based Side-Channel Attacks: Analysis and Solution](https://doi.org/10.1109/TIFS.2021.3092050) | 2021 | Loss | IEEE TIFS |
| [2Deep: Enhancing Side-Channel Attacks on Lattice-Based Key-Exchange via 2-D Deep Learning](https://doi.org/10.1109/TCAD.2020.3038701) | 2021 | Network | IEEE TCAD |
| [Multilabel Deep Learning-Based Side-Channel Attack](https://doi.org/10.1109/TCAD.2020.3033495) | 2021 | Leakage Model | IEEE TCAD |
| [Multiphysics Simulation of EM Side-Channels from Silicon Backside with ML-based Auto-POI Identification](https://doi.org/10.1109/HOST49136.2021.9702270) | 2021 | Leakage Model | HOST 2021 |
| [Cross-Device Profiled Side-Channel Attacks using Meta-Transfer Learning](https://doi.org/10.1109/DAC18074.2021.9586100) | 2021 | Cross-Device | DAC 2021 |
| [Exploring Feature Selection Scenarios for Deep Learning-based Side-channel Analysis](https://doi.org/10.46586/tches.v2022.i4.828-861) | 2022 | Preprocessing | IACR TCHES |
| [One Truth Prevails: A Deep-learning Based Single-Trace Power Analysis on RSA–CRT with Windowed Exponentiation](https://doi.org/10.46586/tches.v2022.i4.490-526) | 2022 | Scenario | IACR TCHES |
| [Side-Channel Expectation-Maximization Attacks](https://doi.org/10.46586/tches.v2022.i4.774-799) | 2022 | Scenario | IACR TCHES |
| [The Best of Two Worlds: Deep Learning-assisted Template Attack](https://doi.org/10.46586/tches.v2022.i3.413-437) | 2022 | Hybrid | IACR TCHES |
| [Improving Deep Learning Based Second-Order Side-Channel Analysis With Bilinear CNN](https://doi.org/10.1109/TIFS.2022.3216959) | 2022 | Network | IEEE TIFS |
| [Playing With Blocks: Toward Re-Usable Deep Learning Models for Side-Channel Profiled Attacks](https://doi.org/10.1109/TIFS.2022.3196273) | 2022 | Cross-Device | IEEE TIFS |
| [Towards Human Dependency Elimination: AI Approach to SCA Robustness Assessment](https://doi.org/10.1109/TIFS.2022.3176189) | 2022 | Metric | IEEE TIFS |
| [HWGN²: Side-Channel Protected NNs Through Secure and Private Function Evaluation](https://doi.org/10.1007/978-3-031-22829-2_13) | 2022 | Defense | SPACE 2022 |
| [Parasite: Mitigating Physical Side-Channel Attacks Against Neural Networks](https://doi.org/10.1007/978-3-030-95085-9_8) | 2022 | Defense | SPACE 2022 |
| [Reinforcement Learning-Based Design of Side-Channel Countermeasures](https://doi.org/10.1007/978-3-030-95085-9_9) | 2022 | Defense | SPACE 2022 |
| [AL-PA: Cross-Device Profiled Side-Channel Attack Using Adversarial Learning](https://doi.org/10.1145/3489517.3530517) | 2022 | Cross-Device | DAC 2022 |
| [LOCK&ROLL: Deep-Learning Power Side-Channel Attack Mitigation Using Emerging Reconfigurable Devices and Logic Locking](https://doi.org/10.1145/3489517.3530414) | 2022 | Defense | DAC 2022 |
| [A Deep-Learning Approach to Side-Channel Based CPU Disassembly at Design Time](https://doi.org/10.23919/DATE54114.2022.9774531) | 2022 | Scenario | DATE 2022 |
| [Conditional Variational AutoEncoder based on Stochastic Attacks](https://doi.org/10.46586/tches.v2023.i2.310-357) | 2023 | Leakage Model | IACR TCHES |
| [Deep Learning Side-Channel Collision Attack](https://doi.org/10.46586/tches.v2023.i3.422-444) | 2023 | Scenario | IACR TCHES |
| [Don’t Learn What You Already Know](https://doi.org/10.46586/tches.v2023.i1.32-59) | 2023 | Cross-Device | IACR TCHES |
| [Efficient Regression-Based Linear Discriminant Analysis for Side-Channel Security Evaluations](https://doi.org/10.46586/tches.v2023.i3.270-293) | 2023 | Template | IACR TCHES |
| [Information Theory-based Evolution of Neural Networks for Side-channel Analysis](https://doi.org/10.46586/tches.v2023.i1.401-437) | 2023 | HPO | IACR TCHES |
| [Peek into the Black-Box: Interpretable Neural Network using SAT Equations in Side-Channel Analysis](https://doi.org/10.46586/tches.v2023.i2.24-53) | 2023 | Interpretability | IACR TCHES |
| [A Guessing Entropy-Based Framework for Deep Learning-Assisted Side-Channel Analysis](https://doi.org/10.1109/TIFS.2023.3273169) | 2023 | Metric | IEEE TIFS |
| [Label Correlation in Deep Learning-Based Side-Channel Analysis](https://doi.org/10.1109/TIFS.2023.3287728) | 2023 | Loss | IEEE TIFS |
| [No (good) loss no gain: systematic evaluation of loss functions in deep learning-based side-channel analysis](https://doi.org/10.1007/s13389-023-00320-6) | 2023 | Loss | J. Cryptogr. Eng. |
| [Practical aspects on non-profiled deep-learning side-channel attacks against AES software implementation with two types of masking countermeasures including RSM](https://doi.org/10.1007/s13389-023-00312-6) | 2023 | Scenario | J. Cryptogr. Eng. |
| [Side-channel analysis against ANSSI’s protected AES implementation on ARM: end-to-end attacks with multi-task learning](https://doi.org/10.1007/s13389-023-00311-7) | 2023 | Network | J. Cryptogr. Eng. |
| [SoK: Deep Learning-based Physical Side-channel Analysis](https://doi.org/10.1145/3569577) | 2023 | Survey | ACM CSUR |
| [The Side-channel Metrics Cheat Sheet](https://doi.org/10.1145/3565571) | 2023 | Metric | ACM CSUR |
| [Dual-Leak: Deep Unsupervised Active Learning for Cross-Device Profiled Side-Channel Leakage Analysis](https://doi.org/10.1109/HOST55118.2023.10133491) | 2023 | Cross-Device | HOST 2023 |
| [TripletPower: Deep-Learning Side-Channel Attacks over Few Traces](https://doi.org/10.1109/HOST55118.2023.10133495) | 2023 | Loss | HOST 2023 |
| [EstraNet: An Efficient Shift-Invariant Transformer Network for Side-Channel Analysis](https://doi.org/10.46586/tches.v2024.i1.336-374) | 2024 | Network | IACR TCHES |
| [Generalized Power Attacks against Crypto Hardware using Long-Range Deep Learning](https://doi.org/10.46586/tches.v2024.i3.472-499) | 2024 | Scenario | IACR TCHES |
| [SPA-GPT: General Pulse Tailor for Simple Power Analysis Based on Reinforcement Learning](https://doi.org/10.46586/tches.v2024.i4.40-83) | 2024 | Scenario | IACR TCHES |
| [Weakly Profiling Side-channel Analysis](https://doi.org/10.46586/tches.v2024.i3.707-730) | 2024 | Scenario | IACR TCHES |
| [Deep Learning Gradient Visualization-Based Pre-Silicon Side-Channel Leakage Location](https://doi.org/10.1109/TIFS.2024.3350375) | 2024 | Interpretability | IEEE TIFS |
| [EMSim+: Accelerating Electromagnetic Security Evaluation With Generative Adversarial Network and Transfer Learning](https://doi.org/10.1109/TIFS.2024.3483551) | 2024 | Leakage Model | IEEE TIFS |
| [On the Instability of Softmax Attention-Based Deep Learning Models in Side-Channel Analysis](https://doi.org/10.1109/TIFS.2023.3326667) | 2024 | Network | IEEE TIFS |
| [Side-Channel Attacks Based on Multi-Loss Regularized Denoising AutoEncoder](https://doi.org/10.1109/TIFS.2023.3343947) | 2024 | Loss | IEEE TIFS |
| [RE-Specter: Examining the Architectural Features of Configurable CNN With Power Side-Channel](https://doi.org/10.1109/TCAD.2024.3394372) | 2024 | Extraction | IEEE TCAD |
| [Ablation Analysis for Multi-Device Deep Learning-Based Physical Side-Channel Analysis](https://doi.org/10.1109/TDSC.2023.3278857) | 2024 | Cross-Device | IEEE TDSC |
| [π-Knife: Extracting Neural Network Architecture Through Software-Based Power Side-Channel](https://doi.org/10.1109/TDSC.2023.3314710) | 2024 | Extraction | IEEE TDSC |
| [A novel non-profiled side channel attack based on multi-output regression neural network](https://doi.org/10.1007/s13389-023-00314-4) | 2024 | Network | J. Cryptogr. Eng. |
| [Autoencoder-enabled model portability for reducing hyperparameter tuning efforts in side-channel analysis](https://doi.org/10.1007/s13389-023-00330-4) | 2024 | Cross-Device | J. Cryptogr. Eng. |
| [Keep it unbiased: a comparison between estimation of distribution algorithms and deep learning for human interaction-free side-channel analysis](https://doi.org/10.1007/s13389-023-00342-0) | 2024 | HPO | J. Cryptogr. Eng. |
| [Regularizers to the rescue: fighting overfitting in deep learning-based side-channel analysis](https://doi.org/10.1007/s13389-024-00361-5) | 2024 | Loss | J. Cryptogr. Eng. |
| [Photon Emission Modeling and Machine-Learning Assisted Pre-Silicon Optical Side-Channel Simulation](https://doi.org/10.1109/HOST55342.2024.10545412) | 2024 | Leakage Model | HOST 2024 |
| [SNOW-SCA: ML-Assisted Side-Channel Attack on SNOW-V](https://doi.org/10.1109/HOST55342.2024.10545384) | 2024 | Scenario | HOST 2024 |
| [TinyPower: Side-Channel Attacks with Tiny Neural Networks](https://doi.org/10.1109/HOST55342.2024.10545382) | 2024 | Network | HOST 2024 |
| [A Deep- Learning Technique to Locate Cryptographic Operations in Side-Channel Traces](https://doi.org/10.23919/DATE58400.2024.10546758) | 2024 | Scenario | DATE 2024 |
| [Chameleon: A Dataset for Segmenting and Attacking Obfuscated Power Traces in Side-Channel Analysis](https://doi.org/10.46586/tches.v2025.i3.389-412) | 2025 | Dataset | IACR TCHES |
| [Leading Degree: A Metric for Model Performance Evaluation and Hyperparameter Tuning in Deep Learning-Based Side-Channel Analysis](https://doi.org/10.46586/tches.v2025.i2.333-361) | 2025 | Metric | IACR TCHES |
| [Optimal Dimensionality Reduction using Conditional Variational AutoEncoder](https://doi.org/10.46586/tches.v2025.i3.164-211) | 2025 | Preprocessing | IACR TCHES |
| [Scoop: An Optimization Algorithm for Profiling Attacks against Higher-Order Masking](https://doi.org/10.46586/tches.v2025.i3.56-80) | 2025 | Scenario | IACR TCHES |
| [CL-SCA: A Contrastive Learning Approach for Profiled Side-Channel Analysis](https://doi.org/10.1109/TIFS.2025.3570123) | 2025 | Loss | IEEE TIFS |
| [Enhancing Model Generalization for Efficient Cross-Device Side-Channel Analysis](https://doi.org/10.1109/TIFS.2025.3611696) | 2025 | Cross-Device | IEEE TIFS |
| [Feature Reconstruction: Far Field EM Side-Channel Attacks in Complex Environment](https://doi.org/10.1109/TIFS.2025.3611788) | 2025 | Preprocessing | IEEE TIFS |
| [LD-PA: Distilling Univariate Leakage for Deep Learning-Based Profiling Attacks](https://doi.org/10.1109/TIFS.2024.3490782) | 2025 | Loss | IEEE TIFS |
| [Reinforcement Learning-Based Efficient Multi-Exit Neural Networks Against Side-Channel Attacks](https://doi.org/10.1109/TIFS.2025.3628121) | 2025 | Defense | IEEE TIFS |
| [Less Traces Are All It Takes: Efficient Side-Channel Analysis on AES](https://doi.org/10.1109/TCAD.2024.3518414) | 2025 | Network | IEEE TCAD |
| [Micropower: Micro Neural Networks for Side-Channel Attacks](https://doi.org/10.1109/HOST64725.2025.11050048) | 2025 | Network | HOST 2025 |
| [Cross-Attention for AES Mode Variation in Side-Channel Analysis](https://doi.org/10.1109/DAC63849.2025.11132714) | 2025 | Network | DAC 2025 |
| [Exploiting Power Side-Channel Vulnerabilities in XGBoost Accelerator](https://doi.org/10.1109/DAC63849.2025.11133048) | 2025 | Scenario | DAC 2025 |
| [POLARIS: Explainable Artificial Intelligence for Mitigating Power Side-Channel Leakage](https://doi.org/10.1109/DAC63849.2025.11132622) | 2025 | Defense | DAC 2025 |
| [A Divide-and-Conquer Strategy for Hard-Label Extraction of Deep Neural Networks via Side-Channel Attacks](https://doi.org/10.46586/tches.v2026.i3.646-678) | 2026 | Extraction | IACR TCHES |
| [AIPS: AI-Based Power Simulation for Pre-Silicon Side-Channel Security Evaluation](https://doi.org/10.46586/tches.v2026.i2.441-467) | 2026 | Leakage Model | IACR TCHES |
| [Bridging Side-channel Evaluation Gap: From Interpretable Leakage Models to Concrete Evidence-based Attacks](https://doi.org/10.46586/tches.v2026.i3.1080-1104) | 2026 | Metric | IACR TCHES |
| [DS-NSCA: Differentiable Search for Non-Profiling Side-channel Analysis](https://doi.org/10.46586/tches.v2026.i2.659-685) | 2026 | HPO | IACR TCHES |
| [HyperSCA: A Comprehensive Hyperparameter Optimization Framework for Deep Learning-based Side Channel Attacks](https://doi.org/10.46586/tches.v2026.i3.1105-1127) | 2026 | HPO | IACR TCHES |
| [Neur-SASCA: High-Noise-Tolerant and Automated Single-Trace Attack against NTT](https://doi.org/10.46586/tches.v2026.i3.908-932) | 2026 | Scenario | IACR TCHES |
| [TAME: A Deep Learning-based Blind Side-Channel Analysis Framework](https://doi.org/10.46586/tches.v2026.i4.632-655) | 2026 | Scenario | IACR TCHES |
| [Uncertainty Estimation in Neural Network-enabled Side-channel Analysis and Links to Explainability](https://doi.org/10.46586/tches.v2026.i2.764-807) | 2026 | Interpretability | IACR TCHES |
| [HypSCA: A Hyperbolic Embedding Method for Enhanced Side-Channel Attack](https://doi.org/10.1109/TIFS.2026.3734751) | 2026 | Network | IEEE TIFS |
| [Portability of Profiling Side-Channel Analysis: A Case Study Using Adjustable Implementations of Block Ciphers](https://doi.org/10.1109/TIFS.2026.3651997) | 2026 | Cross-Device | IEEE TIFS |
| [Warped Geometry Manifold Learning for Non-Profiling Simple Power Analysis on Public-Key Cryptography](https://doi.org/10.1109/TIFS.2026.3757569) | 2026 | Scenario | IEEE TIFS |
| [A UMAP-Based Clustering Side-Channel Analysis on Public-Key Cryptosystems](https://doi.org/10.1109/TCAD.2025.3604641) | 2026 | Preprocessing | IEEE TCAD |
| [An Efficient Ensemble Framework to Assist Profiled Side-Channel Analysis by Machine Learning](https://doi.org/10.1109/TCAD.2025.3580344) | 2026 | Network | IEEE TCAD |
| [Deep Learning-based Hybrid Leakage Analysis on A2B and B2A Conversions](https://doi.org/10.1109/TCAD.2026.3741490) | 2026 | Leakage Model | IEEE TCAD |
| [Enhanced Template Attack Against Dilithium: Leveraging Dual-Loss Feature Extraction](https://doi.org/10.1109/TCAD.2025.3642771) | 2026 | Scenario | IEEE TCAD |
| [KD-SCA: Improving Lightweight CNN Model Profiling Side-Channel Analysis With Knowledge Distillation](https://doi.org/10.1109/TCAD.2025.3626459) | 2026 | Network | IEEE TCAD |
| [Locality Does Matter: An Assessment Metric Adapted for Cluster-Based Side-Channel Analysis on Public Key Cryptosystems](https://doi.org/10.1109/TCAD.2025.3598910) | 2026 | Metric | IEEE TCAD |
| [Mask Leakage Independence: A Collision-Based Profiled Approach for Side-Channel Analysis on Cryptosystems](https://doi.org/10.1109/TCAD.2026.3677773) | 2026 | Scenario | IEEE TCAD |
| [Nonprofiled Incremental Learning-Based Side-Channel Attack on Lattice-Based KEMs: The Case Study of Kyber](https://doi.org/10.1109/TCAD.2025.3610581) | 2026 | Scenario | IEEE TCAD |
| [DNN Obfuscation With Contrastive Learning for Efficient Defense Against Side-Channel Attacks](https://doi.org/10.1109/TDSC.2026.3697449) | 2026 | Defense | IEEE TDSC |
| [Side-Channel Analysis Based on Multiple Leakage Models Ensemble](https://doi.org/10.1109/TDSC.2025.3641165) | 2026 | Leakage Model | IEEE TDSC |
| [Profiling side channel analysis with deep learning based on boosting algorithm](https://doi.org/10.1007/s13389-026-00399-7) | 2026 | Network | J. Cryptogr. Eng. |
| [SpoofLearner: Inducing Deceptive Results in Deep Learning SCA via Low-Order Leakage](https://doi.org/10.1007/s13389-026-00390-2) | 2026 | Defense | J. Cryptogr. Eng. |
| [PD-Net: Learning Device-Invariant Representations for Heterogeneous Cross-Device Side-Channel Attacks](https://doi.org/10.1145/3770743.3804366) | 2026 | Cross-Device | DAC 2026 |



[^1]: H. Maghrebi, T. Portigliatti, and E. Prouff, “Breaking cryptographic implementations using deep learning techniques,” in Proc. Security, Privacy, and Applied Cryptography Engineering (SPACE). Cham, Switzerland: Springer, 2016, pp. 3–26.
[^2]:R. Benadjila, E. Prouff, R. Strullu, E. Cagli, and C. Dumas, “Deep learning for side-channel analysis and introduction to ASCAD database,” J. Cryptogr. Eng., vol. 10, no. 2, pp. 163–188, Jun. 2020, doi: 10.1007/s13389-019-00220-8.
