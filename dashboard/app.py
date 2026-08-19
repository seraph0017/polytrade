import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
import json
from datetime import datetime
import os
import sys
import asyncio
import logging

# --- Logger Setup ---
LOG_FILE = "app.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("dashboard")

# Add project root to path
sys.path.append(os.getcwd())

from config.settings import settings
from execution.account import AccountManager
from execution.chain import ChainInteractor
from execution.client import ClobClient
from data.gamma import GammaClient

# --- Helper Functions ---
def run_async(coro):
    """Helper to run async code in Streamlit"""
    try:
        return asyncio.run(coro)
    except RuntimeError:
        # If a loop is already running (e.g. in some environments), use it
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(coro)

@st.cache_resource
def get_account_manager():
    """Initialize Account Manager singleton"""
    return AccountManager()

@st.cache_resource
def get_gamma_client():
    """Initialize Gamma Client singleton"""
    return GammaClient()

# Not caching user data anymore to ensure fresh data in fragments
async def fetch_user_data_async():
    """Fetch all user data: Proxy Wallet, Balance, Value, Positions, Activity in parallel"""
    acc = get_account_manager()

    # 1. Get Proxy Wallet (Async)
    proxy_wallet = await acc.get_proxy_wallet()

    # Tasks to run in parallel
    tasks = [
        acc.get_portfolio_value(proxy_wallet),
        acc.get_positions(proxy_wallet),
        acc.get_activity(proxy_wallet)
    ]

    results = await asyncio.gather(*tasks, return_exceptions=True)
    portfolio_value, positions, activity = results

    # Handle exceptions in results
    portfolio_value = 0 if isinstance(portfolio_value, Exception) else portfolio_value
    positions = [] if isinstance(positions, Exception) else positions
    activity = [] if isinstance(activity, Exception) else activity

    # --- Data Enrichment for Positions ---
    # Fetch market details for positions to display human-readable info
    if positions:
        try:
            gamma = get_gamma_client()
            # Collect unique market IDs (conditionIds or assetIds)
            enrich_tasks = []
            for pos in positions:
                asset_id = pos.get("asset")
                if asset_id:
                    enrich_tasks.append(gamma.get_markets(token_id=asset_id))

            if enrich_tasks:
                market_details_list = await asyncio.gather(*enrich_tasks, return_exceptions=True)

                # Create a map: asset_id -> market_info
                asset_map = {}
                for details in market_details_list:
                    if isinstance(details, list) and details: # get_markets returns list
                        market = details[0]
                        # Find which outcome corresponds to our asset
                        tokens = json.loads(market.get("clobTokenIds", "[]"))
                        outcomes = json.loads(market.get("outcomes", "[]"))
                        prices = json.loads(market.get("outcomePrices", "[]"))

                        for idx, tid in enumerate(tokens):
                            outcome_label = outcomes[idx] if idx < len(outcomes) else "Unknown"
                            price = float(prices[idx]) if idx < len(prices) else 0
                            asset_map[tid] = {
                                "title": market.get("question"),
                                "outcome": outcome_label,
                                "market_id": market.get("id"),
                                "current_price": price
                            }

                # Update positions
                for pos in positions:
                    asset = pos.get("asset")
                    if asset in asset_map:
                        info = asset_map[asset]
                        pos["title"] = info["title"]
                        pos["outcome"] = info["outcome"]
                        pos["curPrice"] = info["current_price"]
                        # Calculate Value
                        pos["currentValue"] = float(pos.get("size", 0)) * info["current_price"]
                        # Calculate PnL
                        cost_basis = float(pos.get("size", 0)) * float(pos.get("avgPrice", 0))
                        pos["cashPnl"] = pos["currentValue"] - cost_basis
                        pos["percentPnl"] = (pos["cashPnl"] / cost_basis) if cost_basis else 0
                    else:
                        # Fallback if enrichment fails for specific asset
                        pos["title"] = pos.get("asset", "Unknown")[:10] + "..."
                        pos["outcome"] = "?"
                        pos["curPrice"] = 0
                        pos["currentValue"] = 0
                        pos["cashPnl"] = 0
                        pos["percentPnl"] = 0

        except Exception as e:
            # Fallback if enrichment fails
            print(f"Enrichment Error: {e}")

    # Sync call (assuming it's fast or mock)
    usdc_balance = acc.get_usdc_balance(proxy_wallet)

    return {
        "address": acc.address,
        "proxy_wallet": proxy_wallet,
        "usdc_balance": usdc_balance,
        "portfolio_value": portfolio_value,
        "positions": positions,
        "activity": activity
    }

def fetch_user_data():
    return run_async(fetch_user_data_async())


@st.cache_data(ttl=30)
def fetch_markets_data(limit=50, order="volume24hr"):
    """Fetch active markets"""
    client = get_gamma_client()
    return run_async(client.get_markets(limit=limit, order=order))

# --- Dashboard Setup ---
st.set_page_config(
    page_title="Polymarket 量化交易监控台",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme matching the screenshot
st.markdown("""
<style>
    /* Global Text Color */
    body {
        color: #E0E0E0;
        background-color: #121212;
    }

    /* Metrics Cards */
    div[data-testid="stMetricValue"] {
        font-size: 28px;
        color: #FFFFFF;
        font-weight: 700;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 14px;
        color: #A0A0A0;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px 4px 0px 0px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
        color: #A0A0A0;
    }
    .stTabs [aria-selected="true"] {
        background-color: transparent;
        color: #FFFFFF;
        border-bottom: 2px solid #0070f3;
    }

    /* Buttons */
    .stButton button {
        background-color: #0070f3;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.5rem 1rem;
    }
    .stButton button:hover {
        background-color: #005bb5;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("🤖 PolyTrade Pro")
    st.success("系统状态: 在线 🟢")

    # Auto Refresh Toggle (Global)
    auto_refresh = st.toggle("🔄 开启实时刷新", value=True)
    refresh_rate = 10 if auto_refresh else 999999

    st.markdown("### 策略状态")
    # Load State from File (Mini Monitor)
    STATE_FILE = "strategy_state.json"
    active_strats = {}
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r") as f:
                active_strats = json.load(f)
        except:
            pass

    if active_strats:
        st.success(f"🟢 {len(active_strats)} 个策略运行中")
        for name in active_strats:
            st.caption(f"• {name}")
    else:
        st.info("⚪️ 无运行策略")

    st.page_link("pages/strategy_center.py", label="🚀 前往策略控制中心", icon="🎮")
    st.page_link("pages/ai_strategy.py", label="🤖 AI策略监控", icon="🤖")
    st.page_link("pages/agent_interface.py", label="🎯 Agent Interface", icon="🎯")

    st.markdown("---")
    st.markdown("### 账户信息")

    # Fetch Data
    try:
        user_data = fetch_user_data()

        # Display Account Type
        acc_type = "只读 (Read-Only)" if not settings.PRIVATE_KEY else "完整 (Full Access)"
        st.caption(f"模式: {acc_type}")

        proxy = user_data.get("proxy_wallet")
        if proxy:
            st.info(f"Proxy: {proxy[:6]}...{proxy[-4:]}")
        else:
            if user_data['address']:
                st.warning("Proxy Wallet Not Found")
            else:
                st.error("未配置账户 (No Account)")

        if user_data['address']:
            st.caption(f"EOA: {user_data['address'][:6]}...{user_data['address'][-4:]}")
    except Exception as e:

        st.error(f"Data Fetch Error: {e}")
        user_data = {"usdc_balance": 0, "portfolio_value": 0, "positions": [], "address": "N/A", "proxy_wallet": None}

    st.markdown("---")
    st.caption("版本 v0.1.0 | Build 20260217")

# Main Content
st.title("📊 量化交易实时监控")

@st.fragment
def render_metrics_cards(user_data):
    """Render the top metrics cards"""
    # 1. Calculate Real-Time Positions Value (Sum of all positions)
    # The API 'portfolio_value' might be stale or include cash differently.
    # It is safer to calculate from positions list which we just enriched.
    positions = user_data.get('positions', [])
    positions_value = sum([float(p.get('currentValue', 0)) for p in positions])

    # 2. Get Cash Balance (USDC)
    cash_balance = user_data.get('usdc_balance', 0)

    # 3. Total Balance = Cash + Positions Value
    total_balance = cash_balance + positions_value

    # 4. Calculate PnL
    # Unrealized PnL (from current positions)
    unrealized_pnl = sum([float(p.get('cashPnl', 0)) for p in positions])

    # Realized PnL (from historical activity)
    # We need to process trade history to get realized gains/losses
    total_buy = 0.0
    total_sell = 0.0
    total_redeem = 0.0

    activity = user_data.get('activity', [])
    for act in activity:
        usdc = float(act.get('usdcSize', 0))
        type_ = act.get('type')
        side = act.get('side')

        if type_ == 'TRADE':
            if side == 'BUY':
                total_buy += usdc
            elif side == 'SELL':
                total_sell += usdc
        elif type_ == 'REDEEM':
            total_redeem += usdc

    # Realized PnL = (Sells + Redeems) - Buys
    # Note: This is "Net Cash Flow" from trading.
    # To get True Realized PnL, we should match buys/sells, but Net Cash Flow is a good approx for total PnL when combined with current portfolio value.
    # Total PnL = (Current Equity) - (Net Deposits)
    # Since we don't track deposits/withdrawals easily here without filtering 'DEPOSIT'/'WITHDRAW',
    # We can use: Total PnL = Realized PnL + Unrealized PnL? No.
    # Simpler: Total PnL = (Positions Value + Cash) - (Initial Cash + Deposits)
    # But we don't know Initial Cash.

    # Let's stick to the standard PnL formula for trading bots:
    # Total PnL = (Current Portfolio Value) + (Total Withdrawals) - (Total Deposits)
    # If we assume 0 deposits/withdrawals for PnL calculation (or just trading PnL):
    # Trading PnL = (Value of Current Positions) + (Cash from Sells/Redeems) - (Cash used for Buys)
    # Wait, 'Cash used for Buys' includes cost of current positions AND cost of realized trades.
    # So: Trading PnL = Positions Value + (Total Sell + Total Redeem) - Total Buy

    total_pnl = positions_value + (total_sell + total_redeem) - total_buy

    col_summary, col_pnl = st.columns([1, 1])

    with col_summary:
        with st.container(border=True):
            st.markdown("#### 资产组合")
            c1, c2 = st.columns([2, 1])
            with c1: st.metric("总资产", f"${total_balance:,.2f}")
            with c2: st.metric("可用", f"${cash_balance:,.2f}")
            b1, b2 = st.columns(2)
            with b1: st.button("⚡ 充值", use_container_width=True)
            with b2: st.button("⬆ 提现", use_container_width=True)

    with col_pnl:
        with st.container(border=True):
            st.markdown("#### 盈亏 (PnL)")
            st.metric("累计盈亏", f"${total_pnl:+.2f}", delta=f"Unrealized: ${unrealized_pnl:+.2f}")

@st.fragment
def render_positions_table(user_data):
    """Render the positions table separately"""
    st.subheader("持仓列表")
    positions = user_data.get('positions', [])
    if not positions:
        st.info("暂无持仓")
    else:
        # Prepare Data for Display
        df = pd.DataFrame(positions)

        # Check if enriched
        if "title" in df.columns:
            # Select and Rename Columns
            display_cols = ["title", "outcome", "size", "avgPrice", "curPrice", "currentValue", "cashPnl", "percentPnl"]
            df_display = df[display_cols].copy()
            df_display.columns = ["标的 (Market)", "方向", "持仓量", "均价 ($)", "现价 ($)", "市值 ($)", "盈亏 ($)", "盈亏率 (%)"]

            # Format numbers for better readability
            st.dataframe(
                df_display,
                width="stretch",  # Use "stretch" for full width
                hide_index=True,
                column_config={
                    "标的 (Market)": st.column_config.TextColumn("标的", width="large", help="市场名称"),
                    "方向": st.column_config.TextColumn("方向", width="small"),
                    "持仓量": st.column_config.NumberColumn("持仓量", format="%.2f"),
                    "均价 ($)": st.column_config.NumberColumn("均价", format="$%.3f"),
                    "现价 ($)": st.column_config.NumberColumn("现价", format="$%.3f"),
                    "市值 ($)": st.column_config.NumberColumn("市值", format="$%.2f"),
                    "盈亏 ($)": st.column_config.NumberColumn("盈亏", format="$%.2f"),
                    "盈亏率 (%)": st.column_config.NumberColumn("盈亏率", format="%.2f%%"),
                }
            )
        else:
            # Fallback for raw data
            st.dataframe(df, use_container_width=True)

@st.fragment(run_every=10)
def render_dashboard_content():
    """Main auto-refresh loop"""
    try:
        # Fetch all data in one parallel batch
        user_data = fetch_user_data()
    except Exception as e:
        logger.error(f"Data Fetch Error: {e}")
        st.error(f"Data Fetch Error: {e}")
        return

    # Render components
    render_metrics_cards(user_data)

    # Tabs
    t1, t2, t3, t4, t5 = st.tabs(["持仓 (Positions)", "挂单 (Orders)", "历史 (History)", "榜单 (Leaderboard)", "日志 (System Logs)"])

    with t5:
        st.subheader("📝 系统日志 (System Logs)")
        st.caption("显示最近 50 条系统运行日志")
        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, "r") as f:
                logs = f.readlines()
                # Show last 50 lines reversed
                logs = logs[-50:]
                logs.reverse()
                log_text = "".join(logs)
                st.code(log_text, language="text")

            c1, c2 = st.columns([1, 5])
            with c1:
                if st.button("清空日志"):
                    open(LOG_FILE, 'w').close()
                    st.rerun()
        else:
            st.info("暂无日志文件")

    with t1: render_positions_table(user_data)
    with t2: st.info("暂无挂单")
    with t3: st.info("暂无历史")
    with t4: st.info("榜单加载中...")

# Render the main dashboard fragment
render_dashboard_content()
