# Polytrade API Summary

## Gamma API (Market Data)
- **Base URL**: `https://gamma-api.polymarket.com`
- **Endpoints**:
    - `GET /markets`: List active markets with filters (limit, offset, active, closed).
    - `GET /events/{id}`: Get detailed event info.
    - `GET /positions`: Get user positions (requires address).

## CLOB API (Order Execution)
- **Base URL**: `https://clob.polymarket.com`
- **Authentication**: Requires L1 (Metamask/EOA) signature to derive L2 API Key (ClobApiKey).
- **Endpoints**:
    - `POST /order`: Place limit orders (requires EIP-712 signature).
    - `DELETE /order`: Cancel orders.
    - `GET /order-book`: Get order book for a token ID.

## Data Structures
- **Market**: Contains `question`, `outcomes` (e.g. ["Yes", "No"]), `outcomePrices`, `volume24hr`, `liquidity`.
- **Position**: Contains `asset` (Token ID), `size` (Shares), `avgPrice` (Entry Price).
