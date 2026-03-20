---
title: 文献阅读笔记-Study of Deep Learning Techniques for  Side-Channel Analysis and Introduction to ASCAD Database
subtitle:
date: 2026-03-08T22:11:31+08:00
slug: 8554e79
draft: true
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

# 摘要

模板攻击逐渐成为侧信道分析中广泛采用的分析方法，通过在副本设备上学习目标设备的行为和敏感中间值之间的关系，建立能拟合不同中间值分布的模型，并将其应用在目标设备上完成密钥的恢复。目前（2019年），侧信道社区仅讨论了将机器学习方法应用在模板攻击中的可行性以及实现标准，现有工作不具备可复现性。基于上述问题，本文研究并将深度学习模型应用在模板攻击中，通过多组实验验证不同超参数组合下模型的攻击效果，给出基准模型，最重要的是，论文发布了侧信道分析的公开数据集（ASCAD），并公开了训练及测试的源代码，为后续侧信道分析的开展奠定了基础。

<!--more-->

* 文章标题：Study of Deep Learning Techniques for  Side-Channel Analysis and Introduction to ASCAD Database
* 文章作者：Ryad Benadjila^1^, Emmanuel Prouff^1^, Rémi Strullu^1^, Eleonora Cagli^2^ and Cécile Dumas^2^
* 单位：CEA, LETI, MINATEC Campus, F-38054 Grenoble, France
* 出处：[Journal of Cryptographic Engineering](https://link.springer.com/journal/13389)（JCEN）
* Published: 30 November 2019



# 背景知识

## 建模类侧信道分析*

与非建模类侧信道分析不同，建模类侧信道分析假设分析者有一个与被攻击设备相同型号的副本设备，此分析方法分为两个阶段：建模阶段（profiling phase）及攻击阶段（attacking phase）。

在建模阶段，攻击者指定密钥以及明文在副本设备上进行加密，同时对副本设备进行泄漏采集，将明文、密钥以及能量迹集合记作$\mathcal{D}_{profiling}$，随后，通过构造泄露模型，对每条能量迹对应的中间值进行泄漏的刻画，（举例来说，对于AES-128密码算法，在本文中即对第一个S盒的输出作为中间值$z$，即$Sbox(p \oplus j)$,泄露模型通常为汉明重量泄露模型hw、汉明距离泄露模型hd或者恒等泄漏模型id），将能量迹$l$与中间值$z$输入到机器学习模型$f$中进行训练，如公式1所示。
$$
f(l,z)
$$




<center><img src=".\img\image-20260310212049434.png" alt="image-20260310212049434" style="zoom:30%; " /></center>

<img src="./img/image-20260310213039868.png" alt="image-20260310213039868" style="zoom:33%;" />



<img src="./img/image-20260310213057530.png" alt="image-20260310213057530" style="zoom:33%;" />

<img src="./img/image-20260310213108510.png" alt="image-20260310213108510" style="zoom:33%;" />

<img src="./img/image-20260310213152746.png" alt="image-20260310213152746" style="zoom:33%;" />

<img src="./img/image-20260310213210169.png" alt="image-20260310213210169" style="zoom:33%;" />

<img src="./img/image-20260310213224610.png" alt="image-20260310213224610" style="zoom:33%;" />

<img src="./img/image-20260310213235457.png" alt="image-20260310213235457" style="zoom:33%;" />

<img src="./img/image-20260310213248615.png" alt="image-20260310213248615" style="zoom:33%;" />







