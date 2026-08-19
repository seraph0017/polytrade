#!/bin/bash

# 获取脚本所在目录
PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$PROJECT_DIR"

echo "🛑 正在停止 Polymarket 量化交易系统..."

# 1. 停止 Dashboard
echo "📊 停止 Dashboard..."
pkill -f "streamlit run dashboard/app.py"

# 2. 停止策略
echo "🤖 停止交易策略..."
pkill -f "scripts/run_live_strategy.py"

# 3. (可选) 停止数据库
# docker-compose down

echo "✅ 所有服务已停止。"
