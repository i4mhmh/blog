---
title: 对PRESENT算法的侧信道分析全流程
subtitle:
date: 2026-08-17T20:52:46+08:00
slug: c8fd81f
draft: false
description:
keywords:
license: CC 4.0
comment: false
weight: 0
tags:
  - 侧信道分析实战
categories:
  - 基于深度学习的侧信道分析
math: true
password:
---

IOTJ的论文返修了，审稿人要求补一个对其他加密算法攻击的实验，以此来证明泛化性。实验跑完了，必须记录一下水一期。

<!--more-->

## PRESENT加密算法简介

**PRESENT**  是由 Andrey Bogdanov 等人于 CHES 2007 提出的一款超轻量级分组密码，并在随后被纳入 ISO/IEC 29192-2 国际轻量级密码标准。与 AES 等面向软件通用计算平台、追求高吞吐量与大状态宽度的密码算法不同，PRESENT 的核心设计哲学是**极致压缩硬件硅片面积与能耗**，专为射频识别标签、超低功耗无线传感器节点等面积预算严苛的物理环境定制。该算法采用经典的SPN架构，标准分组长度为 64 bits，支持 80 bits 与 128 bits 两种密钥长度，包含 31 轮标准迭代以及末尾一次轮密钥加操作。在典型硬件工艺下，PRESENT 的纯组合逻辑与寄存器实现面积可压缩至 1000 至 1570 个等效与非门，是硬件轻量级密码学领域的代表性基准设计。

### 参数与结构

![structure for 80-bit](./img/Gemini_Generated_Image_y2og5xy2og5xy2og.jpg)

> GEmini生成的图

PRESENT采用典型的SPN架构，其分组长度为64bit，密钥长度有80bits和128bits两种，轮数为32轮（31轮迭代+1轮密钥加），

### 轮函数核心变换流程

PRESENT 的轮函数由三个顺序执行的操作构成：addRoundKey、sBoxLayer 与 pLayer。在每轮开始时，当前 64 位的中间状态首先与 64 位的轮密钥 $K_i$ 进行按位异或（addRoundKey）。

随后进入非线性代换层（sBoxLayer），64 位状态被均分为 16 个 4 位半字节（nibble），每个半字节并行通过同一个精心优化的 $4 \times 4$ S 盒进行非线性替换。由于 4-bit S 盒的硬件布图开销远小于 AES 的 8-bit S 盒，这一步大幅削减了门电路面积，同时该 S 盒严格满足差分均匀度与线性逼近偏差的理论上界。轮函数的最后一步是线性置换层，它将 64 个比特按照固定的单比特置换规则重新分散到下一个轮次的状态中。

由于位级置换在 ASIC 或 FPGA 实现中仅表现为底层金属导线的物理交叉连接，不需要任何额外的逻辑门或时钟周期延迟，因此它将硬件开销完全转移到了布线层，实现了零面积成本的扩散效果。

### PRESENT-80-BIT版本密钥编排机制

在 PRESENT-80 规格中，算法依赖一个 80 位的内部状态寄存器来实现动态密钥派生。初始时，用户输入的 80 位主密钥直接加载到该寄存器中；在每一轮加密开始时，直接截取寄存器最高处的 64 位作为当前轮次的有效轮密钥。

为了生成下一轮所需的子密钥，密钥寄存器依次经历三个关键步骤的演化：首先，整个 80 位状态执行循环左移 61 位的操作，实现比特位的高效洗牌；其次，对循环移位后位于最高位的 4 个比特（即寄存器的最高半字节）施加与加密轮函数完全相同的 $4 \times 4$ S 盒进行非线性代换，防止攻击者利用滑动攻击（Slide Attack）或相关密钥攻击建立线性的轮间密钥依赖；最后，将一个随轮次单调递增的 5 位轮计数器（round_counter）异或到密钥寄存器的特定中间位上以打破轮间对称性。整个密钥扩展过程硬件结构极度轻巧，只需少量的触发器、一个单 S 盒及若干异或门即可维持流式供给。

----

**在本文中，我们在80bit的实现上采集能量迹**

## 能量迹采集

针对RPESENT，我们选取**第一轮S盒的输出**作为目标中间值，采用arduino实施烧录，硬件平台选择OSR公司开发的OSR2560，也就是在ATMEGA2560上实现。采集能量迹的设备为pico3000。

#### 实现代码

这里，PRESENT实现在github上有示例代码，我只贴出来拉高电平的部分。

~~~c
void present_encrypt(uint8_t * p_text, uint8_t const * p_key)
{
    uint8_t subkey[PRESENT_KEY_SIZE];
    uint8_t round = 1u;

    ASSERT(NULL != p_text);
    ASSERT(NULL != p_key);

    memcpy(subkey, p_key, PRESENT_KEY_SIZE);

    while (round <= PRESENT_ROUND_COUNT)
    {
        present_add_key(p_text, subkey);
        if (round == 1u)
        {
            TRIGGER_HIGH();
        }

        present_substitution(p_text, PRESENT_OP_ENCRYPT);
        if (round == 1u)
        {
            TRIGGER_LOW();
        }
        present_permutation(p_text, PRESENT_OP_ENCRYPT);
        present_update_key(subkey, round, PRESENT_OP_ENCRYPT);
        round++;
    }

    present_add_key(p_text, subkey);
}


~~~

在第一轮S盒置换之前把触发信号设置为高，第一轮之后就拉低电平，这样即可通过Pico上的B口对整个S盒替换过程进行监控。

这里，ino的实现代码也贴出。

~~~c
#include "present.h"

// 80-bit 初始密钥
uint8_t key[PRESENT_KEY_SIZE] = {
    0x01, 0x23, 0x45, 0x67, 0x89,
    0xAB, 0xCD, 0xEF, 0x12, 0x34
};

uint8_t plaintext[PRESENT_CRYPT_SIZE] = {0x00};

void setup() {
    pinMode(2, OUTPUT);	//这里把PD4设置为输出 我真的服了 ATMEGA2560的PD2是4
    PORTD &= ~(1 << PD2);

    Serial.begin(115200);
}

void loop() {
    if (Serial.available() >= PRESENT_CRYPT_SIZE) {
        Serial.readBytes((char *)plaintext, PRESENT_CRYPT_SIZE);

        present_encrypt(plaintext, key);

        Serial.write(plaintext, PRESENT_CRYPT_SIZE);
    }
}
~~~

![image-20260911214508187](./img/image-20260911214508187.png)

如上图所示，实验平台的物理连接主要包括：A.功耗采样探头，B.触发探头以及负责通信与供电的USB串口，采集到的能量迹波形如下图所示。

![image-20260911214630023](./img/image-20260911214630023.png)

红色曲线为单片机 GPIO 输出的高电平脉冲，脉冲宽度精确覆盖了加密函数的执行周期。蓝色曲线则表示字节替换运算时的功耗特征。

> 后续攻击先不写吧，跟之前差不多除了标签构造方法稍微有点区别，论文还没AC。



