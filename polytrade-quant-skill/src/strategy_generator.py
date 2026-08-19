"""
Polytrade AI Skill - 策略生成器
将自然语言描述转换为可执行的策略代码
"""

import os
import sys
from typing import Dict, Any, Optional
from datetime import datetime

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

class StrategyGenerator:
    """策略代码生成器"""

    # 策略模板
    TEMPLATES = {
        "expiry_arbitrage": '''"""
{strategy_name} - 到期套利策略
生成时间: {timestamp}
用户描述: {user_description}
"""

from strategy.base import StrategyBase
from data.models import OrderBookTick
from execution.account import AccountManager
import logging
import os
from datetime import datetime, timedelta

logger = logging.getLogger("polymarket_trade.strategy.{strategy_id}")

# 风控配置
MAX_DAILY_LOSS = float(os.getenv("MAX_DAILY_LOSS_USDC", 500))
MAX_POSITION = float(os.getenv("MAX_POSITION_USDC", 2000))
MAX_ORDER_SIZE = float(os.getenv("MAX_ORDER_SIZE_USDC", 500))

class {class_name}(StrategyBase):
    """
    到期套利策略
    逻辑：监控即将到期的市场，当赔率满足条件时买入，持有至到期

    风控措施：
    - 单日亏损达到 MAX_DAILY_LOSS 自动停止
    - 单市场持仓不超过 MAX_POSITION
    - 单笔订单不超过 MAX_ORDER_SIZE
    """

    def __init__(self, name: str):
        super().__init__(name)
        self.time_window_hours = {time_window_hours}  # 到期时间窗口
        self.odds_threshold = {odds_threshold}  # 赔率阈值
        self.order_size = min({order_size}, 500)  # 单笔交易大小（上限500 USDC）
        self.target_token_id = None
        self.daily_pnl = 0  # 当日盈亏
        self.last_pnl_reset = datetime.now().date()
        self.account_manager = AccountManager()

    async def on_start(self):
        logger.info(f"到期套利策略启动: {{self.name}}")
        logger.info(f"参数: 时间窗口={{self.time_window_hours}}h, 赔率阈值={{self.odds_threshold}}, 仓位={{self.order_size}}")
        logger.info(f"风控: 日亏限制=${{MAX_DAILY_LOSS}}, 单仓限制=$2000, 单订单限制=${{MAX_ORDER_SIZE}}")

    async def on_stop(self):
        await self.cancel_all()
        logger.info(f"策略停止: {{self.name}}, 当日盈亏: ${{self.daily_pnl:.2f}}")

    def _check_risk_limits(self) -> bool:
        """检查风控限制"""
        # 重置每日盈亏
        today = datetime.now().date()
        if today != self.last_pnl_reset:
            self.daily_pnl = 0
            self.last_pnl_reset = today

        # 检查单日亏损
        if self.daily_pnl <= -500:
            logger.warning(f"风控触发: 单日亏损已达 ${{abs(self.daily_pnl):.2f}}，停止交易")
            return False
        return True

    async def on_tick(self, tick: OrderBookTick):
        # 风控检查
        if not self._check_risk_limits():
            self.running = False
            return

        # 过滤目标市场
        if self.target_token_id and tick.token_id != self.target_token_id:
            return

        if not tick.bids or not tick.asks:
            return

        best_bid = tick.bids[0][0]
        best_ask = tick.asks[0][0]
        mid_price = (best_bid + best_ask) / 2

        # 套利逻辑：赔率 > 阈值，说明价格偏离，买入等待回归
        if mid_price >= self.odds_threshold:
            # 检查是否已有持仓
            current_position_value = self.positions.get(tick.token_id, 0) * mid_price

            # 检查单市场持仓限制
            if current_position_value >= 2000:
                logger.debug(f"持仓已达上限: {{current_position_value:.2f}} / {{2000}}")
                return

            # 计算可买入数量
            max_buy_value = min(self.order_size, 2000 - current_position_value)
            max_buy_size = max_buy_value / mid_price

            if max_buy_size > 0:
                # 买入
                order_id = await self.place_limit_order(
                    token_id=tick.token_id,
                    price=round(best_ask, 2),
                    size=round(max_buy_size, 2),
                    side="BUY"
                )
                if order_id:
                    logger.info(f"买入执行: {{tick.token_id}} @ {{best_ask}}, 数量={{max_buy_size:.2f}}, 金额={{max_buy_value:.2f}}")
                    # 更新盈亏（简化计算，实际需要根据成交价格）
                    self.daily_pnl -= max_buy_value
''',

        "market_making": '''"""
{strategy_name} - 做市策略
生成时间: {timestamp}
用户描述: {user_description}
"""

from strategy.base import StrategyBase
from data.models import OrderBookTick
import logging

logger = logging.getLogger("polymarket_trade.strategy.{strategy_id}")

class {class_name}(StrategyBase):
    """
    做市策略
    逻辑：在盘口双边挂单，赚取买卖价差
    """

    def __init__(self, name: str):
        super().__init__(name)
        self.spread = {spread}  # 买卖价差
        self.order_size = {order_size}  # 挂单大小
        self.target_token_id = None

    async def on_start(self):
        logger.info(f"做市策略启动: {{self.name}}")

    async def on_stop(self):
        await self.cancel_all()

    async def on_tick(self, tick: OrderBookTick):
        if self.target_token_id and tick.token_id != self.target_token_id:
            return

        if not tick.bids or not tick.asks:
            return

        best_bid = tick.bids[0][0]
        best_ask = tick.asks[0][0]
        mid_price = (best_bid + best_ask) / 2

        # 计算我们的报价
        my_bid = mid_price * (1 - self.spread / 2)
        my_ask = mid_price * (1 + self.spread / 2)

        # 取消旧订单
        await self.cancel_all()

        # 双边挂单
        await self.place_limit_order(
            token_id=tick.token_id,
            price=round(my_bid, 2),
            size=self.order_size,
            side="BUY"
        )
        await self.place_limit_order(
            token_id=tick.token_id,
            price=round(my_ask, 2),
            size=self.order_size,
            side="SELL"
        )
''',

        "copy_trading": '''"""
{strategy_name} - 聪明钱跟单策略
生成时间: {timestamp}
用户描述: {user_description}
"""

from strategy.base import StrategyBase
from data.models import OrderBookTick
from execution.account import AccountManager
import logging

logger = logging.getLogger("polymarket_trade.strategy.{strategy_id}")

class {class_name}(StrategyBase):
    """
    跟单策略
    逻辑：监控目标地址的交易活动，自动跟单
    """

    def __init__(self, name: str):
        super().__init__(name)
        self.target_address = "{target_address}"  # 目标地址
        self.max_slippage = {max_slippage}  # 最大滑点
        self.order_size_multiplier = 1.0  # 跟单比例
        self.account_manager = AccountManager()
        self.last_checked_ts = 0

    async def on_start(self):
        logger.info(f"跟单策略启动: {{self.name}}")
        logger.info(f"监控目标: {{self.target_address}}")

    async def on_stop(self):
        await self.cancel_all()

    async def on_tick(self, tick: OrderBookTick):
        # 每30秒检查一次目标地址的活动
        import time
        current_ts = int(time.time())

        if current_ts - self.last_checked_ts < 30:
            return

        self.last_checked_ts = current_ts

        try:
            # 获取目标地址最近活动
            activities = await self.account_manager.get_activity(
                self.target_address,
                limit=5
            )

            if not activities:
                return

            # 检查新交易
            for act in activities:
                ts = act.get('timestamp', 0)

                # 只跟进策略启动后的新交易
                if ts > self.last_checked_ts - 30 and act.get('type') == 'TRADE':
                    side = act.get('side', 'BUY')
                    size = act.get('size', 0) * self.order_size_multiplier
                    price = act.get('price', 0)
                    asset = act.get('asset')

                    # 跟单
                    await self.place_limit_order(
                        token_id=asset,
                        price=price * (1 + self.max_slippage if side == 'BUY' else 1 - self.max_slippage),
                        size=size,
                        side=side
                    )

                    logger.info(f"跟单执行: {{side}} {{size}} @ {{price}}")

        except Exception as e:
            logger.error(f"跟单检查失败: {{e}}")
''',

        "event_driven": '''"""
{strategy_name} - 事件驱动策略
生成时间: {timestamp}
用户描述: {user_description}
"""

from strategy.base import StrategyBase
from data.models import OrderBookTick
import logging

logger = logging.getLogger("polymarket_trade.strategy.{strategy_id}")

class {class_name}(StrategyBase):
    """
    事件驱动策略
    逻辑：基于外部事件信号进行交易
    """

    def __init__(self, name: str):
        super().__init__(name)
        self.event_signals = []  # 事件信号队列
        self.volume_threshold = {volume_multiplier}  # 成交量阈值
        self.order_size = {order_size}

    async def on_start(self):
        logger.info(f"事件驱动策略启动: {{self.name}}")

    async def on_stop(self):
        await self.cancel_all()

    async def on_tick(self, tick: OrderBookTick):
        if not tick.bids or not tick.asks:
            return

        # 这里可以接入事件分析模块
        # 当检测到特定事件信号时执行交易

        if self.event_signals:
            signal = self.event_signals.pop(0)
            side = signal.get('side', 'BUY')

            await self.place_limit_order(
                token_id=tick.token_id,
                price=tick.asks[0][0] if side == 'BUY' else tick.bids[0][0],
                size=self.order_size,
                side=side
            )

            logger.info(f"事件触发交易: {{side}}")

    def add_event_signal(self, signal: dict):
        """外部调用添加事件信号"""
        self.event_signals.append(signal)
''',

        "generic": '''"""
{strategy_name} - 自定义策略
生成时间: {timestamp}
用户描述: {user_description}
"""

from strategy.base import StrategyBase
from data.models import OrderBookTick
import logging

logger = logging.getLogger("polymarket_trade.strategy.{strategy_id}")

class {class_name}(StrategyBase):
    """
    自定义策略 - 由AI根据用户描述生成
    """

    def __init__(self, name: str):
        super().__init__(name)
        # 用户自定义参数
        self.custom_params = {custom_params}

    async def on_start(self):
        logger.info(f"自定义策略启动: {{self.name}}")
        logger.info(f"参数: {{self.custom_params}}")

    async def on_stop(self):
        await self.cancel_all()

    async def on_tick(self, tick: OrderBookTick):
        # TODO: 根据用户描述实现具体逻辑
        # 这是一个模板，需要进一步细化

        if not tick.bids or not tick.asks:
            return

        # 示例逻辑：简单的价格触发
        mid_price = (tick.bids[0][0] + tick.asks[0][0]) / 2

        # 这里应该根据用户描述实现具体条件
        logger.debug(f"收到Tick: {{tick.token_id}} @ {{mid_price}}")
'''
    }

    def generate(self, description: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成策略代码

        Args:
            description: 用户原始描述
            params: 解析后的参数

        Returns:
            {
                "strategy_id": str,
                "strategy_name": str,
                "class_name": str,
                "code": str,
                "params": dict,
                "file_path": str
            }
        """
        # 生成唯一ID
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        strategy_id = f"ai_strategy_{timestamp}"

        # 确定策略类型
        strategy_type = params.get("strategy_type", "generic")

        # 生成类名
        class_name = self._to_class_name(strategy_type, timestamp)
        strategy_name = params.get("strategy_name", f"AI_{strategy_type}_{timestamp}")

        # 准备模板参数
        template_params = {
            "strategy_id": strategy_id,
            "strategy_name": strategy_name,
            "class_name": class_name,
            "timestamp": timestamp,
            "user_description": description,
            "time_window_hours": params.get("time_window_hours", 24),
            "odds_threshold": params.get("odds_threshold", 0.9),
            "order_size": params.get("order_size", 100),
            "spread": params.get("spread", 0.02),
            "target_address": params.get("target_address", "0x0"),
            "max_slippage": params.get("max_slippage", 0.05),
            "volume_multiplier": params.get("volume_multiplier", 2.0),
            "custom_params": str(params)
        }

        # 获取模板
        template = self.TEMPLATES.get(strategy_type, self.TEMPLATES["generic"])

        # 生成代码
        code = template.format(**template_params)

        # 确定保存路径
        file_name = f"{strategy_id}.py"
        file_path = os.path.join(project_root, "strategy", "ai_generated", file_name)

        return {
            "strategy_id": strategy_id,
            "strategy_name": strategy_name,
            "class_name": class_name,
            "strategy_type": strategy_type,
            "code": code,
            "params": params,
            "file_path": file_path
        }

    def save_strategy(self, strategy_info: Dict[str, Any]) -> bool:
        """保存策略代码到文件"""
        try:
            # 确保目录存在
            ai_generated_dir = os.path.dirname(strategy_info["file_path"])
            os.makedirs(ai_generated_dir, exist_ok=True)

            # 写入文件
            with open(strategy_info["file_path"], "w", encoding="utf-8") as f:
                f.write(strategy_info["code"])

            return True
        except Exception as e:
            print(f"保存策略失败: {e}")
            return False

    def _to_class_name(self, strategy_type: str, timestamp: str) -> str:
        """转换为有效的Python类名"""
        # 首字母大写，驼峰命名
        type_part = "".join(word.capitalize() for word in strategy_type.split("_"))
        return f"AI{type_part}Strategy_{timestamp}"


# 便捷函数
def generate_strategy(description: str, params: Dict[str, Any]) -> Dict[str, Any]:
    """生成策略的便捷函数"""
    generator = StrategyGenerator()
    return generator.generate(description, params)


def create_and_save_strategy(description: str, params: Dict[str, Any]) -> Optional[str]:
    """
    创建并保存策略，返回策略ID
    """
    generator = StrategyGenerator()
    strategy_info = generator.generate(description, params)

    if generator.save_strategy(strategy_info):
        return strategy_info["strategy_id"]
    return None


# 测试
if __name__ == "__main__":
    # 测试用例
    test_cases = [
        {
            "desc": "创建一个到期套利策略，监控24小时内到期的市场，赔率大于0.9就买入",
            "params": {
                "strategy_type": "expiry_arbitrage",
                "time_window_hours": 24,
                "odds_threshold": 0.9,
                "order_size": 100
            }
        },
        {
            "desc": "做一个做市策略，双边挂单赚取价差",
            "params": {
                "strategy_type": "market_making",
                "spread": 0.02,
                "order_size": 50
            }
        }
    ]

    generator = StrategyGenerator()
    for case in test_cases:
        result = generator.generate(case["desc"], case["params"])
        print(f"\n策略名: {result['strategy_name']}")
        print(f"类名: {result['class_name']}")
        print(f"类型: {result['strategy_type']}")
        print(f"代码长度: {len(result['code'])} 字符")
        print(f"保存路径: {result['file_path']}")
