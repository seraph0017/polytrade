# Polytrade AI - Agent Interface 使用指南

## 概述

Polytrade AI 现在提供了一个专门为 AI 助手设计的交互界面 (A2A Interface)。

## 接口文件

| 文件 | 用途 |
|------|------|
| `a2a_interface.py` | A2A 核心接口，支持自然语言和结构化命令 |
| `tool_interface.py` | 工具调用接口，供 AI 通过函数调用 |
| `dashboard/pages/agent_interface.py` | Web 界面，Streamlit 页面 |

## 使用方式

### 方式1: 工具调用 (推荐)

```python
from tool_interface import polytrade, polytrade_natural

# 结构化调用
result = polytrade('balance')
result = polytrade('scan', strategy='expiry')
result = polytrade('analyze', market_id='xxx')

# 自然语言调用
result = polytrade_natural('查询余额')
result = polytrade_natural('扫描到期套利机会')
```

### 方式2: CLI 交互

```bash
# 交互模式
python a2a_interface.py

# 单次命令
python a2a_interface.py "查询余额"
python a2a_interface.py "扫描市场"
```

### 方式3: JSON 工具接口

```bash
python tool_interface.py balance
python tool_interface.py scan strategy=expiry
python tool_interface.py positions
```

### 方式4: Web 界面

```bash
streamlit run dashboard/app.py
# 然后访问 /agent_interface 页面
```

## 支持的命令

| 命令 | 描述 | 参数 |
|------|------|------|
| `balance` | 查询余额 | 无 |
| `positions` | 查询持仓 | 无 |
| `scan` | 扫描市场 | `strategy=expiry\|calendar` |
| `analyze` | 分析市场 | `market_id=xxx` |
| `trade` | 执行交易 | `side=buy\|sell` |
| `strategy` | 策略管理 | 无 |
| `status` | 系统状态 | 无 |
| `help` | 帮助 | 无 |

## 输出格式

所有接口都返回 JSON 格式:

```json
{
  "success": true,
  "command": "balance",
  "data": {
    "total_value": 100.50,
    "available_cash": 50.25,
    "positions_value": 50.25
  },
  "message": "账户总价值: $100.50",
  "suggestions": ["查看持仓", "扫描市场"],
  "timestamp": "2024-02-19T20:00:00"
}
```

## 自然语言支持

支持以下自然语言:

- "查询余额" / "balance" / "账户"
- "查看持仓" / "positions" / "持有"
- "扫描市场" / "scan" / "到期套利"
- "分析市场 xxx" / "analyze xxx"
- "交易买入" / "trade buy"
- "策略状态" / "strategy"
- "系统状态" / "status"

## Web 界面功能

### 对话模式
- 自然语言聊天
- 对话历史
- 原始数据查看

### 工具调用
- 结构化工具选择
- 参数配置
- 执行结果展示

### 监控面板
- 实时指标卡
- 持仓详情
- 策略状态

## 集成示例

### 在 OpenClaw 中使用

```python
# 通过 exec 调用
result = exec("python ~/Projects/polymarketTrade/tool_interface.py balance")
data = json.loads(result)

# 或者直接导入
import sys
sys.path.insert(0, '~/Projects/polymarketTrade')
from tool_interface import polytrade
result = polytrade('balance')
```

## 架构图

```
用户/AI
   │
   ├─→ a2a_interface.py (自然语言解析)
   │       ↓
   ├─→ tool_interface.py (工具调用)
   │       ↓
   ├─→ dashboard/pages/agent_interface.py (Web UI)
   │       ↓
   └─→ execution/ (交易执行)
       data/ (数据获取)
       strategy/ (策略引擎)
```

## 文件路径

```
~/Projects/polymarketTrade/
├── a2a_interface.py              # A2A 核心接口
├── tool_interface.py             # 工具调用接口
├── dashboard/
│   ├── app.py                    # 主应用
│   └── pages/
│       └── agent_interface.py    # AI 专用页面
└── docs/
    └── AGENT_INTERFACE.md        # 本文档
```

## 更新日志

### v1.0 (2024-02-19)
- 初始版本
- 支持 8 个核心命令
- 自然语言解析
- Web 界面
- 工具调用接口
