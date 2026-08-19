"""
Polytrade AI Skill - 事件监控模块
监控 Twitter/X 和其他来源的事件信号
"""

import asyncio
import json
import logging
from typing import List, Dict, Any, Callable, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass

logger = logging.getLogger("polytrade_ai.events")

@dataclass
class EventSignal:
    """事件信号数据结构"""
    id: str
    source: str  # twitter, news, onchain
    event_type: str  # news, price_spike, large_trade, market_open
    title: str
    description: str
    timestamp: datetime
    relevance_score: float  # 0-10
    related_markets: List[str]  # 相关的Polymarket市场ID
    suggested_action: Optional[str] = None  # buy, sell, watch
    metadata: Dict[str, Any] = None


class EventMonitor:
    """事件监控器 - 聚合多个数据源"""

    def __init__(self):
        self.handlers: List[Callable[[EventSignal], None]] = []
        self.is_running = False
        self.last_check_times = {
            "twitter": datetime.now() - timedelta(hours=1),
            "news": datetime.now() - timedelta(hours=1),
            "onchain": datetime.now() - timedelta(minutes=5)
        }

        # 监控配置
        self.config = {
            "twitter_keywords": [
                "Polymarket", "prediction market", "crypto prediction",
                "election odds", "political betting", "Trump odds", "Biden odds"
            ],
            "twitter_accounts": [
                "Polymarket", "PolymarketWhales", "zhuanghong"
            ],
            "min_relevance_score": 6.0,  # 最小相关性分数
            "check_interval": 300  # 5分钟检查一次
        }

    def add_handler(self, handler: Callable[[EventSignal], None]):
        """添加事件处理器"""
        self.handlers.append(handler)

    def remove_handler(self, handler: Callable[[EventSignal], None]):
        """移除事件处理器"""
        if handler in self.handlers:
            self.handlers.remove(handler)

    async def start(self):
        """启动监控循环"""
        self.is_running = True
        logger.info("事件监控器启动")

        while self.is_running:
            try:
                # 检查各个数据源
                signals = []

                # 1. 检查 Twitter/X
                twitter_signals = await self._check_twitter()
                signals.extend(twitter_signals)

                # 2. 检查新闻
                news_signals = await self._check_news()
                signals.extend(news_signals)

                # 3. 检查链上数据
                onchain_signals = await self._check_onchain()
                signals.extend(onchain_signals)

                # 分发信号
                for signal in signals:
                    if signal.relevance_score >= self.config["min_relevance_score"]:
                        await self._dispatch_signal(signal)

                # 等待下次检查
                await asyncio.sleep(self.config["check_interval"])

            except Exception as e:
                logger.error(f"事件监控错误: {e}")
                await asyncio.sleep(60)  # 出错后1分钟重试

    def stop(self):
        """停止监控"""
        self.is_running = False
        logger.info("事件监控器停止")

    async def _check_twitter(self) -> List[EventSignal]:
        """检查 Twitter/X 数据源"""
        signals = []

        try:
            # 这里应该调用 x-search skill
            # 由于 x-search 是外部 skill，我们模拟其结果结构
            # 实际集成时需要通过 skill 调用

            # 示例：搜索关键词
            for keyword in self.config["twitter_keywords"]:
                # 模拟调用 x-search
                # result = await self._call_x_search(keyword)
                pass

            # 模拟返回一些信号（实际应该从 x-search 获取）
            self.last_check_times["twitter"] = datetime.now()

        except Exception as e:
            logger.error(f"Twitter检查失败: {e}")

        return signals

    async def _check_news(self) -> List[EventSignal]:
        """检查新闻源"""
        signals = []
        # TODO: 集成新闻API
        return signals

    async def _check_onchain(self) -> List[EventSignal]:
        """检查链上数据"""
        signals = []

        try:
            # 检查大额交易、价格波动等
            # 这里可以调用 Polytrade 的数据层
            pass

        except Exception as e:
            logger.error(f"链上检查失败: {e}")

        return signals

    async def _dispatch_signal(self, signal: EventSignal):
        """分发信号到所有处理器"""
        logger.info(f"分发事件信号: {signal.title} (相关度: {signal.relevance_score})")

        for handler in self.handlers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(signal)
                else:
                    handler(signal)
            except Exception as e:
                logger.error(f"事件处理器错误: {e}")

    def analyze_event_relevance(self, text: str, market_keywords: List[str]) -> float:
        """
        分析事件与Polymarket市场的相关性

        Returns:
            相关性分数 0-10
        """
        score = 0.0
        text_lower = text.lower()

        # 关键词匹配
        polymarket_keywords = ["polymarket", "prediction", "odds", "betting", "market"]
        for kw in polymarket_keywords:
            if kw in text_lower:
                score += 1.0

        # 市场特定关键词
        for mk in market_keywords:
            if mk.lower() in text_lower:
                score += 2.0

        # 情感词
        sentiment_keywords = {
            "positive": ["surge", "pump", "bullish", "moon", "breakout"],
            "negative": ["crash", "dump", "bearish", "collapse", "fud"],
            "urgent": ["breaking", "urgent", "alert", "now", "just"]
        }

        for word in sentiment_keywords["urgent"]:
            if word in text_lower:
                score += 1.5

        return min(score, 10.0)

    def create_signal_from_tweet(self, tweet_data: Dict[str, Any]) -> Optional[EventSignal]:
        """从推文数据创建事件信号"""
        text = tweet_data.get("text", "")
        author = tweet_data.get("author", "")

        # 分析相关性
        relevance = self.analyze_event_relevance(text, [])

        if relevance < self.config["min_relevance_score"]:
            return None

        # 确定信号类型
        event_type = "news"
        if any(word in text.lower() for word in ["pump", "surge", "up", "bullish"]):
            event_type = "price_spike"
        elif any(word in text.lower() for word in ["dump", "crash", "down", "bearish"]):
            event_type = "price_drop"

        return EventSignal(
            id=f"tw_{tweet_data.get('id', 'unknown')}",
            source="twitter",
            event_type=event_type,
            title=f"Tweet from @{author}",
            description=text[:200],
            timestamp=datetime.now(),
            relevance_score=relevance,
            related_markets=[],  # 需要进一步分析
            suggested_action="watch",
            metadata={"author": author, "url": tweet_data.get("url", "")}
        )


class SimpleNotifier:
    """简单通知器 - 用于测试"""

    def __init__(self, channel: str = "whatsapp"):
        self.channel = channel
        self.message_history: List[EventSignal] = []

    async def notify(self, signal: EventSignal):
        """发送通知"""
        self.message_history.append(signal)

        # 构建消息
        emoji_map = {
            "news": "📰",
            "price_spike": "🚀",
            "price_drop": "📉",
            "large_trade": "🐋",
            "market_open": "🚪"
        }

        emoji = emoji_map.get(signal.event_type, "📢")

        message = f"""{emoji} 事件提醒

{signal.title}
{signal.description}

相关度: {signal.relevance_score}/10
时间: {signal.timestamp.strftime("%H:%M")}
建议: {signal.suggested_action or "观望"}
"""

        # 这里应该调用实际的 WhatsApp/飞书发送
        logger.info(f"[通知] {message}")

        # 实际集成示例：
        # if self.channel == "whatsapp":
        #     await send_whatsapp_message(message)
        # elif self.channel == "feishu":
        #     await send_feishu_message(message)


# 全局监控器实例
_monitor: Optional[EventMonitor] = None

def get_monitor() -> EventMonitor:
    global _monitor
    if _monitor is None:
        _monitor = EventMonitor()
    return _monitor


# 便捷函数
def start_monitoring(handler: Optional[Callable] = None):
    """启动事件监控"""
    monitor = get_monitor()

    if handler:
        monitor.add_handler(handler)

    # 启动异步循环
    asyncio.create_task(monitor.start())
    return monitor


def stop_monitoring():
    """停止事件监控"""
    monitor = get_monitor()
    monitor.stop()


# 测试
if __name__ == "__main__":
    # 测试事件监控
    async def test_handler(signal: EventSignal):
        print(f"收到信号: {signal.title}")

    async def main():
        monitor = EventMonitor()
        monitor.add_handler(test_handler)

        # 运行10秒后停止
        task = asyncio.create_task(monitor.start())
        await asyncio.sleep(10)
        monitor.stop()
        await task

    asyncio.run(main())
