# Polymarket 量化交易系统 (Polymarket Quantitative Trading System)

## 项目概述
本项目是一个基于 Python、asyncio 和 EIP-712 签名的高性能、企业级 Polymarket 量化交易系统。专为做市商、套利交易和事件驱动策略设计，严格遵循 Polymarket 官方 API 规范。

## 核心特性
*   **微服务架构**: 数据层、策略层、执行层和风控层完全解耦，易于扩展。
*   **高性能**: 基于 `asyncio` 的异步 REST 和 WebSocket 客户端，实现低延迟交易。
*   **数据引擎**: 支持 Gamma API 实时数据抓取和 WebSocket 订单簿深度流。
*   **混合存储**: 采用 PostgreSQL 存储元数据，InfluxDB 存储高频 Tick 数据。
*   **安全执行**: 原生支持 CLOB API 的 EIP-712 签名，私钥安全管理。
*   **回测引擎**: 内置 Tick 级回测引擎，支持高精度策略验证。
*   **全维风控**: 包含事前风控检查（如最大订单金额、持仓限制等）。

## 项目结构
```
polymarket_trade/
├── config/             # 配置管理与环境变量
├── data/               # 市场数据层 (Gamma API, WebSocket, 数据库存储)
├── execution/          # 交易执行层 (CLOB API, EIP-712 签名)
├── strategy/           # 策略逻辑与回测引擎
├── risk/               # 风控规则实现
├── ops/                # 运维监控与日志
├── scripts/            # 实用脚本 (演示、验证、工具)
└── tests/              # 单元测试
```

## 快速开始

### 1. 前置要求
*   Python 3.10+
*   Docker & Docker Compose
*   Polymarket API 凭证 (CLOB API Key/Secret/Passphrase)
*   Polygon 钱包私钥 (用于签名，建议账户中有少量 MATIC 用于潜在的链上操作)

### 2. 安装步骤
```bash
# 克隆仓库
git clone <repo_url>
cd polymarketTrade

# 安装 Python 依赖
pip install -r requirements.txt

# 启动数据库服务 (Postgres + InfluxDB)
docker-compose up -d
```

### 3. 配置
复制 `.env.example` 为 `.env` 并填入您的凭证信息：
```bash
cp .env.example .env
nano .env
```
> **注意**: 请务必保管好您的私钥和 API 密钥，不要提交到版本控制系统。

### 4. 运行演示
**回测演示 (做市策略)**:
使用合成数据模拟运行做市策略。
```bash
python scripts/run_backtest_demo.py
```

**数据层验证**:
测试 Gamma API 连接和 WebSocket 订阅功能。
```bash
python scripts/verify_data_layer.py
```

## 策略开发指南
1.  继承 `strategy.base.StrategyBase` 基类。
2.  实现 `on_tick(self, tick)` 方法以响应市场数据更新。
3.  调用 `self.place_limit_order()` 发送交易指令。
4.  在实盘前，务必先使用 `BacktestEngine` 进行回测验证。

## 风险管理
您可以在 `risk/pre_trade.py` 或通过配置文件调整风控参数：
*   `max_order_size_usdc`: 单笔订单最大金额限制。
*   `max_position_usdc`: 单个 Token 最大持仓风险敞口。

## 免责声明
本软件仅供教育和研究使用。预测市场交易存在极高风险，作者不对任何资金损失负责。请在充分了解风险的前提下使用。
