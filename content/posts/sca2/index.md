---
title: 文献阅读笔记-Enhancing Model Generalization for Efficient Cross-Device Side-Channel Analysis
subtitle:
date: 2026-03-12T14:34:53+08:00
slug: b203b87
draft: false
description:
keywords:
license: CC 4.0
comment: false
weight: 0
tags:
  - 扩散模型
  - 基于深度学习的侧信道分析
categories:
  - 笔记
math: true
password:
---

基于深度学习的侧信道分析技术受到侧信道分析社区的广泛关注，许多已有工作已证实该技术的有效性。然而，最近的研究发现了在现实侧信道分析场景中的挑战，即分析与攻击阶段对应的是不同的设备，现有模型存在可移植性的问题。

<!--more-->

**标题**：Enhancing Model Generalization for Efficient Cross-Device Side-Channel Analysis

**作者**：Yimeng Chen^1^ , Bo Wang^1^, Changshan Su^1^, Ao Li^1^, Yuxing Tang^1^, and Gen Li^1^

**单位**：1. Phytium Technology Co., Ltd., Tianjin 300459, China

**出处**：IEEE TRANSACTIONS ON INFORMATION FORENSICS AND SECURITY

**Published**：2025

## 文章贡献 

为了提升侧信道分析模型的跨设备可移植性，研究者首先提出了多设备模型（Multiple Device Model，MDM）；随后，为了解决MDM多设备依赖问题，Yu等人提出了一种Two-step的迁移学习策略，在带有标签的模型上进行预训练，随后在少量带有标签的测试集上进行fine-tune，值得注意的是，这种方法在实际侧信道分析场景下是不现实的，攻击者不可能预知测试集的标签（即使很少）；为了使攻击更具现实意义，域适应、对抗学习和主动学习方法被引入，利用不带标签的测试集能量迹进行微调，然而，这仍然是一个二段式的攻击策略，整体的攻击效率较低。为了进一步提升效率，一种基于网络消融的侧信道分析方法被提出，同样的，尽管不需要在训练阶段加载攻击能量迹，仍然是一个二段式攻击方法。

为了应对上述方法中存在的挑战，本文提出了一种基于生成式模型的跨设备侧信道分析方法，利用扩散模型来提升模型的泛化性和效率。**利用泛化性来抵消侧信道分析中不同设备导致的分布差异情况**。



文中这个表总结的侧信道分析方法很直观

![image-20260312222652738](./img/image-20260312222652738.png)

## 背景知识

### 扩散模型

<center><img src="./img/image-20260315234909197.png" alt="图1" style="zoom:93%;" /></center>

扩散模型属于生成类模型，通过正向扩散给数据添加噪声，在数据变为噪声之后 通过逆向降噪生成新样本，上图展示了扩散模型的工作流程；给定一个真实数据分布$x_0 \sim q(x_0)$，从中抽取样本，正向扩散的过程本质是一个马尔可夫过程，满足：
$$
q(x_{1:T}|x_0):= \prod^{T}_{t-1}q(x_t|x_{t-1})	\tag{1}
$$

$$
q(x_t|x_{t-1}) := \mathcal{N}\left(x_t;\, \sqrt{1 - \beta_t}\, x_{t-1},\, \beta_t \mathbf{I}\right)	\tag{2}
$$

其中，$q(x_{1:T}|x_0)$表示从原始能量迹$x_0$开始，经过$T$个时间步加噪的生成的纯噪声图像$x_T$的概率分布；$q(x_t|x_{t-1}) $表示由第$t-1$步的图像$x_{t-1}$,得到第t步图像$x_t$的概率分布，$\sqrt{1-\beta_t}$是均值，$\beta_t$是根据不同的$t$预定义好的方差，这里***I***是单位矩阵。令$\alpha_t:=1-\beta_t,\bar{\alpha_t}:=\prod_{s=1}^{t}\alpha_s$，则有：
$$
q(x_t|x_0)=\mathcal{N}(x_t;\sqrt{\bar{\alpha_t}}x_0,(1-\bar{\alpha_t})\textbf{I})
$$
通过逆向去噪生成新的数据，通过训练神经网络进行降噪，这里给出第t步生成的噪声样本$x_t$，神经网络模型据此给预测前(t-1)步加的噪声，具体如下：
$$
p_{\theta}(x_{t-1}|x_t):= \mathcal{N}(x_{t-1};\mu_{\theta}(x_t, t), \sum _{\theta}(x_t, t))
$$
最后，通过逆马尔科夫链得到$p_{\theta}(x_{0:T}) := p(x_T) \prod_{t=1}^Tp_{\theta}(x_{t-1}|x_t)$，进而生成与真实数据分布相似的干净能量迹样本，从形式上可被定义为$p(x_T)=\mathcal{N}(x_T;\mathbf{0,I})$。

在训练过程中，通过负对数似然损失来优化参数$\theta$，简化表示为：
$$
L(\theta) := \mathbb{E}_{t,x_0,\epsilon} \left[ \left\| \epsilon - \epsilon_\theta \left( \sqrt{\bar{\alpha}_t} x_0 + \sqrt{1 - \bar{\alpha}_t} \epsilon, t \right) \right\|^2 \right]
$$
其中，$t$在1和最大步$T$之间的均匀采样，$\epsilon$是目标噪声，$\epsilon_{\theta}$是模型预测的噪声。

### U-Net

<center><img src="./img/image-20260316000003255.png" alt="image-20260316000003255" style="zoom:50%;" />

</center>

这里作者采用了扩散模型中使用较多的U-Net模型，关于U-Net的介绍可以在这里[ AI大模型介绍：U-Net - 知乎](https://zhuanlan.zhihu.com/p/11269446228)详细了解。

## 研究方法

![s](./img/image-20260316000253210.png)

如图(a)所示，作者采用的是两个型号相同且配置相同的设备，即target device和source device，对应这两个设备上的泄漏分布也可以称为target distribution和source distribution，本文的工作就可以理解为训练一个神经网络，使得模型可以拟合这两种分布。作者并不需要对多个设备上的能量迹进行fun-tune，使其可以仅需在训练集上训练，在测试集上直接攻击，简化了侧信道攻击流程。

在扩散模型中的构建中，作者提出一种多任务学习方法，输入干净能量迹$x_0$生成噪声并完成降噪生成能量迹$x_t$，将$x_0$以及$x_t$输入encoder进行训练，计算在干净能量迹以及带有噪声的能量迹上的加权损失，最后在不同的设备上完成密钥的恢复。

这里整篇文章的核心思想如下：

*"Traditional method stands for DL-based SCA that involves training a neural network exclusively on profiling device data and using a criterion, such as accuracy or guessing entropy, evaluated on the same device, to determine the optimal model parameters. Our hypothesis is that such methods fail in cross-device attacks primarily due to two reasons: **the distributional differences between source and target device data**, and **the overfitting of the profiled model to the source distribution when trained solely with source profiling data**. Therefore, our key motivation is to  **enhance the generalization of the model by training it on a more generalized distribution**."*

重点就是训练一个**泛化性很强**的模型，这个模型可以在跨设备场景下克服分布差异导致的攻击效果降低或者失效的问题。这里是作者整体攻击方法的算法描述：

<center><img src="./img/image-20260320143720878.png" alt="image-20260320143720878" style="zoom: 25%;" /></center>

## 实验结果

作者设计了五种数据集，每个数据集的采集方法、硬件平台、对抗措施、标签计算方法、能量迹长度以及异设备数量如下表所示。

<center><img src="./img/image-20260316000407772.png" alt="image-20260316000407772" style="zoom: 50%;" /></center>

下图展示了整体超参数搜索空间，针对不同的数据集模型的默认配置。

<img src="./img/image-20260316102335472.png" alt="image-20260316102335472" style="zoom: 25%;" />

<img src="./img/image-20260316102358574.png" alt="image-20260316102358574" style="zoom: 25%;" />

<img src="./img/image-20260316102437726.png" alt="image-20260316102437726" style="zoom: 25%;" />

### XMEGA

下图展示了四种不同的方法在XMEGA数据集上的攻击结果，图中的横坐标是目标设备的编号，纵坐标是副本设备的编号（也就是训练时采集能量迹的设备的编号），每个值代表在目标设备上恢复密钥所需要的能量迹数量。可以看到，当处于跨设备分析场景时，传统的侧信道分析方法往往无法在1,000条能量迹之内完成攻击，这一结果显示了在实际侧信道分析中跨设备度量的重要性。

![image-20260316102536256](./img/image-20260316102536256.png)



更重要的是，相较于UDA以及AL的方法，本文使用的方法并不需要使用被攻击的能量迹进行微调，减少了攻击阶段所需时间以及复杂度。在下图中可以看到，攻击的时间要显著低于fine-tune的时间，且在攻击时，fine-tune所用的能量迹数量甚至要比攻击的多，根据木桶效应，微调步骤实际上增加了攻击所需能量迹数量。

<center><img src="./img/image-20260316102510753.png" alt="image-20260316102510753" style="zoom: 33%;" /></center>

以下是作者在剩余数据集上的攻击结果，描述也跟XTMEGA数据集上的基本类似，大家可自行在原文中详细查看。

![image-20260316102524000](./img/image-20260316102524000.png)

<img src="./img/image-20260316102545060.png" alt="image-20260316102545060" style="zoom:33%;" />

XMEGA_EM



![image-20260316102555030](./img/image-20260316102555030.png)

<center><img src="./img/image-20260316102602254.png" alt="image-20260316102602254" style="zoom:33%;" /></center>

SAKURA_AES

![image-20260316102609690](./img/image-20260316102609690.png)

<center><img src="./img/image-20260316102616312.png" alt="image-20260316102616312" style="zoom:33%;" /></center>

AES_PTv2 desync

![image-20260316102642076](./img/image-20260316102642076.png)

<center><img src="./img/image-20260316102648977.png" alt="image-20260316102648977" style="zoom:33%;" /></center>

AES_PTv2

### 扩散模型的有效性实验

The key motivation of introducing the DDPM in our method is to **enhance the generalization ability of the model**. A better generalized model in SCA should make more precise predictions on target device traces exhibiting dissimilar patterns to the profiling traces.

这里作者再次强调了本文的核心动机，也就是引入DDPM来增强模型的泛化性，使其在不同的设备上可完成攻击。

为了验证扩散模型的有效性，作者在XMEGA数据集上计算皮尔逊相关系数，这里首先计算了第0台设备上的平均泄漏$\bar{x_0}$,随后计算第1到第7台设备上的平均泄露，随后计算它们的皮尔逊相关系数，左子图展示了目标设备与源设备能量迹的皮尔逊相关系数的值。为了进一步验证本文方法的有效性，右子图展示随皮尔逊相关系数增加攻击的成功率的变化曲线，可以看到只有本文提出的方法在皮尔逊相关系数增大时，攻击成功的概率有明显升高。

<center><img src="./img/image-20260316102654398.png" alt="image-20260316102654398" style="zoom:50%;" /></center>

为了进一步提升模型的可解释性，作者展示了模型输出的置信度，也就是模型预测的信心，下图展示了随着相关性增加，**传统侧信道分析**模型置信度的变化，首先可以看到模型的置信度对皮尔逊相关系数是不敏感的，也并未存在明显线性关系，且无论正确与否置信分数很高，这表明传统的模型存在过度拟合的情况。

<center><img src="./img/image-20260316102701515.png" alt="image-20260316102701515" style="zoom:33%;" /></center>

下图展示了本文提出的模型随皮尔逊相关系数的变化的置信度曲线，可以看到，随着置信度的提高，正确预测的置信度与错误预测的置信度区间逐步被拉大。由于侧信道评估方法采用累积概率计算猜测熵，对此，这种置信度的距离增大有效提升了正确密钥预测的概率。（不太懂为什么相关性越高，置信度越低，相关性越低反而置信度越高，一个可能的解释是在相似性较低的数据集上，模型更容易对相似的能量迹的预测有把握？）。

<center><img src="./img/image-20260316102709170.png" alt="image-20260316102709170" style="zoom:33%;" /></center>

为了进一步研究多任务学习中加权损失对模型性能的影响，作者绘制了损失以及权重参数的变化曲线。在训练初期，扩散反向损失占主导地位，该阶段主要是优化编码器和噪声抑制模块，在10个epoch做好，逐步由分类损失来占主导地位，保证了能量迹与标签之间的映射。这种权重展示的方法挺直观的，偷了！

<center><img src="./img/image-20260316102716804.png" alt="image-20260316102716804" style="zoom:50%;" /></center>

另外，作者还验证了不同数量加噪的timestep对模型攻击的影响，在XMEGA上，加噪的步骤拉长对攻击结果NTge并没有明显的影响，但对于AES_PT,作者说在增加到800以上的时候攻击失败了，也就是在这个数据集上加的噪声越多导致模型训练越困难（但没画出来啊！！！）

<center><img src="./img/image-20260320144527563.png" alt="image-20260320144527563" style="zoom:33%;" /></center>

为了更详细地展示数据，作者给出了不同数据集上对应的能量迹以及信噪比曲线，具体如下图所示。

![image-20260316102757454](./img/image-20260316102757454.png)

## 总结

作者提出了一种基于扩散模型引导的跨设备侧信道分析方法，通过提升模型的泛化性，使其可以在不同的设备上实施跨设备侧信道分析，提升了侧信道攻击的现实意义。

> 不知道会不会填的code link：https://github.com/i4mhmh/diffusion-cross-device-sca