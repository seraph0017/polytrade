from typing import List, Optional, Any
from datetime import datetime
from pydantic import BaseModel, Field

class Market(BaseModel):
    id: str
    question: str
    condition_id: str = Field(alias="conditionId")
    slug: str
    resolution_source: Optional[str] = Field(default=None, alias="resolutionSource")
    end_date: Optional[str] = Field(default=None, alias="endDate")
    liquidity: Optional[str] = None
    start_date: Optional[str] = Field(default=None, alias="startDate")
    image: Optional[str] = None
    icon: Optional[str] = None
    description: Optional[str] = None
    outcomes: Optional[List[str]] = None
    outcome_prices: Optional[List[str]] = Field(default=None, alias="outcomePrices")
    volume: Optional[str] = None
    active: bool
    closed: bool
    market_maker_address: Optional[str] = Field(default=None, alias="marketMakerAddress")
    created_at: Optional[str] = Field(default=None, alias="createdAt")
    updated_at: Optional[str] = Field(default=None, alias="updatedAt")
    clob_token_ids: Optional[List[str]] = Field(default=None, alias="clobTokenIds")
    accepting_orders: Optional[bool] = Field(default=None, alias="acceptingOrders")

class Event(BaseModel):
    id: str
    ticker: Optional[str] = None
    slug: Optional[str] = None
    title: str
    description: Optional[str] = None
    start_date: Optional[str] = Field(default=None, alias="startDate")
    end_date: Optional[str] = Field(default=None, alias="endDate")
    image: Optional[str] = None
    icon: Optional[str] = None
    active: bool
    closed: bool
    markets: List[Market] = []

class OrderBookTick(BaseModel):
    market_id: str
    token_id: str
    timestamp: datetime
    bids: List[List[float]]  # [[price, size], ...]
    asks: List[List[float]]
