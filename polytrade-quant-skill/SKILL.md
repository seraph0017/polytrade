---
name: polytrade-ai
description: Use when querying Polymarket account data, analyzing markets, generating paper-trading strategy drafts, or monitoring market events through the Polytrade project.
---

# Polytrade AI 量化交易助手

基于自然语言的 Polymarket 智能量化交易系统。支持文字创建策略草案、市场分析和事件监控。默认使用模拟盘；实盘动作必须单独审核确认。

---

## 核心能力

### 1. 自然语言策略创建
用户可以用日常语言描述策略，系统自动生成可执行代码。

**支持的策略类型**：
- 到期套利 (Expiry Arbitrage)
- 跨市场套利 (Cross-market Arbitrage)
- 做市策略 (Market Making)
- 事件驱动 (Event-Driven)
- 聪明钱跟单 (Copy Trading)
- 自定义策略 (Custom)

**输入示例**：
- "监控24小时内到期的市场，赔率大于0.9就买入"
- "跟单这个地址 0x1234... 的交易，滑点不超过5%"
- "当成交量突然放大2倍且赔率偏离均值15%时入场"

### 2. 智能市场分析
- 实时赔率趋势分析
- 成交量异常检测
- 流动性评估
- 事件影响预测

### 3. 账户智能管理
- 自然语言查询持仓/盈亏
- 策略 performance 分析
- 风险暴露报告
- 自动化仓位调整建议

### 4. 事件监控与提醒
- Twitter/X 实时监控
- 新闻快讯抓取
- 大额交易预警
- 策略执行通知

---

## 命令列表

### 策略管理
- `/polytrade create <描述>` - 创建新策略
- `/polytrade list` - 列出所有策略
- `/polytrade start <策略名>` - 启动策略
- `/polytrade stop <策略名>` - 停止策略
- `/polytrade status <策略名>` - 查看策略状态

### 账户查询
- `/polytrade balance` - 查看账户余额
- `/polytrade positions` - 查看持仓
- `/polytrade pnl [时间范围]` - 查看盈亏
- `/polytrade history [N条]` - 交易历史

### 市场分析
- `/polytrade analyze <市场名/ID>` - 分析特定市场
- `/polytrade scan` - 扫描套利机会
- `/polytrade watch <市场名>` - 添加监控

### 事件监控
- `/polytrade events` - 查看最近事件
- `/polytrade alerts` - 查看提醒设置

---

## 输出格式

### 策略创建成功
```
✅ 策略已生成: [策略名]

📋 策略逻辑:
   [自然语言描述]

🔧 技术参数:
   - 扫描频率: X秒
   - 仓位上限: $X
   - 止损阈值: X%

📊 回测预估:
   - 预期年化: X%
   - 最大回撤: X%
   - 胜率: X%

⚡ 操作: [立即启动] [查看代码] [修改参数]
```

### 市场分析结果
```
📈 市场分析: [市场名称]

当前状态:
   - 赔率: Yes X% / No Y%
   - 24h成交量: $X
   - 流动性评分: X/10

AI洞察:
   [分析结论]

信号:
   [买入/卖出/观望] 置信度: X%

相关事件:
   - [事件1] 影响: [正面/负面]
   - [事件2] 影响: [正面/负面]
```

### 账户报告
```
💰 账户概览 (截至 HH:MM)

资产:
   - USDC余额: $X
   - 持仓市值: $X
   - 总资产: $X

今日盈亏:
   - 已实现: +$X (+X%)
   - 未实现: +$X (+X%)

持仓TOP3:
   1. [市场名] $X (盈亏: +$X)
   2. [市场名] $X (盈亏: -$X)
   3. [市场名] $X (盈亏: +$X)

活跃策略: X个
```

---

## 安全与风控

- 所有交易操作需二次确认
- 支持模拟盘模式（默认开启）
- 单日亏损限制自动熔断
- API密钥本地加密存储

---

## 技术架构

```
用户输入
    ↓
[Intent Parser] - 意图识别
    ↓
[Strategy Generator] / [Query Handler] / [Event Monitor]
    ↓
[Polytrade Core] - 调用底层API
    ↓
[Execution Engine] - 执行交易
    ↓
[Notification] - WhatsApp/飞书提醒
```

---

## 依赖

- Python 3.10+
- Polytrade 核心库 (polymarketTrade/)
- OpenClaw Agent SDK
- x-search skill (事件监控)
- LLM API (策略生成)

---

## 版本历史

- v2.0 (2026-02-19): AI增强版，支持自然语言策略创建
- v1.0 (2026-02-13): 基础功能，策略回测支持

---

*Powered by OpenClaw + Polytrade Quant Engine*
