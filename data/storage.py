import json
import logging
import asyncio
from typing import List, Dict, Any
import psycopg2
from psycopg2.extras import execute_values
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

from config.settings import settings
from data.models import Market, OrderBookTick

logger = logging.getLogger("polymarket_trade.data.storage")

class StorageManager:
    def __init__(self):
        self._pg_conn = None
        self._influx_client = None
        self._write_api = None

    def connect(self):
        """Establish connections to PostgreSQL and InfluxDB."""
        try:
            # PostgreSQL
            self._pg_conn = psycopg2.connect(
                host=settings.POSTGRES_HOST,
                port=settings.POSTGRES_PORT,
                dbname=settings.POSTGRES_DB,
                user=settings.POSTGRES_USER,
                password=settings.POSTGRES_PASSWORD
            )
            logger.info("Connected to PostgreSQL")

            # InfluxDB
            self._influx_client = InfluxDBClient(
                url=settings.INFLUXDB_URL,
                token=settings.INFLUXDB_TOKEN,
                org=settings.INFLUXDB_ORG
            )
            self._write_api = self._influx_client.write_api(write_options=SYNCHRONOUS)
            logger.info("Connected to InfluxDB")
            
            self._init_pg_schema()

        except Exception as e:
            logger.error(f"Failed to connect to databases: {e}")
            raise

    def _init_pg_schema(self):
        """Initialize PostgreSQL schema."""
        create_markets_table = """
        CREATE TABLE IF NOT EXISTS markets (
            id VARCHAR(255) PRIMARY KEY,
            question TEXT,
            condition_id VARCHAR(255),
            slug VARCHAR(255),
            end_date TIMESTAMP,
            active BOOLEAN,
            closed BOOLEAN,
            outcomes JSONB,
            clob_token_ids JSONB,
            raw_data JSONB,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        try:
            with self._pg_conn.cursor() as cur:
                cur.execute(create_markets_table)
            self._pg_conn.commit()
            logger.info("PostgreSQL schema initialized")
        except Exception as e:
            self._pg_conn.rollback()
            logger.error(f"Failed to init PG schema: {e}")
            raise

    def save_markets(self, markets: List[Market]):
        """
        Batch save markets to PostgreSQL.
        """
        if not markets:
            return

        query = """
        INSERT INTO markets (id, question, condition_id, slug, end_date, active, closed, outcomes, clob_token_ids, raw_data)
        VALUES %s
        ON CONFLICT (id) DO UPDATE SET
            question = EXCLUDED.question,
            end_date = EXCLUDED.end_date,
            active = EXCLUDED.active,
            closed = EXCLUDED.closed,
            outcomes = EXCLUDED.outcomes,
            clob_token_ids = EXCLUDED.clob_token_ids,
            raw_data = EXCLUDED.raw_data,
            updated_at = CURRENT_TIMESTAMP;
        """

        values = []
        for m in markets:
            values.append((
                m.id,
                m.question,
                m.condition_id,
                m.slug,
                m.end_date,
                m.active,
                m.closed,
                json.dumps(m.outcomes),
                json.dumps(m.clob_token_ids),
                m.model_dump_json(by_alias=True)
            ))

        try:
            with self._pg_conn.cursor() as cur:
                execute_values(cur, query, values)
            self._pg_conn.commit()
            logger.info(f"Saved {len(markets)} markets to PostgreSQL")
        except Exception as e:
            self._pg_conn.rollback()
            logger.error(f"Failed to save markets: {e}")

    def save_tick(self, tick: OrderBookTick):
        """
        Save a single order book tick to InfluxDB.
        In production, this should be batched.
        """
        try:
            # Store best bid/ask
            best_bid = tick.bids[0] if tick.bids else [0.0, 0.0]
            best_ask = tick.asks[0] if tick.asks else [0.0, 0.0]

            point = Point("orderbook") \
                .tag("market_id", tick.market_id) \
                .tag("token_id", tick.token_id) \
                .field("bid_price", float(best_bid[0])) \
                .field("bid_size", float(best_bid[1])) \
                .field("ask_price", float(best_ask[0])) \
                .field("ask_size", float(best_ask[1])) \
                .time(tick.timestamp)

            self._write_api.write(bucket=settings.INFLUXDB_BUCKET, org=settings.INFLUXDB_ORG, record=point)
        except Exception as e:
            logger.error(f"Failed to save tick to InfluxDB: {e}")

    def close(self):
        if self._pg_conn:
            self._pg_conn.close()
        if self._influx_client:
            self._influx_client.close()
