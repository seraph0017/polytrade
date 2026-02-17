# Task List

## Phase 1: Infrastructure Setup
- [ ] **Task 1.1**: Initialize project structure and git repository. <!-- id: 1 -->
- [ ] **Task 1.2**: Create `requirements.txt` and `Dockerfile`. <!-- id: 2 -->
- [ ] **Task 1.3**: Set up `docker-compose.yml` for PostgreSQL and InfluxDB. <!-- id: 3 -->
- [ ] **Task 1.4**: Implement logging and configuration modules (`ops/logger.py`, `config/settings.py`). <!-- id: 4 -->

## Phase 2: Data Layer Implementation
- [ ] **Task 2.1**: Implement `MarketFetcher` to retrieve markets from Gamma API. <!-- id: 5 -->
- [ ] **Task 2.2**: Implement `OrderBookStream` to handle WebSocket subscriptions. <!-- id: 6 -->
- [ ] **Task 2.3**: Implement database models and storage logic for PostgreSQL and InfluxDB. <!-- id: 7 -->
- [ ] **Task 2.4**: Create unit tests for Data Layer. <!-- id: 8 -->

## Phase 3: Execution Layer Implementation
- [ ] **Task 3.1**: Implement `AccountManager` for key management. <!-- id: 9 -->
- [ ] **Task 3.2**: Implement `ChainInteractor` for EIP-712 signing and Polygon interaction. <!-- id: 10 -->
- [ ] **Task 3.3**: Implement `ClobClient` for REST API interactions (Order/Cancel). <!-- id: 11 -->
- [ ] **Task 3.4**: Create unit tests for Execution Layer. <!-- id: 12 -->

## Phase 4: Strategy & Backtesting
- [ ] **Task 4.1**: Implement `BacktestEngine` with tick-level support. <!-- id: 13 -->
- [ ] **Task 4.2**: Implement `StrategyBase` class. <!-- id: 14 -->
- [ ] **Task 4.3**: Implement `MarketMaking` strategy demo. <!-- id: 15 -->
- [ ] **Task 4.4**: Implement `CrossMarketArbitrage` strategy demo. <!-- id: 16 -->

## Phase 5: Risk Control & Ops
- [ ] **Task 5.1**: Implement `PreTradeRisk` checks. <!-- id: 17 -->
- [ ] **Task 5.2**: Implement `RealTimeRisk` monitoring. <!-- id: 18 -->
- [ ] **Task 5.3**: Implement system metrics monitoring and alerting. <!-- id: 19 -->

## Phase 6: Documentation & Finalization
- [ ] **Task 6.1**: Write API documentation and Deployment Guide. <!-- id: 20 -->
- [ ] **Task 6.2**: Finalize `README.md` and `说明文档.md`. <!-- id: 21 -->
