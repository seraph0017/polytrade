# Polytrade AI Skill v2.0

AI 驱动的 Polymarket 量化交易助手，支持自然语言创建策略、智能市场分析、自动事件监控和 WhatsApp 实时提醒。

---

## 🚀 快速开始

### 1. 安装依赖

```bash
cd polytrade-quant-skill
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
export POLYTRADE_WHATSAPP_NUMBER="PHONE_NUMBER"  # WhatsApp 提醒目标号码
export POLYTRADE_DATA_PATH="/path/to/polymarketTrade"
```

### 3. 运行演示

```bash
python examples/demo.py
```

---

## 🎮 使用方式

### 方式一：作为 OpenClaw Skill

在 OpenClaw 中直接使用：

```
/polytrade 创建一个到期套利策略，监控24小时内到期的市场，赔率大于0.9就买入
/polytrade 查看我的持仓
/polytrade 开启事件提醒
```

### 方式二：Python API

```python
import asyncio
from src.commands import handle_polytrade_command

async def main():
    response = await handle_polytrade_command("查看余额")
    print(response)

asyncio.run(main())
```

### 方式三：集成到现有系统

```python
from src.commands import PolytradeAI

ai = PolytradeAI()
response = await ai.handle_command("扫描套利机会")
```

---

## 📋 支持的命令

### 策略管理

| 命令 | 示例 | 说明 |
|------|------|------|
| 创建策略 | `创建一个到期套利策略，监控24小时内到期的市场` | AI自动生成代码 |
| 查看策略 | `查看所有策略` | 列出已创建的策略 |
| 启动策略 | `启动策略 ExpiryArb_001` | 运行指定策略 |
| 停止策略 | `停止策略 ExpiryArb_001` | 停止指定策略 |

### 账户查询

| 命令 | 示例 | 说明 |
|------|------|------|
| 查看余额 | `查看余额` | USDC余额和持仓市值 |
| 查看持仓 | `查看我的持仓` | 当前所有持仓 |
| 查看盈亏 | `我今天赚了多少钱？` | 今日/本周/本月盈亏 |

### 市场分析

| 命令 | 示例 | 说明 |
|------|------|------|
| 分析市场 | `分析美联储主席提名的市场` | AI市场分析 |
| 扫描机会 | `扫描套利机会` | 自动发现套利机会 |

### 事件监控

| 命令 | 示例 | 说明 |
|------|------|------|
| 开启提醒 | `开启事件提醒` | 启动 WhatsApp 监控 |
| 查看事件 | `查看最近事件` | 显示最近检测到的事件 |

---

## 🧠 AI 功能详解

### 1. 自然语言策略生成

用户可以用日常语言描述策略，系统自动：

1. **意图识别** - 解析用户想要什么类型的策略
2. **参数提取** - 自动提取时间窗口、赔率阈值、仓位大小等
3. **代码生成** - 生成完整的 Python 策略类
4. **自动保存** - 保存到 `strategy/ai_generated/` 目录

**示例输入**：
```
创建一个到期套利策略，监控24小时内到期的市场，赔率大于0.9就买入100 USDC
```

**自动提取的参数**：
- 策略类型: expiry_arbitrage
- 时间窗口: 24小时
- 赔率阈值: 0.9
- 仓位大小: 100 USDC

**生成的代码结构**：
```python
class AIExpiryArbitrageStrategy_20260219_143022(StrategyBase):
    def __init__(self, name: str):
        self.time_window_hours = 24
        self.odds_threshold = 0.9
        self.order_size = 100

    async def on_tick(self, tick: OrderBookTick):
        # 自动生成的交易逻辑
        ...
```

### 2. 事件监控系统

自动监控多个数据源：

- **Twitter/X** - 相关账号和关键词
- **新闻源** - 加密货币和预测市场新闻
- **链上数据** - 大额交易、价格波动

**监控关键词**：
- Polymarket、prediction market
- election odds、political betting
- 具体事件相关词汇

**提醒触发条件**：
- 相关性分数 ≥ 6/10
- 价格异动 > 10%
- 检测到套利机会

### 3. WhatsApp 智能提醒

支持多种提醒类型：

| 类型 | 触发条件 | 消息示例 |
|------|----------|----------|
| 事件提醒 | 检测到相关事件 | "📰 Fed 宣布加息，相关市场赔率异动" |
| 价格异动 | 1h 内价格变化 >10% | "🚀 市场X 上涨15%" |
| 套利机会 | 发现到期套利机会 | "💰 美联储主席提名套利机会，预期收益5.3%" |
| 交易通知 | 策略执行交易 | "🟢 买入 100 USDC @ 0.92" |
| 盈亏日报 | 每日定时 | "📊 今日盈亏 +$57.80" |

---

## 📁 项目结构

```
polytrade-quant-skill/
├── SKILL.md                  # 技能定义文档
├── manifest.json             # OpenClaw 注册文件
├── requirements.txt          # Python 依赖
├── src/
│   ├── __init__.py          # 包初始化
│   ├── intent_parser.py     # 自然语言意图识别
│   ├── strategy_generator.py # 策略代码生成器
│   ├── event_monitor.py     # 事件监控系统
│   ├── whatsapp_notifier.py # WhatsApp 提醒模块
│   └── commands.py          # 命令处理器主类
├── examples/
│   └── demo.py              # 使用示例
└── references/
    └── Polytrade_API.md     # API 参考文档
```

---

## ⚙️ 配置文件

### manifest.json

```json
{
  "name": "polytrade-ai-skill",
  "version": "2.0.0",
  "config": {
    "notification_channel": "whatsapp",
    "min_event_relevance": 6.0,
    "check_interval": 300
  }
}
```

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| POLYTRADE_WHATSAPP_NUMBER | WhatsApp 提醒目标号码 | 必填，无默认值 |
| POLYTRADE_DATA_PATH | 项目数据路径 | ~/.openclaw/projects/polymarketTrade |

---

## 🔧 开发计划

### Phase 1 ✅ (已完成)
- [x] 自然语言意图识别
- [x] 策略代码自动生成
- [x] 事件监控框架
- [x] WhatsApp 提醒模块

### Phase 2 🚧 (进行中)
- [ ] 集成 x-search skill (Twitter/X 监控)
- [ ] 智能市场分析 (赔率趋势、成交量分析)
- [ ] 机器学习价格预测
- [ ] 动态风控管理

### Phase 3 📅 (规划中)
- [ ] 多智能体交易系统
- [ ] 自动化策略优化
- [ ] 回测结果 AI 解读
- [ ] 语音交互支持

---

## 🔗 集成说明

### 与 Polytrade Core 集成

```python
# 在 polytrade-quant-skill/src/commands.py 中
from execution.account import AccountManager
from execution.client import ClobClient
from data.gamma import GammaClient
from strategy.base import StrategyBase

# 这些导入会自动使用 polymarketTrade/ 下的核心模块
```

### 与 OpenClaw 集成

```python
# 在 OpenClaw 配置中注册 skill
{
  "skills": {
    "polytrade-ai": {
      "path": "~/projects/polymarketTrade/polytrade-quant-skill",
      "entry": "src.commands:handle_polytrade_command"
    }
  }
}
```

### 与 WhatsApp 集成

当前实现使用日志记录模拟发送，实际部署时：

1. 配置 WhatsApp 网关
2. 更新 `whatsapp_notifier.py` 中的发送逻辑
3. 启用 `POLYTRADE_WHATSAPP_NUMBER` 环境变量

---

## 📝 注意事项

1. **模拟模式**：默认使用模拟数据，不会执行真实交易
2. **API 限制**：Polymarket API 有频率限制，注意控制请求频率
3. **风险提示**：AI 生成的策略仅供参考，交易有风险
4. **隐私保护**：API 密钥和私钥本地存储，不上传云端

---

## 🤝 贡献指南

欢迎贡献代码！请遵循以下规范：

1. 使用 `black` 格式化代码
2. 添加类型提示
3. 编写单元测试
4. 更新文档

---

## 📄 许可证

MIT License - 详见 LICENSE 文件

---

*Powered by OpenClaw + Polymarket Quant Engine + AI*
