---
title: "文献阅读笔记-Scoring the predictions: a way to improve  profiling side-channel attacks"
subtitle:
date: 2026-05-27T21:30:00+08:00
slug: c2151a7
draft: false
description:
keywords: side-channel-analysis, profiling-attack, learning-to-rank, scoring-loss, siamese-network
license: CC 4.0
comment: false
weight: 0
tags:
  - 基于深度学习的侧信道分析
categories:
  - 笔记
---

这篇论文的思路非常有意思，而且说实话，读完之后你会觉得"这个想法很自然啊，为什么以前没人这么做？"——而往往这种反应恰恰说明这是一篇好论文。

<!--more-->

## 论文信息

| **标题** | Scoring the predictions: a way to improve  profiling side-channel attacks |
| :------- | ------------------------------------------------------------ |
| **作者** | Damien Robissout, Lilian Bossuet and Amaury Habrard          |
| **单位** | IMDEA Software Institute, Madrid, Spain; Université Jean Monnet Saint-Etienne, CNRS, Institut d’Optique Graduate School, Inria;Laboratoire Hubert Curien UMR 5516, F-42023, Saint-Etienne, France |
| **期刊** | *J Cryptogr Eng* **14**, 513–535 (2024).                     |
| **DOI**  | 10.1007/s13389-024-00346-4                                   |

## 背景知识：建模类侧信道分析

建模类侧信道分析假设攻击者有一台可以完全控制的"克隆设备"（open device），用它来采集大量功耗曲线，训练一个模型。然后拿这个模型去攻击另一台"目标设备"（closed device），预测它的中间值，进而恢复密钥。

传统的攻击流程是这样的：

<center><img src="./img/image-20260603230611106.png" alt="image-20260603230611106" style="zoom:50%;" /></center>

经典做法：攻击曲线喂给模型 → 得到预测结果 → 随机顺序累加概率 → 看最终 rank。这个流程大家用了很多年，没人觉得有什么问题。

## 动机

论文的核心观察其实非常朴素：**不是所有攻击曲线对密钥恢复的贡献都一样**。训练出来的神经网络对训练集中的曲线预测得准，对没见过的新曲线（攻击集）就没那么准了。这很正常。但问题是——在攻击集中，有些能量迹"长得"更像训练集里的能量迹，模型对它们的预测会更靠谱；有些能量迹由于与训练集差异很大，模型基本在瞎猜。

那么自然地，如果把那些"靠谱的预测"排在前面用，"不靠谱的"排在后面，会发生什么？答案是：**正确的密钥 rank 会先快速降到 1（甚至恢复密钥），然后随着不靠谱的预测被加入，rank 再慢慢回升到最终值。**论文的 Figure 4 是整个工作的核心可视化：

<center><img src="./img/image-20260603230737615.png" alt="image-20260603230737615" style="zoom:50%;" /></center>

同样一批预测结果，随机顺序用的时候 rank 稳步下降，最终停在某个值（比如 50），密钥没恢复。但如果按某种"好"的顺序排列这些预测，rank 在前 750 条曲线内就降到了 1——密钥恢复了！只是后面又涨回去了。这就是论文的出发点：**既然 rank 可以在中间降到 1，说明模型其实"有能力"恢复密钥，只是被后面那些烂预测拖累了。** 我们要做的就是找出正确的使用顺序，并且在 rank 降到最低点时停手。

## 第一步尝试：用简单统计量来排序

论文首先尝试了一些直觉上的方法来判断哪些预测是"好的"。神经网络最后通常会接一个 Softmax，输出 256 个类别的概率分布（针对 AES 的一个字节）。如果模型很有信心，它会给出一个很"尖锐"的分布——某个类别的概率很高，其他的都很低。如果模型没信心，分布会很"扁平"。如下图所示：

<center><img src="./img/image-20260603231006615.png" alt="image-20260603231006615" style="zoom:50%;" /></center>

在Trace1和Trace2上，min和median的值都远小于Trace3，基于这个观察，作者尝试用预测分布的最小值（minimum）和中位数（median）作为排序依据：

- **Minimum 小** → 分布尖锐 → 模型有信心 → 大概率是靠谱的预测
- **Median 小** → 同理

在 ASCAD Desync100 上，用 minimum 排序能把最终 rank 从 51 降到最低 2，下降了 96%。但曲线形状不够平滑，说明排序还不够理想。

## 第二步：让神经网络自己学怎么排序

既然人工设计的区分器效果有限，为什么不训练一个网络来专门做这件事？作者借鉴了机器学习里的 **Learning to Rank** 领域，设计了一个 **Scoring Loss** 来训练孪生网络（Siamese Network）。

<center><img src="./img/image-20260603231650372.png" alt="image-20260603231650372" style="zoom:50%;" /></center>

这个孪生网络的结构其实很简单：两个共享权重的 MLP（两层 1024 个神经元），输入是攻击模型的预测结果（256 维向量），输出是一个分数（score）。训练时给它一对预测结果，告诉它哪个更好（标签来自验证集，因为验证集我们知道正确答案），用 Scoring Loss 来惩罚排序错误。

Scoring Loss 是从 Zaid 等人的 Ranking Loss 改过来的，核心差别在于：原来的 Ranking Loss 是要把正确密钥的分数排在错误密钥前面，而 Scoring Loss 是要把"好预测"排在"坏预测"前面。公式上只是把 $(s_{k^*} - s_k)$ 换成了 $(r_i - r_j)(s_i - s_j)$，但语义完全变了。训练完成后，拿出其中一个 MLP，给每条攻击曲线的预测结果打一个分，然后按分数降序排列——分数越高的越先用。

最后，论文采用的方法为：

<center><img src="./img/image-20260603232546039.png" alt="image-20260603232546039" style="zoom:50%;" /></center>

## 实验结果

效果非常显著。论文在 ASCAD 数据集上做了全面测试：

| 数据集 | Desync 程度 | 最终 rank | 用 minimum 排序的最低 rank | 用 Scoring 排序的最低 rank |
|--------|-----------|----------|-------------------------|-------------------------|
| ASCAD fixed key | 50 | 4.5 | 1.8 (-60%) | 1.6 (-64%) |
| ASCAD fixed key | 100 | 51 | 2 (-96%) | **2 (-96%)** |
| ASCAD variable key | 50 | 7.5 | 4.5 (-40%) | **1.5 (-80%)** |
| ASCAD variable key | 100 | 25 | 14 (-44%) | **3 (-88%)** |

<center><img src="./img/image-20260603231857370.png" alt="image-20260603231857370" style="zoom:50%;" /></center>

<center><img src="./img/image-20260603231917332.png" alt="image-20260603231917332" style="zoom:50%;" /></center>

几个值得注意的点：

1. **Scoring Loss 训练的孪生网络始终是最优的**，尤其在难的数据集上优势明显。ASCAD variable key Desync100 上，最终 rank 是 25，但用 score 排序后最低 rank 降到了 3——几乎恢复密钥了。

2. **如果攻击本来就能成功，这个方法没有帮助。** 这个很重要，论文也坦率地说明了这一点。在 Desync0（同步曲线）上大家都差不多的原因是攻击本来就能在几百条曲线内恢复密钥，没有优化空间。

3. **"随机顺序"变成了最坏情况。** 这是一个观念上的转变：传统攻击默认随机顺序，论文证明了这其实是最差的做法。只要能找到比随机更好的顺序，攻击结果就不会变差——这个方法只会带来提升。

## 一些细节和思考

- **Template Attack 也适用。** 论文第四章也用模板攻击验证了这个方法，虽然效果没有神经网络那么稳定，但趋势是一致的。

- **Scoring Loss 比 minimum/median 好在哪？** 后者只看单个预测内部的分布，而 Scoring Loss 是通过 pairwise 比较学出来的，能够捕捉到更微妙的模式。实验里最直观的体现是：用 Scoring Loss 排序的曲线，rank 下降更快、最低点更低。

- **与 AutoProfile 的关系？** 上一篇笔记我们讨论了 AutoProfile 用贝叶斯优化来找最好的网络架构。这篇论文的思路完全不同——它不管网络架构好不好，而是在"给定一个不够完美的模型"的前提下，通过巧妙使用预测结果来榨取更多信息。这两条路线其实是互补的：AutoProfile 帮你训练更好的模型，Scoring 帮你在模型不够好时仍然可能恢复密钥。

## 总结

这篇论文提出了一个简单但有力的想法：侧信道攻击中，预测结果的使用顺序很重要。通过引入 Learning to Rank 的思路和 Scoring Loss，他们证明了即使模型本身没有变化，仅仅改变攻击曲线使用的顺序，就能把最终 rank 降低 80-90%。某种意义上，这篇论文重新定义了 profiling 攻击的"最坏情况"——随机顺序是最坏的，而如果攻击者能找到最好的排序和最优的停止点，之前"失败"的攻击可能实际上是成功的。这篇论文引出了一个新的idea，等public之后写一个相关思路的记录。

