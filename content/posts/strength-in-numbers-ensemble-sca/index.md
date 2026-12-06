---
title: Index
subtitle:
date: 2026-05-25T23:39:19+08:00
slug: d25f7ce
draft: true
description:
keywords:
license: CC 4.0
comment: false
weight: 0
tags:
  - draft
categories:
  - draft
math: true
password:
---

<!--more-->

今天分享一篇2020年发在 TCHES 上的论文，标题叫 *Strength in Numbers: Improving Generalization with Ensembles in Machine Learning-based Profiled Side-channel Analysis*，作者是 Guilherme Perin、Łukasz Chmielewski 和 Stjepan Picek。这篇论文的核心思想其实特别朴素，就是：**你与其在超参调优的时候只挑那个"最好的"模型，不如把好几个还不错的模型合起来用。**

这个想法听起来简单，但背后有一些很有意思的观察。

## 背景：深度学习做侧信道攻击时有个诡异的现象

做过 profiled side-channel attack 的朋友应该都知道，用神经网络对侧信道曲线做分类的时候，经常会遇到一个让人摸不着头脑的情况：

**你的模型在测试集上的 accuracy 可能只有 20%、30%，甚至接近随机猜测，但猜出来的密钥居然是对的。**

这是什么鬼？论文花了不少篇幅来解释这个现象。核心原因在于：accuracy 这个指标只看 top-1 预测对不对，但在侧信道分析里，信息不只在最高概率那一项里。

具体来说，神经网络的输出层经过 Softmax 之后，对于每条曲线会给出一个概率分布（比如你用 Hamming weight 模型，就是 9 个类别的概率）。然后攻击方会对所有测试曲线做这样一个累加：

$$
S(k) = \sum_{i=1}^{Q} \log(p_{i,j})
$$

这里 j 是由密钥候选 k 和明文推导出来的中间值标签。对于正确的密钥 k\*，这个累加值应该是最大的 —— 哪怕在每一条单独的曲线上，正确标签的概率不一定排第一。

也就是说，**排名第二、第三的概率也在贡献信息**。论文把这种现象称为 "good enough" generalization —— 模型的泛化能力不够好，accuracy 很难看，但对侧信道攻击来说"够用了"。

## 但这些概率分布非常不稳定

问题来了：这些输出概率对微小的变化特别敏感。

你用不同的权重初始化方式训练同一个架构，输出概率分布会变；你从测试集中选不同的子集，概率分布也会变；你换个超参，又变了。论文在 ASCAD（带掩码的 AES）数据集上做了实验，Fig 2 和 Fig 3 分别展示了 MLP 和 CNN 在正确密钥 vs 错误密钥候选上的概率排名密度分布。

![Fig 1 - Piñata 未保护 AES 的 accuracy 曲线和概率排名密度](fig1_pinata.png)

先从简单的说起。Fig 1 左边是 Piñata 这个未保护 AES 数据集的训练曲线，右边是概率排名密度。粉红色线是正确密钥候选在各个排名位置（1 到 9）出现的密度，灰色区域是所有错误密钥候选的范围。可以看到正确密钥在 rank 1 的频率明显高于错误密钥，差距很大，所以 20 条曲线就能破。

![Fig 2 - ASCAD 带掩码 AES 用 MLP 的结果](fig2_ascad_mlp.png)

但到了 ASCAD（Fig 2）就不一样了。左边 accuracy 曲线里，验证集 accuracy 从一开始就在下降，看起来好像一直处于过拟合状态。但实际上这个模型是能破的 —— 大约需要 1000 条曲线。右边的密度图显示正确密钥和错误密钥的概率分布非常接近，差距比 Piñata 小得多。而且在 rank 4 到 8 的中间区域，灰色区域甚至高于粉红色线 —— 这意味着某些错误密钥候选在中间排名上的累积概率可能接近甚至超过正确密钥。但因为不同错误密钥在不同排名上的表现是分散的（有好 256 个错误候选），最终加起来还是正确密钥胜出。

这个现象说明了一件事：**输出概率虽然信息量丰富，但太不稳定了**。不同的随机种子、不同的超参组合，会给出差异很大的概率分布，这就是论文指出的核心痛点。

## 解法：把多个模型合起来用

既然单个模型的输出概率不稳定，那多找几个模型，把它们的概率加起来求平均，是不是就稳了？

这就是论文的核心 idea。具体做法是这样的：

在做超参数搜索的时候，你通常要试很多组超参，训练出几十个模型，然后挑那个在验证集上 key rank 或 guessing entropy 表现最好的。论文说，你**别只挑一个最好的，把前几名（或者干脆全部）模型都留下来，在攻击阶段把它们的输出概率加起来**。

公式很简单，从单模型的概率累加：

$$
S(k) = \sum_{i=1}^{Q} \log(p_{i,j})
$$

变成多模型 ensemble 的版本：

$$
S_e(k) = \sum_{m=1}^{Z} \sum_{i=1}^{Q} \log(p_{m,i,k})
$$

其中 Z 是参与 ensemble 的模型数量，p\_{m,i,k} 是第 m 个模型对第 i 条曲线在密钥候选 k 下的输出概率。

![Fig 7 - Ensemble vs 单模型在 CHES CTF 2018 上的对比](fig7_ensemble_vs_single.png)

Fig 7 非常直观地展示了效果。左边是 ensemble 50 个模型之后正确密钥候选的概率排名密度，右边是单模型的。两个关键变化：

1. **正确密钥（粉红线）在 rank 2-4 的频率明显提高**，说明 ensemble 让正确密钥在次高排名上更稳定。
2. **错误密钥候选在 rank 1 的密度显著降低**，灰色区域在 rank 1 和 2 的位置下降了。

效果就是正确密钥的累积概率更大、错误密钥的累积概率更小，差距拉大了，需要的攻击曲线数量就少了。

## 实验结果：Ensemble 在各种数据集上都赢了

论文在三个公开数据集上做了系统的对比实验，每个数据集都跑 50 组随机超参，然后对比三种方案：ensemble 全部 50 个模型、ensemble 前 10 最好的模型、以及只用一个最好的模型。

比较的是 guessing entropy 和 success rate 随攻击曲线数量的收敛情况。

![Fig 8 - DPAv4 AES-256 RSM 的 Guessing Entropy 对比](fig8_dpav4_ge.png)

DPAv4 的结果 (Fig 8)：MLP 上 ensemble 和单模型差别不大，因为这个数据集相对容易。但 CNN 上，单模型需要更多曲线才能收敛，ensemble（无论 10 个还是 50 个）明显更好。

![Fig 10 - ASCAD 掩码 AES 的 Guessing Entropy 对比](fig10_ascad_ge.png)

ASCAD（Fig 10）的结果更有说服力。MLP 上，ensemble 50 个模型比单模型少了将近一个数量级的曲线需求；CNN 上的差距稍微小一些，但 ensemble 依然稳定优于单模型。

整体来看，论文跑完所有的实验组合后得出了几个一致的结论：

**第一，ensemble 的结果从来不会比最好单模型差**。在所有实验设置里，单模型能赢 ensemble 的情况一次都没出现。

**第二，ensemble 降低了对超参数选择的依赖**。你不用纠结哪个超参组合是最优的，哪怕有些模型表现一般，加进 ensemble 也不会拖后腿，因为好模型的信号会占主导。

**第三，不需要太多模型**。论文的实验表明，10 到 50 个模型就足够了。因为 MLP 和 CNN 本身就是很强的学习器，在 SCA 场景下 ensemble 带来的增益很快收敛。

**第四，ensemble 本质上是在放大 "good enough" 效应的优势**。每个模型可能在某些曲线子集上表现好、在另一些上表现差，但加起来之后，正确密钥的累积概率就稳定了。

## 最后说两句

这篇论文给我最大的启发其实不是 ensemble 这个方法本身（ensemble 在机器学习里是老套路了），而是它对输出概率的那段分析 —— 在侧信道这个场景里，accuracy 和 loss 这些标准 ML 指标跟实际的攻击效果之间存在一个很大的 gap。论文把这个 gap 拆解得非常清楚：**只要你把概率排名分布画出来，一切就一目了然了**。

另外有个细节我觉得挺有意思的：论文提出在超参搜索阶段用 validation set 的 key rank（而不是 loss）作为模型选择的依据。这个改动不大，但很实用，因为它直接对接到攻击者真正关心的指标。

代码是开源的，放在 [github.com/AISyLab/EnsembleSCA](https://github.com/AISyLab/EnsembleSCA)。如果你也在做 DL-based SCA，这个 ensemble 策略其实非常容易集成到现有 pipeline 里 —— 超参搜索阶段多存几个模型，攻击阶段多跑几次 forward pass 求个平均，几乎零成本。

---

**论文信息**：Guilherme Perin, Łukasz Chmielewski, Stjepan Picek. *Strength in Numbers: Improving Generalization with Ensembles in Machine Learning-based Profiled Side-channel Analysis.* TCHES 2020, Vol. 2020, No. 4, pp. 337–364. DOI: 10.13154/tches.v2020.i4.337-364

