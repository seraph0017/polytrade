"""
Polytrade AI Skill - 命令处理器
整合所有功能，处理用户命令
"""

import os
import sys
import json
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime

# Add both the Skill package and the parent project to the import path.
skill_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
project_root = os.path.dirname(skill_root)
if skill_root not in sys.path:
    sys.path.insert(0, skill_root)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.intent_parser import parse_intent, IntentType
from src.strategy_generator import generate_strategy, create_and_save_strategy
from src.event_monitor import EventMonitor, EventSignal, SimpleNotifier
from src.whatsapp_notifier import WhatsAppNotifier

class PolytradeAI:
    """Polytrade AI 助手主类"""

    def __init__(self):
        self.event_monitor: Optional[EventMonitor] = None
        self.notifier = SimpleNotifier(channel="whatsapp")
        self.whatsapp = WhatsAppNotifier()
        self.active_strategies: Dict[str, Any] = {}

    async def handle_command(self, text: str) -> str:
        """
        处理用户命令，返回回复文本

        Args:
            text: 用户输入的自然语言

        Returns:
            回复文本
        """
        # 1. 解析意图
        intent_result = parse_intent(text)
        intent = intent_result["intent"]
        params = intent_result["params"]
        confidence = intent_result["confidence"]

        # 置信度太低时询问
        if confidence < 0.3:
            return self._format_response("unclear", {
                "message": "我没太理解你的意思。你可以说：\n- 创建一个到期套利策略\n- 查看我的持仓\n- 扫描套利机会"
            })

        # 2. 根据意图执行操作
        try:
            if intent == IntentType.CREATE_STRATEGY:
                return await self._handle_create_strategy(text, params)

            elif intent == IntentType.LIST_STRATEGIES:
                return await self._handle_list_strategies()

            elif intent == IntentType.START_STRATEGY:
                return await self._handle_start_strategy(params)

            elif intent == IntentType.STOP_STRATEGY:
                return await self._handle_stop_strategy(params)

            elif intent == IntentType.GET_BALANCE:
                return await self._handle_get_balance()

            elif intent == IntentType.GET_POSITIONS:
                return await self._handle_get_positions()

            elif intent == IntentType.GET_PNL:
                return await self._handle_get_pnl(params)

            elif intent == IntentType.ANALYZE_MARKET:
                return await self._handle_analyze_market(params)

            elif intent == IntentType.SCAN_OPPORTUNITIES:
                return await self._handle_scan_opportunities()

            elif intent == IntentType.GET_EVENTS:
                return await self._handle_get_events()

            elif intent == IntentType.SET_ALERT:
                return await self._handle_set_alert(params)

            elif intent == IntentType.HELP:
                return self._handle_help()

            else:
                return self._format_response("unknown", {"message": "暂不支持此功能"})

        except Exception as e:
            return self._format_response("error", {"message": f"处理命令时出错: {str(e)}"})

    async def _handle_create_strategy(self, description: str, params: Dict[str, Any]) -> str:
        """处理创建策略命令"""
        # 生成策略
        strategy_info = generate_strategy(description, params)

        # 保存策略代码
        from src.strategy_generator import StrategyGenerator
        generator = StrategyGenerator()
        saved = generator.save_strategy(strategy_info)

        if not saved:
            return self._format_response("error", {"message": "保存策略文件失败"})

        # 记录活跃策略
        self.active_strategies[strategy_info["strategy_id"]] = {
            "name": strategy_info["strategy_name"],
            "type": strategy_info["strategy_type"],
            "status": "created",
            "created_at": datetime.now().isoformat()
        }

        # 构建回复
        result = {
            "strategy_name": strategy_info["strategy_name"],
            "strategy_type": strategy_info["strategy_type"],
            "class_name": strategy_info["class_name"],
            "file_path": strategy_info["file_path"],
            "params": strategy_info["params"],
            "code_preview": strategy_info["code"][:500] + "..." if len(strategy_info["code"]) > 500 else strategy_info["code"]
        }

        return self._format_response("strategy_created", result)

    async def _handle_list_strategies(self) -> str:
        """列出所有策略"""
        strategies = []

        # 从文件系统加载 AI 生成的策略
        ai_strategy_dir = os.path.join(project_root, "strategy", "ai_generated")
        if os.path.exists(ai_strategy_dir):
            for file in os.listdir(ai_strategy_dir):
                if file.endswith(".py"):
                    strategies.append({
                        "name": file.replace(".py", ""),
                        "type": "AI生成",
                        "source": "file"
                    })

        # 加载活跃策略状态
        for strat_id, strat_info in self.active_strategies.items():
            strategies.append({
                "name": strat_info["name"],
                "type": strat_info["type"],
                "status": strat_info["status"],
                "source": "active"
            })

        return self._format_response("strategy_list", {"strategies": strategies})

    async def _handle_start_strategy(self, params: Dict[str, Any]) -> str:
        """启动策略"""
        strategy_name = params.get("strategy_name", "unknown")

        # TODO: 实际启动策略的逻辑
        # 这里需要调用策略层的启动代码

        if strategy_name in self.active_strategies:
            self.active_strategies[strategy_name]["status"] = "running"

        return self._format_response("strategy_started", {
            "strategy_name": strategy_name,
            "message": f"策略 {strategy_name} 已启动"
        })

    async def _handle_stop_strategy(self, params: Dict[str, Any]) -> str:
        """停止策略"""
        strategy_name = params.get("strategy_name", "unknown")

        if strategy_name in self.active_strategies:
            self.active_strategies[strategy_name]["status"] = "stopped"

        return self._format_response("strategy_stopped", {
            "strategy_name": strategy_name,
            "message": f"策略 {strategy_name} 已停止"
        })

    async def _handle_get_balance(self) -> str:
        """获取账户余额"""
        try:
            from execution.account import AccountManager
            acc = AccountManager()

            # 获取代理钱包和余额
            proxy = await acc.get_proxy_wallet()
            balance = acc.get_usdc_balance(proxy)
            portfolio_value = await acc.get_portfolio_value(proxy)

            return self._format_response("balance", {
                "usdc_balance": balance,
                "portfolio_value": portfolio_value,
                "total": balance + portfolio_value
            })
        except Exception as e:
            return self._format_response("error", {"message": f"获取余额失败: {e}"})

    async def _handle_get_positions(self) -> str:
        """获取持仓"""
        try:
            from execution.account import AccountManager
            from data.gamma import GammaClient

            acc = AccountManager()
            gamma = GammaClient()

            proxy = await acc.get_proxy_wallet()
            positions = await acc.get_positions(proxy)

            # 丰富持仓信息
            enriched_positions = []
            for pos in positions:
                asset_id = pos.get("asset")
                if asset_id:
                    # 获取市场详情
                    markets = await gamma.get_markets(token_id=asset_id)
                    if markets:
                        market = markets[0]
                        pos["market_title"] = market.get("question", "Unknown")

                enriched_positions.append(pos)

            return self._format_response("positions", {"positions": enriched_positions})
        except Exception as e:
            return self._format_response("error", {"message": f"获取持仓失败: {e}"})

    async def _handle_get_pnl(self, params: Dict[str, Any]) -> str:
        """获取盈亏"""
        time_range = params.get("time_range", "today")

        # TODO: 实际计算盈亏
        # 这里需要查询历史交易记录

        return self._format_response("pnl", {
            "time_range": time_range,
            "realized_pnl": 0,
            "unrealized_pnl": 0,
            "total_pnl": 0,
            "message": "盈亏统计功能开发中"
        })

    async def _handle_analyze_market(self, params: Dict[str, Any]) -> str:
        """分析市场"""
        market_query = params.get("market_query", "")

        try:
            from data.gamma import GammaClient
            gamma = GammaClient()

            # 搜索市场
            markets = await gamma.get_markets(limit=5)

            # 简单匹配
            matching_markets = []
            for m in markets:
                if market_query.lower() in m.get("question", "").lower():
                    matching_markets.append(m)

            if matching_markets:
                market = matching_markets[0]
                return self._format_response("market_analysis", {
                    "market": market,
                    "analysis": "AI分析结果将在这里显示"
                })
            else:
                return self._format_response("error", {"message": "未找到匹配的市场"})

        except Exception as e:
            return self._format_response("error", {"message": f"市场分析失败: {e}"})

    async def _handle_scan_opportunities(self) -> str:
        """扫描套利机会"""
        # TODO: 实现套利扫描逻辑
        return self._format_response("opportunities", {
            "opportunities": [],
            "message": "套利扫描功能开发中，将扫描到期套利、跨市场套利等机会"
        })

    async def _handle_get_events(self) -> str:
        """获取事件"""
        if self.event_monitor is None:
            return self._format_response("error", {"message": "事件监控未启动"})

        # 返回最近的事件
        return self._format_response("events", {
            "events": [],
            "message": "最近无重大事件"
        })

    async def _handle_set_alert(self, params: Dict[str, Any]) -> str:
        """设置提醒"""
        # 启动事件监控
        if self.event_monitor is None:
            self.event_monitor = EventMonitor()
            # 添加 WhatsApp 通知处理器
            self.event_monitor.add_handler(self._whatsapp_event_handler)
            asyncio.create_task(self.event_monitor.start())

        return self._format_response("alert_set", {
            "message": "事件监控已启动，将通过 WhatsApp 发送重要提醒"
        })

    async def _whatsapp_event_handler(self, signal: EventSignal):
        """处理事件信号并发送 WhatsApp 通知"""
        await self.whatsapp.send_event_alert(signal)

    def _handle_help(self) -> str:
        """帮助信息"""
        help_text = """
🎮 Polytrade AI 助手使用指南

【策略管理】
- 创建一个到期套利策略，监控24小时内到期的市场
- 查看所有策略
- 启动策略 [策略名]
- 停止策略 [策略名]

【账户查询】
- 查看余额
- 查看持仓
- 我今天赚了多少钱？
- 本周盈亏

【市场分析】
- 分析 [市场名称] 市场
- 扫描套利机会
- 查看最近事件

【事件监控】
- 开启事件提醒
- 监控 Twitter 快讯

💡 提示：可以直接用自然语言描述你的需求
        """
        return help_text

    def _format_response(self, response_type: str, data: Dict[str, Any]) -> str:
        """格式化响应文本"""

        if response_type == "strategy_created":
            return f"""✅ 策略已生成

📋 {data['strategy_name']}
类型: {data['strategy_type']}
类名: {data['class_name']}

🔧 参数:
{json.dumps(data['params'], indent=2, ensure_ascii=False)}

💾 保存路径:
{data['file_path']}

⚡ 操作: [启动] [查看完整代码] [修改参数]
"""

        elif response_type == "strategy_list":
            if not data['strategies']:
                return "暂无策略，使用「创建一个到期套利策略」来开始"

            lines = ["📊 策略列表"]
            for s in data['strategies']:
                status = s.get('status', 'available')
                lines.append(f"  • {s['name']} ({s['type']}) - {status}")
            return "\n".join(lines)

        elif response_type == "balance":
            return f"""💰 账户概览

USDC余额: ${data['usdc_balance']:,.2f}
持仓市值: ${data['portfolio_value']:,.2f}
总资产: ${data['total']:,.2f}
"""

        elif response_type == "positions":
            positions = data.get('positions', [])
            if not positions:
                return "暂无持仓"

            lines = ["📈 持仓列表"]
            for p in positions:
                title = p.get('market_title', p.get('asset', 'Unknown'))[:30]
                size = p.get('size', 0)
                price = p.get('avgPrice', 0)
                lines.append(f"  • {title}: {size} @ ${price:.3f}")
            return "\n".join(lines)

        elif response_type == "error":
            return f"❌ {data['message']}"

        elif response_type == "unclear":
            return data['message']

        else:
            return json.dumps(data, indent=2, ensure_ascii=False)


# 全局实例
_ai_instance: Optional[PolytradeAI] = None

def get_ai() -> PolytradeAI:
    global _ai_instance
    if _ai_instance is None:
        _ai_instance = PolytradeAI()
    return _ai_instance


# 便捷函数
async def handle_polytrade_command(text: str) -> str:
    """处理 Polytrade 命令的便捷函数"""
    ai = get_ai()
    return await ai.handle_command(text)


# 测试
if __name__ == "__main__":
    async def test():
        ai = PolytradeAI()

        test_commands = [
            "创建一个到期套利策略，监控24小时内到期的市场，赔率大于0.9就买入",
            "查看我的持仓",
            "我今天赚了多少钱？"
        ]

        for cmd in test_commands:
            print(f"\n{'='*50}")
            print(f"输入: {cmd}")
            print(f"{'='*50}")
            response = await ai.handle_command(cmd)
            print(response)

    asyncio.run(test())
