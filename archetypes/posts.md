---
title: {{ replace .TranslationBaseName "-" " " | title }}
subtitle:
date: {{ .Date }}
slug: {{ substr .File.UniqueID 0 7 }}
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