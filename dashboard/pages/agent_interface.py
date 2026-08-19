import streamlit as st
import json
import asyncio
from datetime import datetime
import os
import sys

sys.path.insert(0, os.getcwd())

from a2a_interface import A2AInterface, A2ARequest, InteractiveA2A
from tool_interface import PolytradeTool

# 页面配置
st.set_page_config(
    page_title="Polytrade AI - Agent Interface",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化
@st.cache_resource
def get_interface():
    return A2AInterface()

interface = get_interface()
tool = PolytradeTool()

# 样式
def apply_custom_css():
    st.markdown("""
    <style>
    .stApp {
        background-color: #0e1117;
    }
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #00d4ff, #7c3aed);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .card {
        background: linear-gradient(135deg, #1e293b, #0f172a);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #00d4ff;
    }
    .metric-label {
        color: #94a3b8;
        font-size: 0.9rem;
    }
    .success-text { color: #22c55e; }
    .warning-text { color: #f59e0b; }
    .error-text { color: #ef4444; }
    .json-box {
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 1rem;
        font-family: 'Courier New', monospace;
        font-size: 0.85rem;
        overflow-x: auto;
    }
    </style>
    """, unsafe_allow_html=True)

apply_custom_css()

# 侧边栏
with st.sidebar:
    st.markdown("## 🤖 Agent Tools")
    st.markdown("---")

    # 快速操作
    st.markdown("### 快速操作")

    if st.button("💰 查询余额", use_container_width=True):
        st.session_state['command'] = 'balance'

    if st.button("📊 查看持仓", use_container_width=True):
        st.session_state['command'] = 'positions'

    if st.button("🔍 扫描市场", use_container_width=True):
        st.session_state['command'] = 'scan'

    if st.button("📈 策略状态", use_container_width=True):
        st.session_state['command'] = 'strategy'

    st.markdown("---")
    st.markdown("### 系统状态")

    # 显示简单状态
    st.success("🟢 在线")
    st.info(f"🕐 {datetime.now().strftime('%H:%M:%S')}")

# 主界面
st.markdown('<h1 class="main-header">Polytrade AI Interface</h1>', unsafe_allow_html=True)
st.markdown("专为 AI 助手设计的交互界面")

# 标签页
tab1, tab2, tab3 = st.tabs(["💬 对话模式", "🔧 工具调用", "📊 监控面板"])

# Tab 1: 对话模式
with tab1:
    st.markdown("### 自然语言交互")

    # 初始化对话历史
    if 'chat_history' not in st.session_state:
        st.session_state['chat_history'] = []

    # 显示历史
    for msg in st.session_state['chat_history']:
        if msg['role'] == 'user':
            with st.chat_message("user"):
                st.write(msg['content'])
        else:
            with st.chat_message("assistant"):
                st.write(msg['content'])
                if 'json' in msg:
                    with st.expander("查看原始数据"):
                        st.code(msg['json'], language='json')

    # 输入框
    user_input = st.chat_input("输入命令或自然语言...")

    if user_input:
        # 添加用户消息
        st.session_state['chat_history'].append({
            'role': 'user',
            'content': user_input
        })

        # 处理
        with st.spinner("处理中..."):
            try:
                request = A2ARequest.from_natural_language(user_input)
                response = asyncio.run(interface.process(request))

                # 添加助手消息
                st.session_state['chat_history'].append({
                    'role': 'assistant',
                    'content': response.message,
                    'json': response.to_json()
                })

                st.rerun()
            except Exception as e:
                st.error(f"错误: {e}")

# Tab 2: 工具调用
with tab2:
    st.markdown("### 结构化工具调用")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("#### 选择工具")

        tool_name = st.selectbox(
            "工具",
            ["balance", "positions", "scan", "analyze", "strategy", "status"]
        )

        params = {}

        if tool_name == "scan":
            params['strategy'] = st.selectbox(
                "策略",
                ["expiry", "calendar"]
            )

        elif tool_name == "analyze":
            params['market_id'] = st.text_input("市场ID", placeholder="输入市场ID...")

        execute = st.button("执行", type="primary", use_container_width=True)

    with col2:
        st.markdown("#### 执行结果")

        if execute or 'command' in st.session_state:
            cmd = st.session_state.pop('command', tool_name)

            with st.spinner("执行中..."):
                try:
                    result = asyncio.run(tool.execute(cmd, **params))
                    data = json.loads(result)

                    # 显示结果
                    if data.get('success'):
                        st.success(data.get('message', '成功'))
                    else:
                        st.error(data.get('message', '失败'))

                    # 显示数据
                    st.json(data.get('data', {}))

                    # 建议
                    if data.get('suggestions'):
                        st.markdown("#### 💡 建议")
                        for suggestion in data['suggestions']:
                            st.markdown(f"- {suggestion}")

                except Exception as e:
                    st.error(f"执行错误: {e}")

# Tab 3: 监控面板
with tab3:
    st.markdown("### 实时监控")

    # 获取数据
    try:
        balance_result = asyncio.run(tool.get_balance())
        balance_data = json.loads(balance_result)

        positions_result = asyncio.run(tool.get_positions())
        positions_data = json.loads(positions_result)

        strategy_result = asyncio.run(tool.get_strategies())
        strategy_data = json.loads(strategy_result)

        # 指标卡
        cols = st.columns(4)

        with cols[0]:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(f'<div class="metric-value">${balance_data.get("data", {}).get("total_value", 0):.2f}</div>', unsafe_allow_html=True)
            st.markdown('<div class="metric-label">账户总价值</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with cols[1]:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(f'<div class="metric-value">{positions_data.get("data", {}).get("total_positions", 0)}</div>', unsafe_allow_html=True)
            st.markdown('<div class="metric-label">持仓数量</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with cols[2]:
            strategies = strategy_data.get('data', {}).get('active_strategies', [])
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(f'<div class="metric-value">{len(strategies)}</div>', unsafe_allow_html=True)
            st.markdown('<div class="metric-label">运行中策略</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with cols[3]:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(f'<div class="metric-value">{datetime.now().strftime("%H:%M")}</div>', unsafe_allow_html=True)
            st.markdown('<div class="metric-label">最后更新</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # 详细信息
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 持仓详情")
            positions = positions_data.get('data', {}).get('positions', [])
            if positions:
                for pos in positions[:5]:
                    with st.expander(f"{pos.get('market', 'Unknown')[:40]}..."):
                        st.json(pos)
            else:
                st.info("暂无持仓")

        with col2:
            st.markdown("#### 策略状态")
            for strat in strategies:
                status_color = "🟢" if strat.get('status') == 'running' else "🔴"
                st.markdown(f"{status_color} **{strat.get('name')}**")
                st.caption(f"频率: {strat.get('frequency')} | 上次运行: {strat.get('last_run', 'N/A')}")

    except Exception as e:
        st.error(f"加载数据失败: {e}")

# 底部
st.markdown("---")
st.caption("Polytrade AI v1.0 | A2A Interface | Powered by OpenClaw")
