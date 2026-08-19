#!/bin/bash

# 获取脚本所在目录的绝对路径
PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$PROJECT_DIR"

echo "🚀 正在启动 Polymarket 量化交易系统..."

# 1. 启动基础设施 (数据库)
echo "📦 检查数据库服务..."
if ! docker-compose ps | grep "Up"; then
    echo "   正在启动 Docker 容器..."
    docker-compose up -d postgres influxdb
    echo "   等待数据库初始化 (10s)..."
    sleep 10
else
    echo "   数据库服务运行正常 ✅"
fi

# 2. 激活虚拟环境
source venv/bin/activate

# 3. 启动 Dashboard (后台运行)
if pgrep -f "streamlit run dashboard/app.py" > /dev/null; then
    echo "📊 Dashboard 已在运行 ✅ (http://localhost:8501)"
else
    echo "📊 启动 Dashboard..."
    nohup streamlit run dashboard/app.py --server.port 8501 --server.headless true --server.address 0.0.0.0 --browser.gatherUsageStats false > logs/dashboard.log 2>&1 &
    echo "   Dashboard 已启动 (PID: $!) -> http://localhost:8501"
fi

# 4. (可选) 启动实盘策略
# 目前仅作为示例，您可以取消注释来启用自动交易
# if pgrep -f "scripts/run_live_strategy.py" > /dev/null; then
#     echo "🤖 交易策略已在运行 ✅"
# else
#     echo "🤖 启动交易策略..."
#     nohup python scripts/run_live_strategy.py > logs/strategy.log 2>&1 &
#     echo "   策略已启动 (PID: $!)"
# fi

echo "✅ 系统启动完成！"
echo "   - 监控面板: http://localhost:8501"
echo "   - 日志目录: $PROJECT_DIR/logs/"
