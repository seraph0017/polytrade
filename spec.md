# Polymarket Quant Trading System Specification

## 1. System Architecture
The system adopts a micro-module decoupled architecture, consisting of the following layers:

### 1.1 Data Layer (`data/`)
- **Responsibilities**: Market data collection, cleaning, normalization, and storage.
- **Components**:
    - `MarketFetcher`: Fetches market metadata and events via Gamma API.
    - `OrderBookStream`: Manages WebSocket connections for real-time order book updates.
    - `DataCleaner`: Normalizes data structures and handles missing values.
    - `StorageManager`: Interfaces with PostgreSQL (metadata) and InfluxDB (timeseries).

### 1.2 Strategy Layer (`strategy/`)
- **Responsibilities**: Signal generation, backtesting, and strategy management.
- **Components**:
    - `StrategyBase`: Abstract base class for all strategies.
    - `BacktestEngine`: High-precision backtesting engine supporting tick-level data.
    - **Built-in Strategies**:
        - `CrossMarketArbitrage`
        - `MarketMaking`
        - `EventDriven`
        - `MeanReversion`
        - `FundingRateArbitrage`

### 1.3 Execution Layer (`execution/`)
- **Responsibilities**: Order routing, execution optimization, and chain interaction.
- **Components**:
    - `OrderRouter`: Smart routing for Limit/Market/Iceberg orders.
    - `ClobClient`: Wrapper for Polymarket CLOB API (REST).
    - `ChainInteractor`: Handles Polygon blockchain interactions (EIP-712 signing, gas estimation).
    - `AccountManager`: Manages API keys and wallet private keys securely.

### 1.4 Risk Control Layer (`risk/`)
- **Responsibilities**: Pre-trade checks, real-time monitoring, and post-trade analysis.
- **Components**:
    - `PreTradeRisk`: Position limits, loss limits, whitelist/blacklist.
    - `RealTimeRisk`: P&L monitoring, abnormal activity detection.
    - `PostTradeRisk`: Audit logs and performance attribution.

### 1.5 Operation Layer (`ops/`)
- **Responsibilities**: System monitoring, alerting, and automation.
- **Components**:
    - `Monitor`: Collects system metrics (latency, error rates).
    - `Alerter`: Sends notifications via configured channels (e.g., Slack, Email).
    - `Logger`: Centralized structured logging.

## 2. API Integration Specifications
- **Base URLs**:
    - Gamma API: `https://gamma-api.polymarket.com`
    - CLOB API: `https://clob.polymarket.com`
    - WebSocket: `wss://ws-subscriptions-clob.polymarket.com/ws/market`
- **Authentication**:
    - CLOB API Key/Secret/Passphrase for private data.
    - EIP-712 Typed Data Signing for order placement/cancellation.
- **Rate Limiting**: Implement exponential backoff and token bucket algorithm.

## 3. Technology Stack
- **Language**: Python 3.10+
- **Core Libraries**: `aiohttp`, `websockets`, `web3`, `pydantic`, `pandas`, `numpy`, `pytest`.
- **Database**: PostgreSQL (Metadata), InfluxDB (Tick/Candle Data).
- **Containerization**: Docker, Docker Compose.

## 4. Security Requirements
- **Key Management**: Private keys stored in environment variables or encrypted hardware wallet integration; never hardcoded.
- **Signing**: All transaction signing performed locally.
- **Audit**: Comprehensive logging of all actions.

## 5. Directory Structure
```
polymarket_trade/
├── config/             # Configuration files
├── data/               # Data layer implementation
├── strategy/           # Strategy layer implementation
├── execution/          # Execution layer implementation
├── risk/               # Risk control layer implementation
├── ops/                # Operations layer implementation
├── tests/              # Unit and integration tests
├── scripts/            # Utility scripts
├── docs/               # Documentation
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
└── main.py             # Entry point
```
