---
title: 文献阅读笔记-Methodology for Efficient CNN  Architectures in Profiling Attacks
subtitle:
date: 2026-03-24T20:15:57+08:00
slug: 940b60b
draft: false
description:
keywords:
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

<!--more-->

## 文章信息

* 文章标题：Methodology for Efficient CNN  Architectures in Profiling Attacks
* 文章作者：Gabriel Zaid^1,2^, Lilian Bossuet^1^, Amaury Habrard^1^ and Alexandre Venelli^2^
* 单位：
  * ^1^ Univ Lyon, UJM-Saint-Etienne, CNRS Laboratoire Hubert Curien UMR 5516 F-42023, Saint-Etienne, France
  * ^2^ Thales ITSEF, Toulouse, France
* 出处：IACR Transactions on Cryptographic Hardware and Embedded Systems （TCHES）
* Published: 2019



## 研究背景

基于深度学习的侧信道分析对硬件安全造成了严重的威胁，然而，由于神经网络模型的“黑盒特性”，研究者通常仅能根据经验来设计网络架构，一个高效且轻量化的侧信道分析模型设计是一项关键挑战。传统的侧信道分析方法如模板攻击等，计算复杂且通常需要手动进行预处理，特别是能量迹预对齐，随着卷积神经网络被应用到侧信道分析中，越来越多的研究者开始尝试研究不同对抗措施下这种建模方法的有效性，但研究者的模型普遍存在可解释性较差以及参数量过多的问题。

为了应对上述挑战，作者提出了一种新的卷积神经网络架构，重点研究卷积层部分超参数的可解释性，尝试描述在神经网络层的这些超参数中与关键特征最相关的部分。

## 背景知识

### 信噪比

信噪比[^1]被广泛用于描述能量迹泄漏程度，通常，在对齐的数据集上，该指标能有效表示能量迹的攻击复杂度。然而，在不对齐场景下信噪比极低。

信噪比计算方法已上传到github里：[mlscat/mlscat/attacks.py at main · i4mhmh/mlscat](https://github.com/i4mhmh/mlscat/blob/main/mlscat/attacks.py)

### 热图

<img src="./img/image-20260407104506738.png" alt="image-20260407104506738" style="zoom:53%;" />

### 权重可视化



<img src="./img/image-20260407104449403.png" alt="image-20260407104449403" style="zoom:50%;" />



## 研究动机及研究方法

### 模型设置

**由于Wouter等人[]对这一篇文章提出的观点举出实际例子并进行了反驳，所以这里不再去讨论作者提出的卷积块数量以及滤波器大小对最后结果的影响**

模型网格搜索的所有参数如下表所示：

<img src="./img/image-20260510093609621.png" alt="image-20260510093609621" style="zoom:50%;" />

## 实验结果

### 数据集

#### DPAv42

DPAv42数据集采用AES密码算法，由一阶掩码的软实现上采集而得，作者在这里将该数据集视为无掩码防护的数据集，标签构造为$y=sbox(p \oplus k) \oplus mask$，这里作者假设掩码已知了，降低了攻击的难度。在无防护的DPAv42数据集上测得的信噪比如下图所示。

<img src="./img/image-20260410131144272.png" alt="image-20260410131144272" style="zoom:50%;" />

#### AES_HD

该数据集是由FPGA实现的无掩码防护的AES-128密码算法，攻击者将最后一轮S盒输出作为被攻击的中间值，标签为$y^{(i)}(k^*)=sbox^{-1}[c_j^{(i)}\oplus k^*]\oplus C_{j'}^{(i)}$，这里数据集的发布者定义j=12,j'=8，$i$表示第*i*条能量迹，在该数据集上计算得到的信噪比如下图所示。

<img src="./img/image-20260410131913139.png" alt="image-20260410131913139" style="zoom:50%;" />

#### AES_RD

该数据集在一个带有延迟的8位AVR微控制器上采集而得，可以视为与ASCAD_sync Nx数据集一个类型，由于带有随机延迟，计算得出的信噪比很低且无明显尖峰，如下图所示。

<img src="./img/image-20260410132316705.png" alt="image-20260410132316705" style="zoom:50%;" />

#### ASCAD

经典 链接🔗

### 回调函数 Onecyclelr

Onecyclelr是一个很有效的回调函数，

### 各个数据集上的结果

不想写了QAQ，最近论文写这部分写多了，实在是不想再重复了，直接看结果得了。

#### DPAv42

<img src="./img/image-20260407104609535.png" alt="image-20260407104609535" style="zoom:50%;" />

<img src="./img/image-20260410130401227.png" alt="image-20260410130401227" style="zoom:50%;" />

#### AES_HD

<img src="./img/image-20260407104623169.png" alt="image-20260407104623169" style="zoom:30%;" />

<img src="./img/image-20260410130440047.png" alt="image-20260410130440047" style="zoom:50%;" />

#### ASCADf_sync N0

<img src="./img/image-20260407104714866.png" alt="image-20260407104714866" style="zoom:50%;" />

<img src="./img/image-20260410130541079.png" alt="image-20260410130541079" style="zoom:50%;" />

#### ASCADf_sync N50



<img src="./img/image-20260407104749739.png" alt="image-20260407104749739" style="zoom:50%;" />

<img src="./img/image-20260410130725137.png" alt="image-20260410130725137" style="zoom:50%;" />

#### ASCADf_sync N100

<img src="./img/image-20260407104807541.png" alt="image-20260407104807541" style="zoom:50%;" />

<img src="./img/image-20260410130756939.png" alt="image-20260410130756939" style="zoom:50%;" />

#### AES_RD

<img src="./img/image-20260407104735440.png" alt="image-20260407104735440" style="zoom:50%;" />

<img src="./img/image-20260410130609465.png" alt="image-20260410130609465" style="zoom:50%;" />



论文代码地址：https://github.com/gabzai/Methodology-for-efficient-CNN-architectures-in-SCA
