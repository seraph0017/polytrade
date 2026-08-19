"""
Polytrade AI Skill - WhatsApp 提醒模块
发送交易提醒和事件通知到 WhatsApp
"""

import os
import json
import logging
from typing import Optional, Dict, Any
from datetime import datetime
from dataclasses import asdict

# 导入事件信号
import sys
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.event_monitor import EventSignal

logger = logging.getLogger("polytrade_ai.whatsapp")

class WhatsAppNotifier:
    """WhatsApp 提醒发送器"""

    def __init__(self, target_number: Optional[str] = None):
        """
        初始化 WhatsApp 发送器

        Args:
            target_number: 目标手机号，默认为环境变量 POLYTRADE_WHATSAPP_NUMBER
        """
        self.target_number = target_number or os.getenv("POLYTRADE_WHATSAPP_NUMBER")
        self.enabled = bool(self.target_number)

        # 消息频率控制
        self.last_sent_time = {}
        self.min_interval = 60  # 同类型消息最少间隔60秒

    async def send_message(self, message: str, message_type: str = "general") -> bool:
        """
        发送 WhatsApp 消息

        Args:
            message: 消息内容
            message_type: 消息类型（用于频率控制）

        Returns:
            是否发送成功
        """
        # 频率控制
        now = datetime.now()
        if message_type in self.last_sent_time:
            elapsed = (now - self.last_sent_time[message_type]).total_seconds()
            if elapsed < self.min_interval:
                logger.debug(f"消息频率限制，跳过发送: {message_type}")
                return False

        try:
            # 这里应该调用实际的 WhatsApp 发送接口
            # 由于 WhatsApp 是通过 OpenClaw 网关发送的，我们需要通过适当的方式调用

            logger.info(f"[WhatsApp] 发送到 {self.target_number}:\n{message}")

            # 实际集成时使用：
            # from openclaw.tools import message
            # await message.send(
            #     target=self.target_number,
            #     content=message,
            #     channel="whatsapp"
            # )

            self.last_sent_time[message_type] = now
            return True

        except Exception as e:
            logger.error(f"WhatsApp 发送失败: {e}")
            return False

    async def send_event_alert(self, signal: EventSignal) -> bool:
        """
        发送事件提醒

        Args:
            signal: 事件信号
        """
        # 选择 emoji
        emoji_map = {
            "news": "📰",
            "price_spike": "🚀",
            "price_drop": "📉",
            "large_trade": "🐋",
            "market_open": "🚪",
            "expiry_reminder": "⏰",
            "arbitrage_opportunity": "💰"
        }
        emoji = emoji_map.get(signal.event_type, "📢")

        # 构建消息
        message = f"""{emoji} Polytrade 事件提醒

*{signal.title}*

{signal.description[:200]}{"..." if len(signal.description) > 200 else ""}

📊 相关度: {signal.relevance_score}/10
🕐 时间: {signal.timestamp.strftime("%m-%d %H:%M")}
💡 建议: {self._translate_action(signal.suggested_action)}

---
来自 Polytrade AI 监控
"""

        return await self.send_message(message, message_type=f"event_{signal.event_type}")

    async def send_trade_notification(self, trade_info: Dict[str, Any]) -> bool:
        """
        发送交易执行通知

        Args:
            trade_info: 交易信息字典
        """
        side = trade_info.get("side", "BUY")
        emoji = "🟢" if side == "BUY" else "🔴"

        message = f"""{emoji} 交易执行通知

方向: {side}
市场: {trade_info.get('market', 'Unknown')}
价格: ${trade_info.get('price', 0):.4f}
数量: {trade_info.get('size', 0):.2f}
金额: ${trade_info.get('notional', 0):.2f}

状态: {trade_info.get('status', 'Pending')}
时间: {datetime.now().strftime("%H:%M:%S")}
"""

        return await self.send_message(message, message_type="trade")

    async def send_pnl_summary(self, pnl_data: Dict[str, Any]) -> bool:
        """
        发送盈亏日报

        Args:
            pnl_data: 盈亏数据
        """
        total_pnl = pnl_data.get('total_pnl', 0)
        emoji = "🟢" if total_pnl >= 0 else "🔴"
        sign = "+" if total_pnl >= 0 else ""

        message = f"""{emoji} Polytrade 每日盈亏报告

📅 {pnl_data.get('date', datetime.now().strftime('%Y-%m-%d'))}

💰 盈亏统计
• 已实现盈亏: {sign}${pnl_data.get('realized_pnl', 0):.2f}
• 未实现盈亏: {sign}${pnl_data.get('unrealized_pnl', 0):.2f}
• 总盈亏: {sign}${total_pnl:.2f}

📈 交易统计
• 总交易: {pnl_data.get('total_trades', 0)} 笔
• 胜率: {pnl_data.get('win_rate', 0):.1f}%
• 最佳交易: +${pnl_data.get('best_trade', 0):.2f}
• 最差交易: ${pnl_data.get('worst_trade', 0):.2f}

---
Polytrade AI 自动发送
"""

        return await self.send_message(message, message_type="pnl_summary")

    async def send_price_alert(self, market: str, current_price: float,
                               reference_price: float, change_pct: float) -> bool:
        """
        发送价格异动提醒

        Args:
            market: 市场名称
            current_price: 当前价格
            reference_price: 参考价格
            change_pct: 变化百分比
        """
        emoji = "🚀" if change_pct > 0 else "📉"
        direction = "上涨" if change_pct > 0 else "下跌"

        message = f"""{emoji} 价格异动提醒

*{market}*

当前价格: {current_price:.4f}
参考价格: {reference_price:.4f}
变动: {change_pct:+.2f}% ({direction})

时间: {datetime.now().strftime("%H:%M:%S")}

建议: 关注市场动态，评估是否需要调整仓位
"""

        return await self.send_message(message, message_type="price_alert")

    async def send_arbitrage_alert(self, opportunity: Dict[str, Any]) -> bool:
        """
        发送套利机会提醒

        Args:
            opportunity: 套利机会信息
        """
        message = f"""💰 套利机会 detected

市场: {opportunity.get('market', 'Unknown')}
类型: {opportunity.get('type', 'Arbitrage')}

📊 机会详情
• 预期收益: {opportunity.get('expected_return', 0):.2f}%
• 到期时间: {opportunity.get('time_to_expiry', 'Unknown')}
• 流动性: {opportunity.get('liquidity', 'Unknown')}
• 置信度: {opportunity.get('confidence', 0):.0f}%

⚡ 建议操作
{opportunity.get('suggested_action', '请评估后手动执行')}

⚠️ 风险提示
{opportunity.get('risk_note', '市场有风险，投资需谨慎')}
"""

        return await self.send_message(message, message_type="arbitrage")

    async def send_system_alert(self, alert_type: str, message: str, severity: str = "info") -> bool:
        """
        发送系统警报

        Args:
            alert_type: 警报类型
            message: 警报消息
            severity: 严重程度 (info/warning/critical)
        """
        emoji_map = {
            "info": "ℹ️",
            "warning": "⚠️",
            "critical": "🚨"
        }
        emoji = emoji_map.get(severity, "ℹ️")

        formatted_message = f"""{emoji} 系统提醒 [{alert_type}]

{message}

时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""

        return await self.send_message(formatted_message, message_type=f"system_{alert_type}")

    def _translate_action(self, action: Optional[str]) -> str:
        """翻译建议操作为中文"""
        if not action:
            return "观望"

        translations = {
            "buy": "买入",
            "sell": "卖出",
            "watch": "观望",
            "hold": "持有",
            "close": "平仓",
            "increase": "加仓",
            "decrease": "减仓"
        }

        return translations.get(action.lower(), action)


# 便捷函数
async def send_whatsapp_notification(message: str, target: Optional[str] = None) -> bool:
    """发送 WhatsApp 通知的便捷函数"""
    notifier = WhatsAppNotifier(target_number=target)
    return await notifier.send_message(message)


# 测试
if __name__ == "__main__":
    async def test():
        notifier = WhatsAppNotifier()

        # 测试各类消息
        print("测试 1: 价格异动提醒")
        await notifier.send_price_alert(
            market="ETH 年底价格预测",
            current_price=0.85,
            reference_price=0.75,
            change_pct=13.3
        )

        print("\n测试 2: 盈亏日报")
        await notifier.send_pnl_summary({
            "date": "2026-02-19",
            "realized_pnl": 45.50,
            "unrealized_pnl": 12.30,
            "total_pnl": 57.80,
            "total_trades": 8,
            "win_rate": 62.5,
            "best_trade": 23.40,
            "worst_trade": -8.50
        })

        print("\n测试 3: 套利机会")
        await notifier.send_arbitrage_alert({
            "market": "美联储主席提名",
            "type": "到期套利",
            "expected_return": 5.3,
            "time_to_expiry": "18小时",
            "liquidity": "高",
            "confidence": 85,
            "suggested_action": "当前赔率0.95，建议买入持有至到期",
            "risk_note": "存在结果延迟公布风险"
        })

    asyncio.run(test())
