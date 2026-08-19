"""
Polytrade AI Skill - 意图识别模块
将自然语言转换为结构化命令
"""

import re
from typing import Dict, Any, Optional
from enum import Enum

class IntentType(Enum):
    CREATE_STRATEGY = "create_strategy"
    LIST_STRATEGIES = "list_strategies"
    START_STRATEGY = "start_strategy"
    STOP_STRATEGY = "stop_strategy"
    GET_STATUS = "get_status"
    GET_BALANCE = "get_balance"
    GET_POSITIONS = "get_positions"
    GET_PNL = "get_pnl"
    ANALYZE_MARKET = "analyze_market"
    SCAN_OPPORTUNITIES = "scan_opportunities"
    SET_ALERT = "set_alert"
    GET_EVENTS = "get_events"
    HELP = "help"
    UNKNOWN = "unknown"

class IntentParser:
    """自然语言意图解析器"""

    # 关键词映射
    KEYWORDS = {
        IntentType.CREATE_STRATEGY: [
            "创建", "新建", "生成", "写个", "做一个", "build", "create", "make",
            "机器人", "bot"
        ],
        IntentType.LIST_STRATEGIES: [
            "列出策略", "查看策略", "所有策略", "list strategies",
            "show strategies", "show all strategies", "my strategies"
        ],
        IntentType.START_STRATEGY: [
            "启动", "开始", "运行", "开启", "start", "run", "launch"
        ],
        IntentType.STOP_STRATEGY: [
            "停止", "关闭", "暂停", "stop", "halt", "pause", "shutdown"
        ],
        IntentType.GET_STATUS: [
            "状态", "status", "运行情况", "怎么样了"
        ],
        IntentType.GET_BALANCE: [
            "余额", "balance", "多少钱", "资产", "账户"
        ],
        IntentType.GET_POSITIONS: [
            "持仓", "positions", "持有", "买了什么", "portfolio"
        ],
        IntentType.GET_PNL: [
            "盈亏", "收益", "赚了", "赔了", "pnl", "profit", "loss", "return"
        ],
        IntentType.ANALYZE_MARKET: [
            "分析", "analyze", "怎么看", "评价", "预测", "forecast"
        ],
        IntentType.SCAN_OPPORTUNITIES: [
            "扫描", "发现", "机会", "scan", "opportunities", "arb", "套利"
        ],
        IntentType.SET_ALERT: [
            "提醒", "alert", "监控", "watch", "notify"
        ],
        IntentType.GET_EVENTS: [
            "事件", "新闻", "event", "news", "发生了什么"
        ],
        IntentType.HELP: [
            "帮助", "怎么用", "help", "?", "指南"
        ]
    }

    # 策略类型识别
    STRATEGY_PATTERNS = {
        "expiry_arbitrage": [
            "到期", "expiry", "到期套利", "即将到期", "时间窗口",
            "24小时", "48小时", "72小时", "临近到期"
        ],
        "market_making": [
            "做市", "market making", "挂单", "双边", "买卖",
            "提供流动性", "spread", "价差"
        ],
        "copy_trading": [
            "跟单", "复制", "copy", "跟着", "聪明钱", "鲸鱼",
            "地址", "wallet", "跟踪"
        ],
        "event_driven": [
            "事件", "event", "新闻", "公告", "消息驱动",
            "突发", "breaking"
        ],
        "momentum": [
            "动量", "趋势", "momentum", "突破", "放量",
            "成交量", "价格上涨", "下跌"
        ],
        "mean_reversion": [
            "均值回归", "reversion", "回调", "超卖", "超买"
        ]
    }

    def parse(self, text: str) -> Dict[str, Any]:
        """
        解析用户输入，返回结构化意图

        Returns:
            {
                "intent": IntentType,
                "confidence": float,
                "params": Dict[str, Any],
                "raw_text": str
            }
        """
        text_lower = text.lower()

        # 1. 识别主要意图
        intent_scores = {}
        for intent, keywords in self.KEYWORDS.items():
            score = sum(1 for kw in keywords if kw.lower() in text_lower)
            if score > 0:
                intent_scores[intent] = score

        if not intent_scores:
            return {
                "intent": IntentType.UNKNOWN,
                "confidence": 0.0,
                "params": {},
                "raw_text": text
            }

        # 选择得分最高的意图
        best_intent = max(intent_scores, key=intent_scores.get)
        confidence = min(intent_scores[best_intent] / 2, 1.0)  # 归一化

        # 2. 提取参数
        params = self._extract_params(text, best_intent)

        return {
            "intent": best_intent,
            "confidence": confidence,
            "params": params,
            "raw_text": text
        }

    def _extract_params(self, text: str, intent: IntentType) -> Dict[str, Any]:
        """根据意图类型提取参数"""
        params = {}
        text_lower = text.lower()

        if intent == IntentType.CREATE_STRATEGY:
            # 识别策略类型
            for strat_type, patterns in self.STRATEGY_PATTERNS.items():
                if any(p.lower() in text_lower for p in patterns):
                    params["strategy_type"] = strat_type
                    break

            # 提取数字参数
            # 赔率阈值
            odds_match = re.search(r'(\d+\.?\d*)\s*%', text)
            if odds_match:
                params["odds_threshold"] = float(odds_match.group(1)) / 100

            # 时间窗口
            time_match = re.search(r'(\d+)\s*(小时|h|hour)', text_lower)
            if time_match:
                params["time_window_hours"] = int(time_match.group(1))

            # 成交量倍数
            volume_match = re.search(r'(\d+)\s*倍', text)
            if volume_match:
                params["volume_multiplier"] = float(volume_match.group(1))

            # 目标地址（跟单用）
            address_match = re.search(r'0x[a-fA-F0-9]{40}', text)
            if address_match:
                params["target_address"] = address_match.group(0)

            # 滑点
            slippage_match = re.search(r'滑点[不]*超过\s*(\d+\.?\d*)\s*%', text)
            if slippage_match:
                params["max_slippage"] = float(slippage_match.group(1)) / 100

            # 仓位大小
            size_match = re.search(r'(\d+)\s*USDC', text)
            if size_match:
                params["order_size"] = int(size_match.group(1))

        elif intent == IntentType.START_STRATEGY or intent == IntentType.STOP_STRATEGY:
            # 提取策略名
            # 简单策略：找引号内的内容或特定关键词后的词
            name_match = re.search(r'["\']([^"\']+)["\']', text)
            if name_match:
                params["strategy_name"] = name_match.group(1)
            else:
                # 尝试提取跟在动词后的名词
                words = text.split()
                for i, word in enumerate(words):
                    if word in ["启动", "开始", "停止", "start", "stop", "run"] and i + 1 < len(words):
                        params["strategy_name"] = words[i + 1]
                        break

        elif intent == IntentType.GET_PNL:
            # 时间范围
            if "今日" in text or "今天" in text or "today" in text_lower:
                params["time_range"] = "today"
            elif "本周" in text or "week" in text_lower:
                params["time_range"] = "week"
            elif "本月" in text or "month" in text_lower:
                params["time_range"] = "month"
            elif "全部" in text or "all" in text_lower:
                params["time_range"] = "all"
            else:
                params["time_range"] = "today"  # 默认今日

        elif intent == IntentType.ANALYZE_MARKET:
            # 提取市场名或ID
            # 这里简化处理，实际可能需要查询市场列表匹配
            params["market_query"] = text  # 保留原文用于模糊匹配

        return params


# 单例模式
_parser = None

def get_parser() -> IntentParser:
    global _parser
    if _parser is None:
        _parser = IntentParser()
    return _parser


def parse_intent(text: str) -> Dict[str, Any]:
    """便捷函数"""
    return get_parser().parse(text)


# 测试
if __name__ == "__main__":
    test_inputs = [
        "创建一个到期套利策略，监控24小时内到期的市场，赔率大于0.9就买入100 USDC",
        "查看我的持仓",
        "启动策略 'ExpiryArb_001'",
        "分析美联储主席提名的市场",
        "扫描套利机会",
        "我今天赚了多少钱？"
    ]

    parser = IntentParser()
    for text in test_inputs:
        result = parser.parse(text)
        print(f"\n输入: {text}")
        print(f"意图: {result['intent'].value} (置信度: {result['confidence']:.2f})")
        print(f"参数: {result['params']}")
