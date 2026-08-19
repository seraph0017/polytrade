import streamlit as st
import json
import os
import sys
import asyncio
from datetime import datetime
import time

# Add project root to path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
if project_root not in sys.path:
    sys.path.append(project_root)

from execution.account import AccountManager
from ops.logger import logger

# --- Helper Functions ---
def run_async(coro):
    """Helper to run async code in Streamlit"""
    try:
        return asyncio.run(coro)
    except RuntimeError:
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(coro)

@st.cache_resource
def get_account_manager():
    return AccountManager()

# --- Persistence Layer ---
STATE_FILE = "strategy_state.json"
HISTORY_FILE = "strategy_history.json"

def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r") as f:
                return json.load(f)
        except:
            return []
    return []

def append_history(record):
    history = load_history()
    history.insert(0, record) # Newest first
    # Keep last 100 records
    if len(history) > 100:
        history = history[:100]
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)

# --- Page Logic ---
def render_strategy_center():
    st.set_page_config(page_title="策略控制中心", page_icon="🎮", layout="wide")
    st.title("🎮 策略控制中心 (Strategy Center)")

    # Load State
    if "active_strategies" not in st.session_state:
        st.session_state.active_strategies = load_state()

    # 添加AI策略提示
    ai_strategies = {k: v for k, v in st.session_state.active_strategies.items() if 'AI' in k}
    if ai_strategies:
        st.info(f"🤖 检测到 {len(ai_strategies)} 个AI策略运行中。点击查看 [AI策略监控页面](ai_strategy)")

    tab_monitor, tab_history = st.tabs(["🟢 运行监控 (Monitor)", "📜 执行记录 (History)"])

    with tab_history:
        st.subheader("策略执行记录")
        history_data = load_history()
        if not history_data:
            st.info("暂无执行记录 (No Executions Yet)")
        else:
            st.dataframe(
                history_data,
                width="stretch",
                hide_index=True,
                column_config={
                    "time": st.column_config.DatetimeColumn("Time", format="D MMM HH:mm:ss"),
                }
            )
            if st.button("清除历史记录"):
                if os.path.exists(HISTORY_FILE):
                    os.remove(HISTORY_FILE)
                    st.rerun()

    with tab_monitor:
        if not st.session_state.active_strategies:
            st.info("当前无运行中的策略。请在下方启动。")
        else:
            # Auto-refresh log loop
            # Check if we should auto refresh
            if st.toggle("自动刷新日志", value=True):
                time.sleep(2)
                st.rerun()

            for strat_name, strat_data in list(st.session_state.active_strategies.items()):
                with st.container(border=True):
                    s1, s2, s3 = st.columns([2, 4, 1])
                    with s1:
                        st.markdown(f"### {strat_name}")
                        st.caption(f"启动时间: {strat_data.get('start_time', 'N/A')}")
                        if strat_data.get('config'):
                            st.code(strat_data['config'], language="text")
                        st.markdown(f"<span style='color:#21C35E'>● {strat_data.get('status', 'Running')}</span>", unsafe_allow_html=True)
                    with s2:
                        # --- Strategy Logic Loop (Simulated Worker) ---
                        # In a real app, this should be a background process. Here we run it on render.

                        if "Copy_Trade" in strat_name:
                            target = strat_data.get('target_wallet')
                            if target:
                                # 1. Fetch Real Activity
                                acc = get_account_manager()
                                try:
                                    # Fetch last 3 activities
                                    activities = run_async(acc.get_activity(target, limit=3))

                                    # Check for new trades
                                    last_checked = strat_data.get('last_checked_ts', 0)
                                    found_new = False

                                    if activities:
                                        # Sort by timestamp desc just in case
                                        activities.sort(key=lambda x: x.get('timestamp', 0), reverse=True)
                                        latest_act = activities[0]
                                        ts = latest_act.get('timestamp', 0)

                                        # Update Status
                                        last_trade_time = datetime.fromtimestamp(ts).strftime('%H:%M:%S')
                                        strat_data['status'] = f"Running (Last Act: {last_trade_time})"

                                        # Logic: If timestamp > start_time AND timestamp > last_checked
                                        start_ts = strat_data.get('start_ts', 0)

                                        if ts > start_ts and ts > last_checked:
                                            # NEW TRADE FOUND!
                                            type_ = latest_act.get('type')
                                            if type_ == 'TRADE':
                                                side = latest_act.get('side', 'BUY')
                                                size = latest_act.get('size', 0)
                                                price = latest_act.get('price', 0)
                                                market = latest_act.get('title', 'Unknown')

                                                new_log = f"[{datetime.now().strftime('%H:%M:%S')}] 🚨 监测到新交易! {side} {size:.1f} @ {price:.2f} in {market[:20]}..."
                                                logger.info(f"[Strategy: {strat_name}] DETECTED TRADE: {side} {size} @ {price} on {market}")

                                                # Mock Execution for now (Safe Mode)
                                                new_log += " -> 模拟跟单成功 (Simulated)"
                                                logger.info(f"[Strategy: {strat_name}] EXECUTION (SIMULATED): Success")

                                                # Write to History
                                                record = {
                                                    "time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                                                    "strategy": strat_name,
                                                    "action": f"COPY {side}",
                                                    "market": market,
                                                    "price": price,
                                                    "size": size,
                                                    "status": "Success (Simulated)"
                                                }
                                                # Check if we already recorded this to avoid dupes in this simple loop
                                                last_hist = load_history()
                                                if not last_hist or last_hist[0].get('time') != record['time']:
                                                    append_history(record)

                                                if 'logs' not in strat_data: strat_data['logs'] = []
                                                strat_data['logs'].insert(0, new_log)
                                                found_new = True
                                                strat_data['last_checked_ts'] = ts
                                                save_state(st.session_state.active_strategies)

                                    if not found_new:
                                        # No new trade, maybe just log heartbeat occasionally
                                        import random
                                        if random.random() < 0.1:
                                            new_log = f"[{datetime.now().strftime('%H:%M:%S')}] 监控中... 暂无新交易"
                                            logger.info(f"[Strategy: {strat_name}] Monitoring... No new trades from target.")
                                            if 'logs' not in strat_data: strat_data['logs'] = []
                                            strat_data['logs'].insert(0, new_log)
                                            if len(strat_data['logs']) > 5: strat_data['logs'].pop()

                                except Exception as e:
                                    strat_data['status'] = f"Error: {str(e)[:20]}"
                                    logger.error(f"[Strategy: {strat_name}] Error: {e}")
                            else:
                                 strat_data['status'] = "Error: No Target"
                                 logger.warning(f"[Strategy: {strat_name}] No target wallet configured.")

                        else:
                            # Mock Logic for other strategies
                            import random
                            if random.random() < 0.2:
                                limit_info = strat_data.get('scan_limit', 100)
                                new_log = f"[{datetime.now().strftime('%H:%M:%S')}] 扫描 Top {limit_info} 市场... 暂无机会"

                                # Ensure logs list exists
                                if 'logs' not in strat_data: strat_data['logs'] = []
                                strat_data['logs'].insert(0, new_log)
                                if len(strat_data['logs']) > 5: strat_data['logs'].pop()

                                # Save updated logs to disk
                                save_state(st.session_state.active_strategies)

                        logs = strat_data.get('logs', [])
                        log_text = "<br>".join([f"<span style='font-family:monospace; font-size:12px; color:#aaa'>{l}</span>" for l in logs])
                        st.markdown(f"<div style='height:100px; overflow-y:auto; background-color:#111; padding:10px; border-radius:5px;'>{log_text}</div>", unsafe_allow_html=True)
                    with s3:
                        if st.button("停止", key=f"stop_{strat_name}", use_container_width=True):
                            del st.session_state.active_strategies[strat_name]
                            save_state(st.session_state.active_strategies)
                            st.rerun()

    st.markdown("---")

    # --- 2. Strategy Control (Bottom Section) ---
    st.subheader("🕹️ 策略控制 (Control Panel)")

    c_left, c_right = st.columns([1, 2])

    with c_left:
        strategy_options = [
            "稳定币套利 (Stable_Arb)",
            "临期套利 (Expiry_Arb)",
            "大概率套利 (High_Prob_Arb)",
            "聪明钱跟单 (Copy_Trade)",
            "合成套利 (Synthetic_Arb)",
            "深度做市 (Deep_MM)",
            "做市策略 (MM_Demo)",
            "事件驱动 (Event_X)"
        ]

        selected_strategies = st.multiselect("选择策略", strategy_options, default=["临期套利 (Expiry_Arb)"])

        # Global Config
        scan_limit = st.slider("扫描市场数量 (Limit)", 50, 1000, 100, step=50)

    with c_right:
        with st.container(border=True):
            st.markdown("#### 参数配置")

            # Dynamic Config Inputs based on selection
            expiry_window = 24
            min_odds = 0.92
            target_wallet = ""
            max_price_dev = 0.05

            has_expiry = any("Expiry" in s for s in selected_strategies)
            has_high_prob = any("High_Prob" in s for s in selected_strategies)
            has_copy = any("Copy_Trade" in s for s in selected_strategies)

            c1, c2 = st.columns(2)
            with c1:
                if has_expiry:
                    expiry_window = st.number_input("临期：时间窗口 (小时)", value=24)
                if has_copy:
                    target_wallet = st.text_input("跟单：目标地址", placeholder="0x...")
            with c2:
                if has_high_prob:
                    min_odds = st.number_input("大概率：最低胜率", 0.5, 0.99, 0.92)
                if has_copy:
                    max_price_dev = st.number_input("跟单：最大滑点", 0.0, 0.5, 0.05)

            st.caption("提示：未选中的策略将忽略上述参数。")

            # Action Buttons
            b1, b2 = st.columns(2)
            with b1:
                if st.button("▶ 批量启动", type="primary", use_container_width=True):
                    started_count = 0
                    for strategy in selected_strategies:
                        if strategy not in st.session_state.active_strategies:
                            # Config Desc
                            config_desc = f"Limit: {scan_limit}"
                            if "Expiry" in strategy: config_desc += f" | Win: {expiry_window}h"
                            if "High_Prob" in strategy: config_desc += f" | Odds: {min_odds}"
                            if "Copy_Trade" in strategy: config_desc += f" | Copy: {target_wallet[:6]}..."

                            st.session_state.active_strategies[strategy] = {
                                "status": "Running",
                                "start_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                "start_ts": int(time.time()), # Timestamp for comparison
                                "config": config_desc,
                                "target_wallet": target_wallet, # Store target
                                "scan_limit": scan_limit,
                                "max_price_dev": max_price_dev,
                                "logs": [f"[{datetime.now().strftime('%H:%M:%S')}] 策略启动..."]
                            }
                            started_count += 1

                    if started_count > 0:
                        save_state(st.session_state.active_strategies)
                        st.toast(f"启动了 {started_count} 个策略！", icon="🚀")
                        st.rerun()
                    else:
                        st.toast("所选策略已在运行中。", icon="⚠️")

            with b2:
                if st.button("⏹ 全部停止", use_container_width=True):
                    st.session_state.active_strategies = {}
                    save_state({})
                    st.toast("已停止所有策略。", icon="🛑")
                    st.rerun()

if __name__ == "__main__":
    render_strategy_center()
