# Polymarket Quantitative Trading System

## Overview
A high-performance, enterprise-grade quantitative trading system for Polymarket, built with Python, asyncio, and EIP-712 signing. Designed for market making, arbitrage, and event-driven strategies.

## Key Features
*   **Microservice Architecture**: Decoupled Data, Strategy, Execution, and Risk layers.
*   **High-Performance**: Asyncio-based REST and WebSocket clients.
*   **Data Engine**: Supports real-time Gamma API fetching and WebSocket Orderbook streaming.
*   **Storage**: Hybrid storage with PostgreSQL (Metadata) and InfluxDB (Tick Data).
*   **Execution**: Native EIP-712 signing for CLOB API, secure key management.
*   **Backtesting**: Built-in tick-level backtest engine.
*   **Risk Control**: Pre-trade risk checks for order size and position limits.

## Project Structure
```
polymarket_trade/
├── config/             # Settings & Environment Variables
├── data/               # Market Data (Gamma API, WebSocket, Storage)
├── execution/          # Order Execution (CLOB API, EIP-712 Signing)
├── strategy/           # Strategy Logic & Backtest Engine
├── risk/               # Risk Management Rules
├── ops/                # Logging & Monitoring
├── scripts/            # Utility Scripts (Demos, Verification)
└── tests/              # Unit Tests
```

## Quick Start

### 1. Prerequisites
*   Python 3.10+
*   Docker & Docker Compose
*   Polymarket API Credentials (CLOB API Key/Secret/Passphrase)
*   Polygon Wallet Private Key (with MATIC for gas if needed, though CLOB is off-chain matching)

### 2. Installation
```bash
# Clone repository
git clone <repo_url>
cd polymarketTrade

# Install Python dependencies
pip install -r requirements.txt

# Start Databases (Postgres + InfluxDB)
docker-compose up -d
```

### 3. Configuration
Copy `.env.example` to `.env` and fill in your credentials:
```bash
cp .env.example .env
nano .env
```

### 4. Running a Demo
**Backtest Demo (Market Making)**:
Simulates a market making strategy on synthetic data.
```bash
python scripts/run_backtest_demo.py
```

**Data Layer Verification**:
Tests connection to Gamma API and WebSocket.
```bash
python scripts/verify_data_layer.py
```

## Developing Strategies
1.  Inherit from `strategy.base.StrategyBase`.
2.  Implement `on_tick(self, tick)` to react to market data.
3.  Use `self.place_limit_order()` to send orders.
4.  Run in `BacktestEngine` first before live trading.

## Risk Management
Configure risk limits in `risk/pre_trade.py` or via config.
*   `max_order_size_usdc`: Limit single order value.
*   `max_position_usdc`: Limit total exposure per token.

## Disclaimer
This software is for educational and research purposes only. Trading prediction markets involves significant risk. The authors are not responsible for any financial losses.
