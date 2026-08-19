import streamlit as st
import pandas as pd
import json
import os
import sys
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px

# Add project root to path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
if project_root not in sys.path:
    sys.path.append(project_root)

# Page config
st.set_page_config(page_title="AI策略监控", page_icon="🤖", layout="wide")

# Title
st.title("🤖 AI策略实时监控")
st.caption("AI生成的量化策略性能监控与交易记录")

# --- Helper Functions ---
def load_strategy_state():
    """加载策略状态"""
    state_file = "strategy_state.json"
    if os.path.exists(state_file):
        try:
            with open(state_file, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}

def load_strategy_history():
    """加载策略历史"""
    history_file = "strategy_history.json"
    if os.path.exists(history_file):
        try:
            with open(history_file, "r") as f:
                return json.load(f)
        except:
            return []
    return []

def get_ai_strategies(state):
    """筛选AI策略"""
    ai_strats = {}
    for name, data in state.items():
        if 'AI' in name or 'ai_' in data.get('file', ''):
            ai_strats[name] = data
    return ai_strats

def get_strategy_code_preview(file_name):
    """获取策略代码预览"""
    file_path = os.path.join(project_root, "strategy", "ai_generated", file_name)
    if os.path.exists(file_path):
        with open(file_path, "r") as f:
            code = f.read()
            # 提取关键参数
            params = {}
            for line in code.split('\n'):
                if 'time_window_hours' in line and '=' in line:
                    try:
                        params['time_window'] = int(line.split('=')[1].strip().split()[0])
                    except:
                        pass
                if 'odds_threshold' in line and '=' in line:
                    try:
                        params['odds_threshold'] = float(line.split('=')[1].strip().split()[0])
                    except:
                        pass
                if 'order_size' in line and '=' in line:
                    try:
                        val = line.split('=')[1].strip()
                        if 'min' in val:
                            params['order_size'] = val
                        else:
                            params['order_size'] = int(val.split()[0])
                    except:
                        pass
            return code, params
    return None, {}

# --- Load Data ---
state = load_strategy_state()
ai_strategies = get_ai_strategies(state)
history = load_strategy_history()

# --- Main Content ---
if not ai_strategies:
    st.info("暂无AI策略运行。使用 `/polytrade 创建策略` 命令生成策略。")
else:
    # Strategy Overview Cards
    st.subheader("📊 AI策略概览")

    col1, col2, col3, col4 = st.columns(4)

    running_count = sum(1 for s in ai_strategies.values() if s.get('status') == 'Running')
    stopped_count = len(ai_strategies) - running_count

    with col1:
        st.metric("运行中策略", running_count, delta=None)
    with col2:
        st.metric("已停止策略", stopped_count, delta=None)
    with col3:
        # 计算今日交易（如果有历史记录）
        today_trades = sum(1 for h in history if h.get('time', '').startswith(datetime.now().strftime('%Y-%m-%d')))
        st.metric("今日交易", today_trades, delta=None)
    with col4:
        st.metric("总策略数", len(ai_strategies), delta=None)

    st.markdown("---")

    # Strategy Details Tabs
    tabs = st.tabs(["运行监控", "策略代码", "交易历史", "性能分析"])

    # Tab 1: 运行监控
    with tabs[0]:
        st.subheader("🟢 运行中AI策略")

        for name, data in ai_strategies.items():
            if data.get('status') != 'Running':
                continue

            with st.container(border=True):
                c1, c2, c3 = st.columns([2, 3, 1])

                with c1:
                    st.markdown(f"### {name}")
                    st.caption(f"启动时间: {data.get('start_time', 'N/A')}")
                    st.markdown(f"<span style='color:#21C35E'>● 运行中</span>", unsafe_allow_html=True)

                    # 显示配置
                    config = data.get('config', '')
                    if config:
                        st.code(config, language="text")

                with c2:
                    # 显示日志
                    logs = data.get('logs', [])
                    if logs:
                        log_text = "<br>".join([f"<span style='font-family:monospace; font-size:12px; color:#aaa'>{l}</span>" for l in logs[-10:]])
                        st.markdown(f"<div style='height:150px; overflow-y:auto; background-color:#111; padding:10px; border-radius:5px;'>{log_text}</div>", unsafe_allow_html=True)
                    else:
                        st.info("暂无日志")

                with c3:
                    risk_level = data.get('risk_level', '未知')
                    risk_color = {'保守': 'green', '激进': 'red', '中等': 'orange'}.get(risk_level, 'gray')
                    st.markdown(f"**风险等级:** <span style='color:{risk_color}'>{risk_level}</span>", unsafe_allow_html=True)

                    if st.button("停止", key=f"stop_ai_{name}", use_container_width=True):
                        data['status'] = 'Stopped'
                        data['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] 手动停止")
                        with open("strategy_state.json", "w") as f:
                            json.dump(state, f, indent=2)
                        st.rerun()

                    if st.button("查看代码", key=f"view_code_{name}", use_container_width=True):
                        st.session_state['view_code_file'] = data.get('file', '')

        # 已停止策略
        st.subheader("🔴 已停止AI策略")
        stopped_strats = {k: v for k, v in ai_strategies.items() if v.get('status') != 'Running'}

        if stopped_strats:
            for name, data in stopped_strats.items():
                with st.expander(f"{name} (已停止)"):
                    st.caption(f"启动时间: {data.get('start_time', 'N/A')}")
                    st.caption(f"配置: {data.get('config', 'N/A')}")

                    logs = data.get('logs', [])
                    if logs:
                        st.markdown("**日志:**")
                        for log in logs[-5:]:
                            st.text(log)

    # Tab 2: 策略代码
    with tabs[1]:
        st.subheader("📜 AI生成策略代码")

        # 列出所有AI策略文件
        ai_generated_dir = os.path.join(project_root, "strategy", "ai_generated")
        if os.path.exists(ai_generated_dir):
            files = [f for f in os.listdir(ai_generated_dir) if f.endswith('.py')]

            if files:
                selected_file = st.selectbox("选择策略文件", files)

                if selected_file:
                    code, params = get_strategy_code_preview(selected_file)

                    if code:
                        # 显示提取的参数
                        if params:
                            st.markdown("**📋 策略参数:**")
                            param_cols = st.columns(len(params))
                            for i, (k, v) in enumerate(params.items()):
                                with param_cols[i]:
                                    st.metric(k.replace('_', ' ').title(), v)

                        # 显示代码
                        st.markdown("**💻 完整代码:**")
                        st.code(code, language="python")
            else:
                st.info("暂无AI策略文件")
        else:
            st.info("AI策略目录不存在")

    # Tab 3: 交易历史
    with tabs[2]:
        st.subheader("📈 AI策略交易历史")

        # 过滤AI策略的交易记录
        ai_history = [h for h in history if 'AI' in h.get('strategy', '')]

        if ai_history:
            # 创建DataFrame
            df = pd.DataFrame(ai_history)

            # 时间筛选
            time_filter = st.selectbox("时间范围", ["全部", "今日", "本周", "本月"])

            if time_filter == "今日":
                today = datetime.now().strftime('%Y-%m-%d')
                df = df[df['time'].str.startswith(today)]
            elif time_filter == "本周":
                week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
                df = df[df['time'] >= week_ago]
            elif time_filter == "本月":
                month_ago = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
                df = df[df['time'] >= month_ago]

            # 显示表格
            st.dataframe(df, use_container_width=True, hide_index=True)

            # 统计图表
            if not df.empty and 'action' in df.columns:
                st.markdown("---")
                st.subheader("📊 交易统计")

                col1, col2 = st.columns(2)

                with col1:
                    # 交易类型分布
                    action_counts = df['action'].value_counts()
                    fig = px.pie(values=action_counts.values, names=action_counts.index,
                                title="交易类型分布")
                    st.plotly_chart(fig, use_container_width=True)

                with col2:
                    # 策略交易次数
                    strat_counts = df['strategy'].value_counts()
                    fig = px.bar(x=strat_counts.index, y=strat_counts.values,
                                title="各策略交易次数")
                    st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("暂无AI策略交易记录")

    # Tab 4: 性能分析
    with tabs[3]:
        st.subheader("📊 AI策略性能分析")

        # 模拟性能数据（实际应从真实交易数据计算）
        st.info("性能分析功能开发中...")

        st.markdown("""
        **计划功能:**
        - 收益率曲线
        - 胜率统计
        - 最大回撤
        - 夏普比率
        - 策略对比
        """)

# --- Sidebar ---
with st.sidebar:
    st.title("🤖 AI策略中心")
    st.success("系统状态: 在线 🟢")

    st.markdown("---")
    st.markdown("### 快捷操作")
    st.page_link("strategy_center.py", label="🎮 策略控制中心", icon="🎮")
    st.page_link("market_explorer.py", label="🔍 市场浏览器", icon="🔍")
    st.page_link("../app.py", label="📊 主控制台", icon="📊")

    st.markdown("---")
    st.markdown("### AI策略说明")
    st.caption("""
    AI策略通过自然语言生成，支持:
    - 到期套利
    - 做市策略
    - 事件驱动
    - 聪明钱跟单

    使用 `/polytrade` 命令创建
    """)

    st.markdown("---")
    st.caption("版本 v2.0 | AI增强版")
