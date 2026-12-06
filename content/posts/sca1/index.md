---
title: 文献阅读笔记-Study of Deep Learning Techniques for  Side-Channel Analysis and Introduction to ASCAD Database
subtitle:
date: 2026-03-08T22:11:31+08:00
slug: 8554e79
draft: false
description: 
keywords: side-channel-analysis
license: CC 4.0
comment: false
weight: 0
tags:
  - 基于深度学习的侧信道分析
categories:
  - 笔记
math: true
password:
---

模板攻击逐渐成为侧信道分析中广泛采用的分析方法，通过在副本设备上学习目标设备的行为和敏感中间值之间的关系，建立能拟合不同中间值分布的模型，并将其应用在目标设备上完成密钥的恢复。目前（2019年），侧信道社区仅讨论了将机器学习方法应用在模板攻击中的可行性以及实现标准，现有工作不具备可复现性。基于上述问题，本文研究并将深度学习模型应用在模板攻击中，通过多组实验验证不同超参数组合下模型的攻击效果，给出基准模型，最重要的是，论文发布了侧信道分析的公开数据集（ASCAD），并公开了训练及测试的源代码，为后续侧信道分析的开展奠定了基础。

<!--more-->

* 文章标题：Study of Deep Learning Techniques for  Side-Channel Analysis and Introduction to ASCAD Database
* 文章作者：Ryad Benadjila^1^, Emmanuel Prouff^1^, Rémi Strullu^1^, Eleonora Cagli^2^ and Cécile Dumas^2^
* 单位：CEA, LETI, MINATEC Campus, F-38054 Grenoble, France
* 出处：[Journal of Cryptographic Engineering](https://link.springer.com/journal/13389)（JCEN）
* Published: 30 November 2019

## 背景知识

### 建模类侧信道分析*

与非建模类侧信道分析不同，建模类侧信道分析假设分析者有一个与被攻击设备相同型号的副本设备，此分析方法分为两个阶段：建模阶段（profiling phase）及攻击阶段（attacking phase）。

侧信道分析者通过建立的模型来对所有可能的密钥$k\in\mathcal{K}$给出一个估计向量$\hat{g}_k$，对应的条件概率计算公示如下：
$$
g_k : (\vec{\ell}, p) \mapsto \mathbf{P}[\vec{L} = \vec{\ell} \mid (P, K) = (p, k)] \tag{1}
$$
记训练集为$\mathcal{D}_{\text{profiling}} \doteq \left\{ \vec{\ell}_i, p_i, k_i \right\}_{i=1,\dots,N_p}$,大小为$N_p$，其中，$\vec{\ell_i}$是在明文$p_i$以及密钥$k_i$已知的前提下采集的能量迹。在侧信道分析过程中，通常并不将明文或密钥当作直接攻击的target，而是构造一个泄漏函数$\phi(P,K)$，计算能量迹与泄露函数计算出来的泄露值之间的映射。这里公示(1)可表示为：
$$
\mathbf{P}[\vec{L} = \vec{\ell} \mid \phi(P, K) = z] \tag{2}
$$
这里训练集也相应可表示为$\mathcal{D}_{\text{profiling}} \doteq \left\{ \vec{\ell}_i, z_i \right\}_{i=1,\dots,N_p}$，在攻击时，假设攻击集包含$N_a$条能量迹，$D_{attack} \doteq \left\{ \vec{\ell}_i, z_i \right\}_{i=1,\dots,N_a}$，该集合里密钥是**固定且未知**的，侧信道分析的最终目标就是恢复出正确密钥$k^*$。与训练阶段类似，攻击阶段计算出一个估计向量$\hat{g_k}$，这里遵循最大似然准则来推断出最有可能的密钥，每个候选密钥$k$的似然度$\vec{d}_{N_a}[k]$计算公示如下:
$$
\vec{d}_{N_a}[k] = \prod_{i=1}^{N_a} \mathsf{P}\big[(P, K) = (p_i, k) \mid \vec{L} = \vec{\ell}_i\big] 
= \prod_{i=1}^{N_a} \frac{ \mathsf{P}\big[\vec{L} = \vec{\ell}_i \mid (P, K) = (p_i, k)\big] }{ f_{\vec{L}}(\vec{\ell}_i) } \times f_{P,K}(p_i, k) \tag{3}
$$
等号右边是假设攻击集和训练集相互独立条件下的贝叶斯展开式，这里我们只需要对似然度进行排序即可。



### 基于深度学习的侧信道分析

传统的侧信道分析方法以及基于机器学习的侧信道分析方法需要假设能量迹是对齐的且对泄露的分布有要求，特别的，对于序列较长的能量迹依赖于人工进行特征提取。深度学习模型刚好可以解决这些问题，同样的，基于深度学习的建模类侧信道分析方法仍然分为建模阶段和攻击阶段，对应神经网络模型的训练以及测试，设神经网络模型为$f$，在训练阶段输入训练集能量迹向量$\vec{l}$以及中间值$\phi(P,K)$，输出对应的预测向量。
$$
\hat{g_k}=f_\theta(\vec{l}, \phi(P,K))
$$


在攻击阶段，将攻击能量迹输入到神经网络模型$f$中实施攻击,以此来完成密钥的恢复。

## 本文研究路线与攻击结果

### 泄漏评估 

为了实现基于深度学习的侧信道分析，作者首先计算采集到的能量迹上的信噪比，下表中展示了五种不同的中间值对应的信噪比标识。

<center><img src="./img/image-20260324161401989.png" alt="image-20260324161401989" style="zoom:33%;" /></center>

下图展示了在原始能量迹上所有信噪比的峰值曲线，可以看到在计算带有一阶掩码防护的信噪比时，snr1低于0.04，且无明显峰值，证明该数据集不存在一阶泄漏。

<img src="./img/image-20260324161507574.png" alt="image-20260324161507574" style="zoom:33%;" />

为了更细致的挑选兴趣点区间，作者展示了在snr2-snr5上信噪比比较高的一段能量迹，如下图所示，最后为了能实现攻击，作者划分了一个新的区间，位于**45400-46100**，**值得注意的是，这个区间的挑选是默认了分析者存在一定的先验知识，也就是掩码r已知**。后续在这个划分过的数据集上的侧信道分析只能称为分析，不是真正意义上的黑盒攻击。

<img src="./img/image-20260310213108510.png" alt="image-20260310213108510" style="zoom:33%;" />

### 实验结果

这里只展示对比的实验，其他细节的超参数搜索实验请直接食用论文。

为了完成消融实验 ，作者设计了四种攻击方法，包括模板攻击方法、基于MLP的侧信道分析，基于CNN的侧信道分析，基于VGG-16模型的侧信道分析。

下图展示了不同模型在不带有**随机延迟**、随机延迟窗口大小为50以及随机延迟窗口大小为100的数据集上的攻击结果，可以看到，CNN模型由于其平移不变性，在带有随机延迟特别是窗口较大时展现出了较好的攻击结果。


<center><img src=".\img\image-20260310212049434.png" alt="image-20260310212049434" style="zoom:30%; " /></center>

这里，随机延迟指的是采集能量迹时存在的偏移的情况，随机延迟的窗口大小决定了偏移量，具体模拟实现可参考：[SCA_Box-Side-Channel-Attack-Tool-chest/RandomDelay at main · i4mhmh/SCA_Box-Side-Channel-Attack-Tool-chest](https://github.com/i4mhmh/SCA_Box-Side-Channel-Attack-Tool-chest/tree/main/RandomDelay)

## 总结

这是一篇比较基础的Basic work，只需要复现即可完成dl-sca的入门。

源代码传送门：https://github.com/ANSSI-FR/ASCAD



















