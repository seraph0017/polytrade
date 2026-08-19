import streamlit as st
import asyncio
import json
import os
import sys
from data.gamma import GammaClient
from execution.client import ClobClient

# Add project root to path
sys.path.append(os.getcwd())

# --- Helper Functions ---
def run_async(coro):
    """Helper to run async code in Streamlit"""
    try:
        return asyncio.run(coro)
    except RuntimeError:
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(coro)

@st.cache_resource
def get_gamma_client():
    return GammaClient()

@st.cache_data(ttl=30)
def fetch_markets_data(limit=50, order="volume24hr"):
    client = get_gamma_client()
    return run_async(client.get_markets(limit=limit, order=order))

def render_market_explorer():
    st.title("🌐 市场浏览 (Market Explorer)")

    # 1. Filters & Sorting
    col_search, col_sort, col_refresh = st.columns([3, 1, 1])
    with col_search:
        search_term = st.text_input("🔍 搜索市场 (Search Markets)", placeholder="例如: Trump, Fed, Crypto...", label_visibility="collapsed")
    with col_sort:
        sort_option = st.selectbox("排序方式",
                                   ["热门 (Volume)", "流动性 (Liquidity)", "最新 (Newest)", "推荐度 (Recommendation)", "风险 (Risk)"],
                                   label_visibility="collapsed")
    with col_refresh:
        if st.button("🔄 刷新", use_container_width=True):
            fetch_markets_data.clear()
            st.rerun()

    # Map sort option to API param or local sort
    api_order = "volume24hr"
    if "流动性" in sort_option:
        api_order = "liquidity"
    elif "最新" in sort_option:
        api_order = "createdAt"
    # Note: "Recommendation" and "Risk" sorting will be done client-side after AI analysis

    # 2. Fetch Data
    try:
        markets = fetch_markets_data(limit=50, order=api_order)
    except Exception as e:
        st.error(f"Failed to fetch markets: {e}")
        return

    if not markets:
        st.info("No markets found. (API returned empty list or failed)")
        return

    # 3. AI Analysis & Display (Mocked for now, will integrate LLM later)
    # Filter first
    filtered_markets = []
    for m in markets:
        if search_term and search_term.lower() not in m.get("question", "").lower():
            continue
        filtered_markets.append(m)

    # Display Grid
    for market in filtered_markets:
        with st.container(border=True):
            # Header: English Title & AI Translation (Mock)
            eng_title = market.get('question')

            # --- AI Analysis Logic (Rule-based Mock until LLM configured) ---
            # 1. Translation (Placeholder)
            cn_title = f"（中文翻译待生成：{eng_title[:20]}...）"

            # 2. Risk Analysis
            vol = float(market.get("volume24hr", 0) or 0)
            liq = float(market.get("liquidity", 0) or 0)

            risk_level = "中 (Medium)"
            risk_color = "orange"
            if liq < 5000:
                risk_level = "高 (High) - 流动性枯竭风险"
                risk_color = "red"
            elif liq > 50000 and vol > 10000:
                risk_level = "低 (Low) - 市场深度充足"
                risk_color = "green"

            # 3. Recommendation
            rec_text = "观望 (Neutral)"
            rec_reason = "市场走势不明朗。"

            # Simple Logic: High Vol + High Liq = Buy Opportunity?
            if liq > 100000:
                rec_text = "推荐关注 (Watch)"
                rec_reason = "资金关注度高，可能存在套利机会。"

            # --- UI Display ---
            st.markdown(f"### {eng_title}")
            st.caption(f"🇨🇳 {cn_title}")

            # Metrics Row
            m1, m2, m3 = st.columns([1, 1, 2])
            with m1: st.metric("24h 成交量", f"${vol:,.0f}")
            with m2: st.metric("流动性", f"${liq:,.0f}")
            with m3:
                st.markdown(f"**风险等级**: <span style='color:{risk_color}'>{risk_level}</span>", unsafe_allow_html=True)
                st.markdown(f"**AI 建议**: {rec_text}")
                st.caption(f"理由: {rec_reason}")

            st.markdown("---")

            # Outcomes & Buy Buttons
            try:
                outcomes = json.loads(market.get("outcomes", "[]"))
                prices = json.loads(market.get("outcomePrices", "[]"))

                cols = st.columns(min(2, len(outcomes)))
                for i in range(min(2, len(outcomes))):
                    with cols[i]:
                        o_name = outcomes[i]
                        o_price = float(prices[i])

                        # Color logic
                        btn_type = "primary" if o_name.lower() == "yes" else "secondary"
                        color = "#21C35E" if o_name.lower() == "yes" else "#E94235"

                        st.markdown(
                            f'<div style="text-align:center; margin-bottom:5px;">'
                            f'<span style="color:{color}; font-weight:bold; font-size:1.2em;">{o_name}</span>'
                            f'<br/><span style="font-size:1.1em;">{o_price*100:.1f}¢</span>'
                            f'</div>',
                            unsafe_allow_html=True
                        )

                        # Buy Buttons
                        if st.button(f"买入 {o_name}", key=f"buy_{market.get('id')}_{o_name}", use_container_width=True, type=btn_type):
                            st.toast(f"正在构建买入 {o_name} 的订单...", icon="🛒")
                            # TODO: Trigger Buy Modal
            except Exception as e:
                st.error(f"解析市场数据出错: {e}")

if __name__ == "__main__":
    render_market_explorer()
