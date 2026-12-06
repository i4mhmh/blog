---
title: Cortex-M学习笔记
subtitle:
date: 2026-08-24T12:43:51+08:00
slug: e1eadf7
draft: false
description:
keywords:
license: CC 4.0
comment: false
weight: 0
tags:
  - cortex-M 笔记
categories:
  - 笔记
math: true
password:
---

最近想在侧信道攻击这方面更进一步，想更了解一下底层知识，特把学习ARM Cortex-M过程记录下来。

<!--more-->

## CPU基础

![导图](./img/1.png)



# 1 Cortex-M CPU基础

## 1.1. Cortex-M寄存器

| 寄存器 | 名称                      | 作用                             |
| ------ | ------------------------- | -------------------------------- |
| R0~R12 | General Purpose Registers | 保存参数、地址、中间值和计算结果 |
| SP     | Stack Pointer             | 保存当前栈顶地址                 |
| LR     | Link Register             | 保存函数返回相关的信息           |
| PC     | Program Counter           | 记录程序当前执行位置             |
| xPSR   | Program Status Register   | 保存CPU状态信息，暂时不深入      |

一般来讲：

```text
R0~R3 -> 常用于函数参数
R0    -> 常用于函数返回值

PC -> 程序执行到哪里
LR -> 函数执行完以后回哪里
SP -> 当前栈顶在哪里
```


## 1.2. ABI

ABI全称：

```text
Application Binary Interface
```

它规定不同函数之间如何进行底层交互，比如：参数放在哪里、返回值放在哪里、哪些寄存器可以修改、哪些寄存器需要保存、Stack怎么使用。

先使用简化的Cortex-M调用规则：

```text
第1个参数 -> R0
第2个参数 -> R1
第3个参数 -> R2
第4个参数 -> R3

返回值 -> R0
```



```c
int sub(int a, int b)
{
    return a - b;
}
// 调用：
sub(100, 30);

// 可以先理解为：
R0 = 100
R1 = 30
    
// 函数内部：
SUB R0, R0, R1
    
// 执行后：
R0 = 70   // 最后R0中的70作为返回值。
```




## 1.3. BL、LR和函数调用

函数调用时常见：`BL function`， BL是：`Branch with Link`

可以理解为同时做两件事：跳到function执行以及把返回信息保存到LR。

例如：

```text
A正在执行

A:
    BL B
    下一条指令
```

执行`BL B`以后：

```text
PC -> B函数
LR -> B执行完以后回A的位置
```

所以LR保存的不是B函数地址，而是返回位置。


## 1.4. BX LR

简单函数返回时可能看到：

```asm
BX LR

# 简单理解为

# 跳转到LR记录的返回位置

SUB R0, R0, R1
BX  LR
```

对应：

```c
int sub(int a, int b)
{
    return a - b;
}
```

这里：

```text
R0保存计算结果
LR保存返回位置
```


## 1.5. 为什么需要Stack

如果调用关系只有：

```text
A -> B
```

A调用B时：

```text
LR = 回A的位置
```

问题出现在嵌套调用：

```text
A -> B -> C
```

A调用B以后：

```text
LR = B以后回A的位置
```

但是B继续执行：

```asm
BL C
```

新的`BL`又会修改LR：

```text
LR = C以后回B的位置
```

这样B原来的返回信息就可能被覆盖。

因此B在调用C之前，通常需要保存自己的返回信息。

可以保存到Stack中：

```text
A -> B

B保存LR
↓
B -> C
↓
C返回B
↓
B恢复原来的LR
↓
B返回A
```


## 1.6. SP和Stack

SP全称`Stack Pointer`: SP本身保存当前栈顶地址。

例如：`SP = 0x20001000`， 说明当前栈顶位于这个地址附近。

Cortex-M常见的栈向低地址增长。例如初始：`SP = 0x20001000`

执行：

```asm
PUSH {R4}
```

R4为32bit，也就是4byte，因此可以简单理解为：`SP = SP - 4`

得到：`SP = 0x20000FFC`，再保存一个32bit的LR：

```asm
PUSH {LR}
```

得到：

```text
SP = 0x20000FF8
```

此时一共使用：

```text
8 byte
```


## 1.7. PUSH和POP

PUSH用于保存数据到Stack。

例如：

```asm
PUSH {R4}
```

可以简单理解：

```text
SP向低地址移动
R4保存到新的栈顶
```

POP用于从Stack恢复数据。

例如：

```asm
POP {R4}
```

Stack遵循：

```text
LIFO
Last In First Out
后进先出
```

例如：

```asm
PUSH {R4}
PUSH {LR}
```

那么恢复时：

```asm
POP {LR}
POP {R4}
```

最后压进去的LR最先取出来。


## 1.8. Caller-saved和Callee-saved

当前阶段先记：

```text
R0~R3、R12 -> Caller-saved
R4~R11     -> Callee-saved
```

### Caller-saved

例如A中：

```text
R0 = 10
```

A调用B后，B可以修改R0。

如果A调用B以后还需要原来的：

```text
R0 = 10
```

那么A自己负责提前保存。

所以：

```text
Caller-saved
-> 调用者负责保存
```

不是说调用者每次都必须保存。

只有：

```text
这个值调用之后还需要
```

才有必要保存。


### Callee-saved

例如A调用B之前：

```text
R4 = 100
```

B内部需要使用R4：

```text
R4 = 200
```

由于R4属于Callee-saved，因此B返回之前必须恢复：

```text
R4 = 100
```

可以采用：

```asm
PUSH {R4}

; B内部使用R4

POP {R4}
```

所以：

```text
Caller-saved -> 调用者如果需要旧值，自己保存

Callee-saved -> 被调用函数如果修改，必须恢复
```


## 1.9. 一个完整的简单调用过程

C代码：

```c
int foo(int a, int b)
{
    return a + b;
}

int x = foo(10, 20);
```

可以先建立下面这个模型：

```text
调用foo之前：

R0 = 10
R1 = 20

        |
        v

BL foo

PC -> foo
LR -> foo返回后继续执行的位置

        |
        v

foo内部：

ADD R0, R0, R1

R0 = 30

        |
        v

BX LR

        |
        v

返回调用者

R0 = 30
```

如果foo内部还要调用其他函数，就需要考虑：

```text
新的BL会不会覆盖当前LR
```

必要时先把LR保存到Stack。


## 1.10. Alignment

```text
对于 uint32_t = 4 byte

典型的4-byte aligned地址：
0x20000000
0x20000004
0x20000008
0x2000000C

而0x20000001不是4-byte aligned，
如果从0x20000001读取一个uint32_t，则需要访问：
0x20000001
0x20000002
0x20000003
0x20000004

这里的问题叫未对齐访问
```




## 1.11. 容易混淆的地方

### R0和LR

```text
R0 -> 参数 / 返回值
LR -> 返回地址相关信息
```

例如：

```asm
SUB R0, R0, R1
BX LR
```

计算结果在R0。

LR只是告诉CPU函数结束以后回哪里。


### SP

SP本身保存当前栈顶地址


### Stack顺序

* Stack不是先进先出，而是： 后进先出 LIFO


### Caller-saved

Caller-saved并不是说调用者每次调用函数之前都必须保存，而是如果调用之后还需要旧值，调用者才负责保存。



# 2 Memory Map与MMIO

![](./img/2.png)

## 2.1. Flash、SRAM和Peripheral

在MCU内部，CPU除了负责执行指令之外，还需要访问不同的存储区域和硬件模块。

可以先简单理解为：

```
Flash      -> 存放程序和常量
SRAM       -> 程序运行时保存变量、Stack等数据
Peripheral -> GPIO、UART、Timer、ADC等外设
```

### Flash

Flash主要用来保存程序。

程序烧录到MCU以后，一般就是存放在Flash中。Flash断电后数据不会丢失，所以重新上电之后程序仍然存在。

例如：

```
main()
AES()
各种函数代码
常量数据
```

编译成机器指令以后，一般都会放到Flash中。

### SRAM

SRAM主要用于程序运行过程中临时保存数据。

例如：

```
局部变量
全局变量
Stack
一些中间计算结果
```

SRAM可以快速读写，但是断电后数据会丢失。

例如：

```
uint32_t x = 10;
```

运行时`x`可能被放到SRAM的某个地址中。

### Peripheral

Peripheral指CPU周围的各种硬件外设，例如：

```
GPIO
UART
Timer
ADC
SPI
I2C
```

它们不是普通的数据存储区域，而是具有实际硬件功能的模块。

例如GPIO主要用来控制或者读取MCU引脚：

```
输出高电平
输出低电平
读取输入引脚状态
```

所以SRAM和Peripheral最主要的区别是：

```
SRAM
-> 保存程序运行时的数据

Peripheral
-> 控制或者读取硬件状态
```

例如向SRAM地址写入`1`，一般只是把某个内存位置改成`1`。

而向GPIO寄存器写入`1`，可能直接导致某个真实引脚输出高电平。


## 2.2. Memory Map

CPU访问Flash、SRAM和Peripheral时，本质上都是通过地址进行访问。

芯片会规定不同的地址范围分别对应什么区域，这种地址空间的划分就是Memory Map。

例如假设：

```
0x08000000 ~ 0x0807FFFF -> Flash

0x20000000 ~ 0x2001FFFF -> SRAM

0x40000000 ~ 0x4003FFFF -> Peripheral
```

那么：

```
0x08001234 -> Flash
0x20000100 -> SRAM
0x40020010 -> Peripheral
```

CPU本身并不会直接说：

```
我要访问SRAM
我要访问GPIO
```

CPU只知道：

```
我要访问某个地址
```

例如：

```
访问0x20000100
```

芯片内部根据Memory Map知道这个地址属于SRAM，因此把访问请求送到SRAM。

如果访问：

```
0x40020010
```

芯片发现这个地址属于Peripheral，就会把访问请求送到相应的外设。

所以可以简单理解为：

```
CPU
 |
 | 地址
 v
Memory Map
 |
 +-- Flash
 |
 +-- SRAM
 |
 +-- Peripheral
```


## 2.3. Load和Store

CPU访问地址时，最常见的操作可以分成两类：

```
Load  -> 从某个地址读取数据
Store -> 向某个地址写入数据
```

例如：

```
地址 -> CPU
```

属于Load。

而：

```
CPU -> 地址
```

属于Store。

例如从SRAM读取变量：

```
R0 = [0x20000100]
```

可以理解为Load。

而：

```
[0x20000100] = R0
```

可以理解为Store。

Peripheral也是一样。

例如从GPIO输入状态寄存器读取数据：

```
GPIO寄存器 -> CPU
```

属于Load。

而向GPIO输出寄存器写数据：

```
CPU -> GPIO寄存器
```

属于Store。

所以SRAM和Peripheral虽然作用不同，但从CPU访问的角度：

```
都是通过普通的Load / Store完成
```


## 2.4. MMIO

MMIO全称：

```
Memory-Mapped I/O
```

它的思路就是：

```
把外设寄存器映射到CPU的地址空间中
```

这样CPU访问外设时，就不需要专门设计一套GPIO、UART、Timer指令，而是继续使用普通的Load和Store。

例如假设：

```
GPIOA_ODR地址 = 0x40020014
```

其中ODR是：

```
Output Data Register
输出数据寄存器
```

假设：

```
bit0 -> PA0
bit1 -> PA1
bit2 -> PA2
bit3 -> PA3
```

CPU向：

```
0x40020014
```

写入：

```
0x00000008
```

因为：

```
0x08 = 0000 1000
```

所以：

```
bit3 = 1
```

如果PA3已经被配置为输出，那么PA3可能被拉高。

整个过程可以理解为：

```
CPU
 |
 | Store
 v
0x40020014
 |
 v
GPIOA_ODR
 |
 v
bit3 = 1
 |
 v
PA3输出高电平
```

因此CPU不需要一条专门的“GPIO写指令”。

只需要：

```
找到GPIO寄存器的地址
+
对这个地址执行Store
```


## 2.5. 外设寄存器

这里的“寄存器”和CPU内部的：

```
R0~R12
SP
LR
PC
```

不是一回事。

R0~R12属于CPU内部寄存器。

而GPIO、UART、Timer内部同样会有一些寄存器，用来控制这些硬件模块。

例如GPIO内部可能有：

```
MODER -> 配置GPIO输入/输出模式
IDR   -> Input Data Register，读取输入状态
ODR   -> Output Data Register，设置输出状态
```

这些寄存器一般都会被映射到Memory Map中的某些固定地址。

所以：

```
CPU寄存器
-> CPU自己计算时使用

外设寄存器
-> 控制或者读取外围硬件
```


## 2.6. 使用C指针访问硬件地址

假设：

```
GPIOA_ODR = 0x40020014
```

在C语言中可以写：

```
uint32_t *reg =
    (uint32_t *)0x40020014;
```

这里：

```
reg
```

保存的是地址：

```
0x40020014
```

而：

```
*reg
```

表示访问这个地址对应的32bit内容。

所以：

```
*reg = 0x00000008;
```

可以理解为：

```
向0x40020014写入0x00000008
```

从CPU角度就是一次Store。

如果这个地址对应GPIOA_ODR，并且：

```
bit3 -> PA3
```

那么：

```
0x08 = 0000 1000
```

就可能使PA3输出高电平。

普通指针和硬件寄存器指针在语法上其实没有太大区别。

例如普通变量：

```
uint32_t x = 10;
uint32_t *p = &x;

*p = 20;
```

这里：

```
p -> SRAM中的变量地址
*p -> 修改普通变量
```

而：

```
uint32_t *reg =
    (uint32_t *)0x40020014;
```

这里：

```
reg  -> 外设寄存器地址
*reg -> 访问硬件寄存器
```


## 2.7. volatile

访问硬件寄存器时，一般会看到：

```
volatile uint32_t *reg =
    (volatile uint32_t *)0x40020014;
```

这里的`volatile`主要是告诉编译器：

```
这个地址中的值可能在程序看不到的情况下发生变化
不要随便优化掉对它的访问
```

例如：

```
volatile uint32_t *status =
    (volatile uint32_t *)0x40020010;

while (*status == 0) {
}
```

如果`status`对应GPIO输入状态寄存器，那么即使C代码没有修改它，外部按钮也可能导致GPIO引脚状态发生变化，进而使寄存器的值发生变化。

如果没有`volatile`，编译器可能会认为：

```
程序中没人修改这个值
没必要每次循环都重新读取
```

从而只读取一次。

但对于硬件寄存器：

```
按钮按下
↓
引脚电平变化
↓
GPIO硬件状态变化
↓
寄存器内容变化
```

这种变化并不是C代码直接完成的。

所以这里需要`volatile`。

注意：

```
volatile主要约束编译器
```

不是告诉CPU进入什么特殊模式。

同时：

```
volatile != 原子操作
volatile != 线程安全
```


## 2.8. Read-Modify-Write

假设当前GPIO寄存器：

```
*reg = 0x00000005
```

低8位：

```
0000 0101
```

现在只想把bit3置1，同时保持其他bit不变，可以写：

```
*reg |= (1U << 3);
```

其中：

```
1U << 3
= 0000 1000
= 0x08
```

计算：

```
  0000 0101
| 0000 1000
-------------
  0000 1101
```

所以最终：

```
*reg = 0x0D
```

这一句可以大致分成三个步骤：

```
Load
↓
Modify
↓
Store
```

也就是：

```
Read-Modify-Write
```

简称：

```
RMW
```

如果直接写：

```
*reg = (1U << 3);
```

那么最终整个寄存器都会被覆盖成：

```
0000 1000
```

也就是：

```
0x08
```

原来其他bit的状态都会被覆盖。

所以：

```
*reg |= (1U << 3);
```

表示：

```
保留其他bit
只把bit3置1
```

而：

```
*reg = (1U << 3);
```

表示：

```
整个寄存器直接改成0x08
```


## 2.9. Base Address和Offset

看芯片手册时，经常不会直接给出每个寄存器的完整地址，而是给出：

```
Base Address
+
Register Offset
```

例如：

```
GPIOA Base Address = 0x40020000

MODER Offset = 0x00
IDR   Offset = 0x10
ODR   Offset = 0x14
```

Base Address可以理解为：

```
这个外设整组寄存器的起始地址
```

Offset表示：

```
某个具体寄存器相对于起始地址的偏移量
```

所以：

```
GPIOA_IDR
= 0x40020000 + 0x10
= 0x40020010
```

而：

```
GPIOA_ODR
= 0x40020000 + 0x14
= 0x40020014
```

以后看芯片手册时，一般就是通过：

```
Base Address + Offset
```

得到某个寄存器的完整地址。


## 2.10. 使用宏定义访问寄存器

可以先定义：

```
#define GPIOA_BASE      0x40020000U
#define GPIO_ODR_OFFSET 0x14U
```

然后：

```
#define GPIOA_ODR_ADDR \
    (GPIOA_BASE + GPIO_ODR_OFFSET)
```

所以：

```
GPIOA_ODR_ADDR = 0x40020014
```

进一步可以写：

```
#define GPIOA_ODR \
    (*(volatile uint32_t *)(GPIOA_BASE + GPIO_ODR_OFFSET))
```

这样：

```
GPIOA_ODR
```

本身就表示：

```
0x40020014这个地址对应的寄存器内容
```

因此可以直接写：

```
GPIOA_ODR = 0x08;
```

相当于：

```
*(volatile uint32_t *)0x40020014 = 0x08;
```

如果想只把bit5置1：

```
GPIOA_ODR |= (1U << 5);
```

其中：

```
1U << 5
= 0x20
```

这句话属于RMW：

```
读取GPIOA_ODR
↓
bit5置1
↓
写回GPIOA_ODR
```



# 4 函数调用、Stack和ABI

## 4.1. Stack Frame

前面已经知道：

```text
SP -> Stack Pointer
```

SP是CPU中的一个寄存器，保存当前栈顶地址。

函数执行过程中，除了CPU寄存器以外，有时还需要保存：

```text
LR
Callee-saved寄存器
局部变量
临时数据
```

函数会在Stack中划出一块属于自己的临时空间，这块空间可以理解为：

```text
Stack Frame
栈帧
```

例如函数执行前：

```text
SP = 0x20001000
```

如果执行：

```asm
SUB SP, SP, #16
```

则：

```text
SP = 0x20001000 - 0x10
   = 0x20000FF0
```

也就是给当前函数划出了16 byte的Stack空间。

函数返回前需要：

```asm
ADD SP, SP, #16
```

使：

```text
SP = 0x20001000
```

恢复到进入函数之前的位置。

所以可以简单理解为：

```text
SUB SP -> 分配栈空间

ADD SP -> 释放栈空间
```


## 4.2. Stack的增长方向

Cortex-M中常见的Stack向低地址增长。

例如：

```text
初始：

SP = 0x20001000
```

执行：

```asm
PUSH {R4, LR}
```

R4和LR都是32bit：

```text
4 byte + 4 byte = 8 byte
```

所以：

```text
SP = 0x20001000 - 8
   = 0x20000FF8
```

如果继续：

```asm
SUB SP, SP, #16
```

则：

```text
SP = 0x20000FF8 - 0x10
   = 0x20000FE8
```

可以表示成：

```text
高地址

0x20001000   <- 进入函数前的SP
    |
    | 保存R4、LR       8 byte
    |
0x20000FF8
    |
    | 局部变量空间     16 byte
    |
0x20000FE8   <- 当前SP

低地址
```

所以：

```text
PUSH / 分配空间
-> SP向低地址移动

POP / 释放空间
-> SP向高地址恢复
```

Stack遵循：

```text
LIFO
Last In First Out
后进先出
```


## 4.3. SP和Stack不是一个东西

这里比较容易混淆。

```text
SP
-> CPU内部的寄存器

Stack
-> 一块内存区域
-> 一般位于SRAM
```

例如：

```text
CPU内部：

SP = 0x20000FF0
```

表示：

```text
当前栈顶位于内存地址0x20000FF0
```

真正的Stack数据，例如：

```text
局部变量
保存的LR
保存的R4
临时数据
```

一般存放在SRAM中。

可以理解为：

```text
CPU
+------------------+
| SP = 0x20000FF0  |
+---------+--------+
          |
          | SP保存地址
          v

SRAM

0x20001000
    |
    | Stack
    |
0x20000FF0  <- SP当前指向的位置
```

因此：

```text
SP != Stack
```

更准确地说：

```text
SP保存Stack当前栈顶的地址
```


## 4.4. Memory[address]

学习汇编时使用：

```text
Memory[0x20000FF0] = 10
```

只是为了方便表示：

```text
地址0x20000FF0中保存的数据是10
```

这里的`Memory[]`不是C语言语法，也不是CPU中的一个模块。

例如：

```c
uint32_t *p = (uint32_t *)0x20000FF0;
```

那么概念上：

```text
*p
```

就是访问：

```text
Memory[0x20000FF0]
```

也就是：

```text
Memory[address]
≈
*pointer
```


## 4.5. LDR和STR

ARM汇编中常见：

```asm
LDR
STR
```

### LDR

LDR可以先理解为：

```text
Load Register
```

方向：

```text
Memory -> CPU Register
```

例如：

```asm
LDR R0, [SP, #0]
```

假设：

```text
SP = 0x20000FF0
Memory[0x20000FF0] = 10
```

则执行后：

```text
R0 = 10
```

再例如：

```asm
LDR R1, [SP, #4]
```

如果：

```text
SP = 0x20000FF0
```

那么访问地址：

```text
SP + 4
= 0x20000FF4
```

如果：

```text
Memory[0x20000FF4] = 20
```

执行后：

```text
R1 = 20
```


### STR

STR可以先理解为：

```text
Store Register
```

方向：

```text
CPU Register -> Memory
```

例如：

```asm
STR R2, [SP, #8]
```

假设：

```text
SP = 0x20000FF0
R2 = 0x33
```

访问地址：

```text
SP + 8
= 0x20000FF8
```

执行后：

```text
Memory[0x20000FF8] = 0x33
```

所以可以简单记：

```text
LDR -> Memory -> Register

STR -> Register -> Memory
```


## 4.6. 为什么使用[SP, #offset]

例如：

```asm
LDR R0, [SP, #4]
```

这里：

```text
SP
```

作为基准地址。

而：

```text
#4
```

表示Offset。

所以：

```text
最终访问地址 = SP + Offset
```

这和前面GPIO寄存器中的：

```text
Base Address + Register Offset
```

思路是一样的。

例如：

```text
GPIOA_BASE + 0x14
```

得到ODR地址。

这里：

```text
SP + 4
```

得到Stack中某个数据的位置。


## 4.7. Caller-saved和Callee-saved

ABI会把寄存器分成两类。

当前阶段先记：

```text
R0~R3、R12
-> Caller-saved

R4~R11
-> Callee-saved
```


### Caller-saved

Caller-saved表示：

```text
调用者如果在函数调用以后还需要原来的值
需要自己提前保存
```

例如：

```text
A中：

R0 = 10
```

A调用B：

```text
A -> B
```

B可以修改：

```text
R0 = 100
```

如果A调用B之后还需要原来的：

```text
R0 = 10
```

那么A负责保存。


### Callee-saved

Callee-saved表示：

```text
被调用函数如果修改这个寄存器
必须在返回调用者之前恢复
```

例如：

```text
A调用B之前：

R4 = 100
```

B内部需要：

```text
R4 = 10
```

那么B可以先：

```asm
PUSH {R4}
```

保存。

返回前：

```asm
POP {R4}
```

恢复：

```text
R4 = 100
```

因此：

```text
Caller-saved
-> Caller负责旧值

Callee-saved
-> Callee负责恢复
```


## 4.8. 为什么不全部使用Caller-saved

如果所有寄存器都是Caller-saved：

```text
被调用函数可以随意修改所有寄存器
```

那么调用者只要有很多值需要跨函数调用保留，就需要频繁：

```asm
PUSH ...
BL function
POP ...
```

例如：

```text
A
|
+-- B()
+-- C()
+-- D()
+-- E()
```

如果A有很多中间值需要一直保存，那么每次调用其他函数之前都需要保存大量寄存器。

这会增加：

```text
函数调用开销
Stack使用
内存访问次数
执行时间
```


## 4.9. 为什么不全部使用Callee-saved

反过来，如果所有寄存器都是Callee-saved：

```text
被调用函数只要修改寄存器
就必须保存和恢复
```

例如一个很小的函数内部使用：

```text
R4
R5
R6
```

即使调用者根本不关心这些寄存器原来的值，被调用函数也可能需要：

```asm
PUSH {R4, R5, R6}

; function body

POP {R4, R5, R6}
```

这样每个小函数都会产生额外的：

```text
PUSH
POP
Stack访问
```

所以ABI采用Caller-saved和Callee-saved混合的方式。

可以简单理解为：

```text
Caller-saved
-> 更适合临时计算、参数、返回值

Callee-saved
-> 更适合保存需要跨函数调用保持的数据
```


## 4.10. 为什么PUSH {R4, LR}

经常可以看到：

```asm
PUSH {R4, LR}
```

这里保存两个东西。

### 保存R4

因为：

```text
R4 -> Callee-saved
```

如果当前函数准备修改R4，那么必须保存调用者原来的R4。

### 保存LR

假设：

```text
A -> B -> C
```

A调用B时：

```text
LR = B以后返回A的位置
```

但是B继续执行：

```asm
BL C
```

新的`BL`会修改LR：

```text
LR = C以后返回B的位置
```

这样B原来的返回地址会被覆盖。

所以B可以在调用C之前：

```asm
PUSH {LR}
```

保存原来的返回地址。

因此：

```asm
PUSH {R4, LR}
```

可以理解为：

```text
保存Callee-saved寄存器
+
保存当前函数的返回地址
```


## 4.11. BX LR

`BX`不是Base Address。

BX是一条ARM跳转指令：

```text
Branch and Exchange
```

当前阶段可以简单理解为：

```asm
BX LR
```

就是：

```text
跳转到LR保存的地址
```

也可以粗略表示：

```text
PC <- LR
```

由于LR通常保存函数返回地址，所以：

```asm
BX LR
```

常用于函数返回。


## 4.12. POP {R4, PC}

之前可以采用：

```asm
POP {R4, LR}
BX LR
```

过程是：

```text
恢复R4
恢复LR
再跳转到LR
```

另一种常见形式：

```asm
POP {R4, PC}
```

这里会：

```text
原来保存的R4
-> 恢复到R4

原来保存的返回地址
-> 直接恢复到PC
```

PC决定CPU下一条指令从哪里执行。

所以把返回地址直接装入PC以后：

```text
CPU直接返回调用者
```

因此：

```asm
POP {R4, LR}
BX LR
```

和：

```asm
POP {R4, PC}
```

都可以完成函数返回。


## 4.13. Prologue和Epilogue

一个函数经常可以看到：

```asm
foo:
    PUSH {R4, LR}
    SUB  SP, SP, #16

    ; function body

    ADD  SP, SP, #16
    POP  {R4, PC}
```

可以分成：

```text
Prologue
Body
Epilogue
```


### Prologue

例如：

```asm
PUSH {R4, LR}
SUB  SP, SP, #16
```

主要用于：

```text
保存需要恢复的寄存器
保存返回地址
划分当前函数的Stack Frame
```


### Body

```text
函数真正执行的代码
```


### Epilogue

例如：

```asm
ADD SP, SP, #16
POP {R4, PC}
```

主要用于：

```text
释放局部Stack空间
恢复寄存器
返回调用者
```


## 4.14. 一个完整的Stack变化过程

假设进入函数前：

```text
SP = 0x20001000
```

函数：

```asm
foo:
    PUSH {R4, LR}
    SUB  SP, SP, #8

    ; body

    ADD  SP, SP, #8
    POP  {R4, PC}
```

首先：

```asm
PUSH {R4, LR}
```

使用8 byte：

```text
SP = 0x20000FF8
```

然后：

```asm
SUB SP, SP, #8
```

继续使用8 byte：

```text
SP = 0x20000FF0
```

所以函数当前一共使用：

```text
8 + 8 = 16 byte
```

函数返回前：

```asm
ADD SP, SP, #8
```

得到：

```text
SP = 0x20000FF8
```

再：

```asm
POP {R4, PC}
```

最后：

```text
SP = 0x20001000
```

恢复进入函数之前的SP。


## 4.15. 参数超过4个时

当前使用的简化ABI规则：

```text
第1个参数 -> R0
第2个参数 -> R1
第3个参数 -> R2
第4个参数 -> R3
```

例如：

```c
int foo(
    int a,
    int b,
    int c,
    int d,
    int e,
    int f
);
```

可以先理解为：

```text
a -> R0
b -> R1
c -> R2
d -> R3

e、f -> Stack
```

不能简单继续：

```text
e -> R4
f -> R5
```

因为：

```text
R0~R3
```

是ABI规定的主要参数寄存器。

而：

```text
R4~R11
```

属于Callee-saved寄存器，有自己的保存规则。


## 4.16. Frame Pointer

SP在函数执行过程中可能发生变化。

例如：

```asm
PUSH {R4, LR}
SUB  SP, SP, #16
```

后面如果又：

```asm
PUSH {R5}
```

SP还会继续变化。

因此有些情况下会使用一个相对稳定的寄存器作为当前Stack Frame的参考位置：

```text
Frame Pointer
FP
```

可以简单理解为：

```text
SP
-> 当前栈顶
-> 可能动态变化

FP
-> 当前函数Stack Frame的稳定参考地址
```

例如：

```asm
LDR R0, [FP, #8]
```

表示：

```text
访问地址：

FP + 8
```

并从这个内存地址读取数据到R0。

FP本身和SP一样，也是CPU中的寄存器。

但：

```text
Stack Frame
```

本身仍然位于SRAM中。


## 4.17. 完整函数示例

假设：

```text
调用foo之前：

R0 = 10
R4 = 100
SP = 0x20001000
```

执行：

```asm
foo:
    PUSH {R4, LR}
    SUB  SP, SP, #8

    STR  R0, [SP, #0]
    LDR  R4, [SP, #0]
    ADD  R4, R4, #5
    MOV  R0, R4

    ADD  SP, SP, #8
    POP  {R4, PC}
```

第一步：

```asm
PUSH {R4, LR}
```

得到：

```text
SP = 0x20000FF8
```

并保存：

```text
R4原来的值100
LR中的返回地址
```

然后：

```asm
SUB SP, SP, #8
```

得到：

```text
SP = 0x20000FF0
```

接下来：

```asm
STR R0, [SP, #0]
```

由于：

```text
R0 = 10
```

所以：

```text
Memory[0x20000FF0] = 10
```

然后：

```asm
LDR R4, [SP, #0]
```

得到：

```text
R4 = 10
```

继续：

```asm
ADD R4, R4, #5
```

得到：

```text
R4 = 15
```

然后：

```asm
MOV R0, R4
```

得到：

```text
R0 = 15
```

因为R0是返回值寄存器，所以：

```text
foo最终准备返回15
```

最后：

```asm
ADD SP, SP, #8
```

恢复：

```text
SP = 0x20000FF8
```

再：

```asm
POP {R4, PC}
```

恢复：

```text
R4 = 100
SP = 0x20001000
PC = 返回调用者的位置
```

最终：

```text
R0 = 15
R4 = 100
SP = 0x20001000
```

也就是：

```text
返回值 = 15

调用者原来的R4没有被破坏

Stack也恢复到了进入foo之前的状态
```


## 4.18. 今天容易混淆的地方

### SP和Stack

```text
SP
-> CPU中的寄存器
-> 保存栈顶地址

Stack
-> SRAM中的一块内存区域
```


### LDR和STR

```text
LDR
-> Memory -> Register

STR
-> Register -> Memory
```


### Caller-saved和Callee-saved

```text
R0~R3、R12
-> Caller-saved

R4~R11
-> Callee-saved
```

Caller-saved：

```text
调用者以后还需要旧值
-> 调用者自己保存
```

Callee-saved：

```text
被调用函数修改了寄存器
-> 被调用函数负责恢复
```


### BX LR

```text
BX
-> 跳转指令

LR
-> 保存返回地址

BX LR
-> 跳转到LR保存的返回位置
```


### POP {R4, PC}

不是：

```text
先恢复LR
然后再把LR复制给PC
```

而是：

```text
从Stack中取出原来保存的返回地址
直接装入PC
```

所以可以直接返回调用者。


### SUB SP和ADD SP

```text
SUB SP, SP, #n
-> 分配Stack空间

ADD SP, SP, #n
-> 释放Stack空间
```

Stack整体大小并没有因为函数调用真的发生改变。

更准确的说法是：

```text
函数临时占用了一部分Stack
返回时再释放
```


## 4.19. 今天的整体关系

```text
函数被调用
↓
参数通过R0~R3 / Stack传递
↓
Prologue
↓
保存R4、LR等寄存器
↓
SP向低地址移动
↓
建立Stack Frame
↓
LDR / STR访问Stack中的数据
↓
执行函数主体
↓
结果放入R0
↓
Epilogue
↓
释放Stack Frame
↓
恢复Callee-saved寄存器
↓
恢复返回地址到PC
↓
返回调用者
```

到这里，可以把之前学过的几个模块连起来：

```text
ABI
↓
规定参数、返回值、寄存器保存规则

SP / Stack
↓
为函数保存现场和局部数据

LDR / STR
↓
CPU寄存器和SRAM之间传递数据

LR / PC
↓
完成函数调用和返回
```

## Interrupt与NVIC

# 5 Interrupt与NVIC

## 5.1. Polling和Interrupt

在嵌入式系统中，CPU经常需要处理一些外部事件，例如：

```text
按钮被按下
UART收到数据
Timer计时结束
ADC转换完成
```

一种方法是让CPU不断检查这些事件有没有发生，这种方式叫：

```text
Polling
轮询
```

例如：

```c
while (1)
{
    if (button_pressed()) {
        handle_button();
    }

    if (uart_has_data()) {
        handle_uart();
    }
}
```

这种方式的问题是，即使事件没有发生，CPU也会不断检查。

例如UART很久才收到一次数据，但是CPU一直执行：

```text
有数据吗？
有数据吗？
有数据吗？
```

会浪费CPU执行时间。

另一种方式是：

```text
Interrupt
中断
```

中断的思想是：

```text
CPU平时正常执行程序
↓
外设事件发生
↓
硬件通知CPU
↓
CPU暂时停止当前程序
↓
处理中断
↓
处理结束
↓
回到原程序继续执行
```

所以：

```text
Polling
-> CPU主动检查事件

Interrupt
-> 事件发生后硬件主动通知CPU
```


## 5.2. ISR

ISR全称：

```text
Interrupt Service Routine
```

也就是：

```text
中断服务程序
```

也经常叫：

```text
Interrupt Handler
```

例如：

```c
void UART_IRQHandler(void)
{
    // handle UART interrupt
}
```

其中：

```text
IRQ
```

全称：

```text
Interrupt Request
```

表示：

```text
中断请求
```

所以要区分：

```text
IRQ
-> 中断请求

ISR
-> 真正处理中断的函数
```

例如：

```text
UART收到数据
↓
UART产生IRQ
↓
CPU响应
↓
执行UART_IRQHandler()
```

其中：

```text
UART IRQ
-> 请求

UART_IRQHandler()
-> ISR
```


## 5.3. UART是什么

UART全称：

```text
Universal Asynchronous Receiver/Transmitter
```

中文一般叫：

```text
通用异步收发器
```

UART属于MCU中的：

```text
Peripheral
外设
```

主要用于串口通信。

例如：

```text
PC
↓
USB转串口
↓
MCU UART
```

PC可以向MCU发送：

```text
字符
命令
明文
密文
调试信息
```

UART收到数据以后，可以使用Polling：

```text
CPU不断检查UART有没有收到数据
```

也可以使用Interrupt：

```text
UART收到数据
↓
产生IRQ
↓
CPU进入UART ISR
```


## 5.4. 中断执行过程

假设CPU正在执行main：

```text
Instruction A
Instruction B
Instruction C
Instruction D
```

在B执行完成以后发生中断：

```text
Instruction A
Instruction B
↓
Interrupt
↓
ISR
↓
Return from interrupt
↓
Instruction C
Instruction D
```

所以中断不是结束原来的程序。

而是：

```text
暂时打断
↓
执行ISR
↓
再回来继续执行
```


## 5.5. 为什么中断需要保存现场

假设main正在执行：

```text
R0 = 10
R1 = 20
R2 = 30
PC = main当前执行位置
```

这时突然发生UART中断。

ISR内部也可能使用：

```text
R0
R1
R2
R3
...
```

例如：

```text
中断前：

R0 = 10
```

ISR中：

```text
R0 = 100
```

如果ISR执行完以后直接返回，而没有恢复R0，那么main原来的计算状态就被破坏。

所以进入中断之前需要保存：

```text
CPU Context
CPU现场
```

可以理解为：

```text
当前程序运行所需要的一组CPU状态
```

例如：

```text
R0
R1
R2
R3
R12
LR
PC
xPSR
```

Cortex-M进入异常时，硬件会自动保存一部分基本现场。


## 5.6. Exception Stack Frame

Cortex-M发生异常或中断时，硬件通常会自动把一部分寄存器压入Stack：

```text
R0
R1
R2
R3
R12
LR
PC
xPSR
```

这部分可以称为：

```text
Exception Stack Frame
异常栈帧
```

过程可以简单理解为：

```text
中断发生
↓
CPU自动保存现场
↓
现场被压入Stack
↓
执行ISR
↓
ISR结束
↓
恢复现场
↓
继续执行原程序
```

这里仍然要注意：

```text
SP
-> CPU内部寄存器

Stack
-> SRAM中的内存区域
```

所以：

```text
CPU中的寄存器
↓
压入Stack
↓
数据实际存放在SRAM中
```


## 5.7. 为什么PC必须保存

PC决定：

```text
CPU接下来去哪里执行
```

中断发生之前：

```text
PC -> main中的某个位置
```

进入ISR之后：

```text
PC -> ISR地址
```

所以如果不保存原来的PC：

```text
ISR执行完以后
CPU就不知道原来的程序应该从哪里继续
```

因此PC必须属于中断现场的一部分。

更准确地说：

```text
PC must be saved because it indicates where execution should resume after the interrupt.
```


## 5.8. Vector Table

中断发生以后，CPU还需要知道：

```text
应该跳到哪个ISR？
```

Cortex-M通过：

```text
Vector Table
向量表
```

来完成这个过程。

Vector Table可以理解成：

```text
异常和中断处理函数入口地址表
```

例如：

```text
Vector Table

Entry 0 -> Initial SP
Entry 1 -> Reset_Handler
Entry 2 -> NMI_Handler
Entry 3 -> HardFault_Handler
...
Entry n -> UART_IRQHandler
Entry m -> Timer_IRQHandler
```

UART发生中断以后：

```text
UART IRQ
↓
CPU根据中断编号
↓
找到Vector Table对应条目
↓
读取UART_IRQHandler地址
↓
PC跳到这个地址
↓
执行UART ISR
```

所以：

```text
Vector Table
-> 保存各种异常和中断Handler入口地址
```

其中第一个Entry通常保存：

```text
初始SP的值
```


## 5.9. NVIC

NVIC全称：

```text
Nested Vectored Interrupt Controller
```

中文一般叫：

```text
嵌套向量中断控制器
```

NVIC是Cortex-M中负责管理中断的硬件模块。

它主要负责：

```text
Enable / Disable
Priority
Pending
Active
```

也就是：

```text
这个中断是否允许被响应
这个中断是否已经发生
哪个中断优先级更高
当前哪个中断正在执行
```


## 5.10. Enable和Disable

假设UART产生IRQ：

```text
UART
↓
IRQ
↓
NVIC
```

如果：

```text
UART IRQ = Enabled
```

那么CPU可以响应这个中断。

如果：

```text
UART IRQ = Disabled
```

那么CPU不会立即进入：

```text
UART_IRQHandler()
```

所以：

```text
外设产生IRQ
!=
CPU一定会执行ISR
```

还要看：

```text
NVIC Enable状态
当前中断屏蔽状态
其他更高优先级中断
```


## 5.11. Pending

Pending表示：

```text
中断请求已经发生
但是对应ISR还没有开始执行
```

例如：

```text
Timer ISR正在执行
↓
UART IRQ到来
↓
UART优先级较低
↓
UART不能立即执行
↓
UART进入Pending状态
```

可以简单理解成：

```text
已经请求
但是还在等待
```

比如：

```text
“我已经举手了，但是还没轮到我”
```


## 5.12. Active

Active表示：

```text
对应ISR正在执行
```

例如：

```text
UART IRQ发生
↓
UART Pending
↓
CPU开始执行UART_IRQHandler()
↓
UART Active
```

可以简单记：

```text
Pending
-> 已经请求，还没执行

Active
-> ISR正在执行
```


## 5.13. Disabled中断也可能Pending

如果：

```text
UART IRQ到来
```

但是UART中断在NVIC里：

```text
Disabled
```

那么CPU不会立即执行UART ISR。

但是这个IRQ仍然可能：

```text
Pending
```

以后如果：

```text
UART被重新Enable
+
Pending仍然存在
+
没有更高优先级事件阻挡
```

CPU可能继续执行：

```text
UART_IRQHandler()
```


## 5.14. Interrupt Priority

NVIC可以为不同中断配置Priority。

例如：

```text
Timer priority = 1
UART priority  = 3
GPIO priority  = 5
```

在很多Cortex-M系统中：

```text
优先级数字越小
-> 优先级越高
```

所以：

```text
Timer priority = 1
-> Highest

UART priority = 3

GPIO priority = 5
-> Lowest
```

这个规则容易记反，需要注意。


## 5.15. Preemption

Preemption可以理解为：

```text
抢占
```

当一个高优先级中断发生时，可以打断当前正在执行的低优先级ISR。

例如：

```text
UART priority = 3
Timer priority = 1
```

CPU正在执行：

```text
UART ISR
```

Timer IRQ到来：

```text
UART ISR
↓
Timer IRQ
↓
Timer优先级更高
↓
UART ISR暂停
↓
Timer ISR开始执行
↓
Timer ISR结束
↓
继续UART ISR
```

这里Timer对UART的行为叫：

```text
Preemption
```


## 5.16. Nested Interrupt

Nested Interrupt表示：

```text
中断嵌套
```

不是简单的“多个中断同时存在”。

而是：

```text
一个ISR正在执行
↓
更高优先级中断到来
↓
当前ISR被暂停
↓
执行新的ISR
↓
新ISR结束
↓
继续原来的ISR
```

例如：

```text
main
↓
UART ISR
↓
Timer IRQ
↓
Timer ISR
↓
Timer ISR结束
↓
继续UART ISR
↓
UART ISR结束
↓
返回main
```

这就是：

```text
Nested Interrupt
```


## 5.17. 多个中断同时发生

假设：

```text
Timer priority = 1
UART priority  = 3
GPIO priority  = 5
```

CPU正在执行UART ISR。

此时：

```text
Timer IRQ
GPIO IRQ
```

几乎同时发生。

可能的过程：

```text
UART ISR
↓
Timer IRQ到来
↓
Timer抢占UART
↓
Timer ISR Active
↓
GPIO IRQ到来
↓
GPIO Pending
↓
Timer ISR结束
↓
继续UART ISR
↓
UART ISR结束
↓
处理GPIO ISR
```

这里：

```text
UART
-> 原来已经Active，只是暂时被抢占

Timer
-> 当前Active

GPIO
-> Pending
```


## 5.18. 为什么ISR应该尽量短

ISR执行期间，CPU正在处理这个中断。

如果ISR里面做大量耗时操作：

```c
void TIM_IRQHandler(void)
{
    huge_calculation();
    printf(...);
    process_large_buffer();
}
```

可能导致：

```text
CPU长时间停留在ISR
↓
main无法继续
↓
其他低优先级IRQ持续Pending
↓
系统响应变慢
```

所以ISR通常要求：

```text
尽量短
尽量快
只做必须立即完成的事情
```


## 5.19. ISR和main之间使用Flag

一种常见做法是：

```c
volatile uint8_t uart_ready = 0;

void UART_IRQHandler(void)
{
    uart_ready = 1;

    // clear interrupt flag
}
```

然后main：

```c
int main(void)
{
    while (1)
    {
        if (uart_ready != 0U) {
            uart_ready = 0;
            process_uart_data();
        }
    }
}
```

这里ISR只做：

```text
设置flag
清Interrupt Flag
尽快返回
```

耗时的：

```text
process_uart_data()
```

放到main中处理。

所以：

```text
uart_ready
```

的作用是：

```text
在ISR和main之间传递“UART事件已经发生”的状态
```

而不是表示：

```text
中断是否正在执行
```


## 5.20. volatile和ISR共享变量

例如：

```c
volatile uint8_t uart_ready = 0;
```

这里使用`volatile`的原因是：

```text
uart_ready可能被ISR异步修改
```

main代码本身可能没有直接修改：

```text
uart_ready = 1
```

但是ISR可能随时执行：

```text
UART_IRQHandler
↓
uart_ready = 1
```

所以需要告诉编译器：

```text
这个变量可能在当前代码流程之外发生变化
不要把对它的访问优化掉
```

注意：

```text
volatile
-> 约束编译器

volatile
!= CPU特殊行为

volatile
!= 原子操作

volatile
!= 线程安全
```


## 5.21. Interrupt Flag

很多Peripheral发生中断以后，会在硬件寄存器中留下：

```text
Interrupt Flag = 1
```

ISR处理完成后，通常需要根据芯片手册：

```text
清除Interrupt Flag
```

否则可能出现：

```text
ISR执行完成
↓
退出ISR
↓
Interrupt Flag仍然为1
↓
硬件仍然认为中断条件存在
↓
CPU再次进入ISR
```

所以ISR中常见：

```text
处理事件
↓
清Interrupt Flag
↓
退出ISR
```

不同硬件的Flag清除方式可能不同，例如：

```text
写0清除
写1清除
读取某个寄存器后自动清除
```

具体必须看对应芯片的Reference Manual。


## 5.22. 恢复Context和清Interrupt Flag不是一回事

这两个比较容易混淆。

### 恢复Context

作用是：

```text
恢复被中断程序的CPU状态
```

例如：

```text
R0
R1
PC
xPSR
...
```

目的：

```text
让原程序能够继续正确执行
```


### 清Interrupt Flag

作用是：

```text
清除外设的中断条件
```

目的：

```text
防止退出ISR以后马上再次进入相同中断
```

所以：

```text
恢复Context
-> 恢复程序执行状态

清Interrupt Flag
-> 清除硬件中断状态
```


## 5.23. 中断完整执行流程

可以先把整个过程理解成：

```text
Peripheral发生事件
↓
产生IRQ
↓
NVIC收到IRQ
↓
检查Enable
↓
检查Priority
↓
IRQ可能进入Pending
↓
CPU决定响应
↓
硬件自动保存部分Context到Stack
↓
通过Vector Table找到ISR地址
↓
PC跳到ISR
↓
ISR变成Active
↓
执行ISR
↓
清Interrupt Flag
↓
ISR结束
↓
CPU恢复Context
↓
PC恢复原程序位置
↓
继续执行原程序
```


## 5.24. 与之前知识的联系

### 与Memory Map的联系

UART、GPIO、Timer都属于：

```text
Peripheral
```

它们的控制寄存器通过：

```text
MMIO
```

映射到CPU地址空间。

CPU通过：

```text
Load / Store
```

访问这些硬件寄存器。


### 与Stack的联系

进入中断时：

```text
CPU Context
↓
压入Stack
```

Stack通常位于：

```text
SRAM
```

而SP仍然是：

```text
CPU内部寄存器
```


### 与PC的联系

进入ISR：

```text
PC -> ISR地址
```

ISR结束：

```text
恢复原来的PC
↓
继续执行原程序
```


### 与volatile的联系

Peripheral寄存器：

```text
volatile
```

因为硬件可能异步改变状态。

ISR和main共享的flag：

```text
volatile
```

因为ISR可能异步修改变量。


## 5.25. 容易混淆的地方

### IRQ和ISR

```text
IRQ
-> Interrupt Request
-> 中断请求

ISR
-> Interrupt Service Routine
-> 中断处理函数
```

不能写成：

```text
IRQ是中断函数
```

正确应该是：

```text
IRQ是请求
ISR是函数
```


### Pending和Active

```text
Pending
-> IRQ已经发生，但ISR还没开始执行

Active
-> ISR正在执行
```


### UART是什么

```text
UART
-> Peripheral
-> 串口通信外设
```

不是：

```text
UART = 中断
```

UART只是可以产生中断的一个硬件模块。


### ISR为什么保存R0/R1

不能说：

```text
因为R0、R1是Callee-saved
```

实际上：

```text
R0~R3 -> Caller-saved
```

中断保存这些寄存器的原因是：

```text
ISR是异步打断当前程序
必须保存被中断程序的CPU现场
```


### volatile约束谁

不是：

```text
告诉CPU不要优化
```

而是：

```text
告诉编译器不要错误优化对这个变量的访问
```


### PC保存的原因

PC不是：

```text
下一个函数的地址
```

更准确是：

```text
当前程序执行位置相关的信息
```

保存PC是为了：

```text
ISR结束后知道原程序应该从哪里继续
```


## 5.26. 今天的整体关系

```text
GPIO / UART / Timer
↓
Peripheral
↓
硬件事件发生
↓
IRQ
↓
NVIC
↓
Enable / Priority / Pending
↓
CPU保存Context
↓
Stack
↓
Vector Table
↓
ISR
↓
Active
↓
清Interrupt Flag
↓
恢复Context
↓
继续原程序
```

目前可以把Week2前几天的内容串起来：

```text
Memory Map
↓
Peripheral
↓
GPIO / UART / Timer
↓
MMIO
↓
Load / Store
↓
IRQ
↓
NVIC
↓
ISR
↓
Stack / Context
↓
恢复原程序
```
