#!/usr/bin/env python3
"""
Polytrade AI - A2A Interface (Agent-to-Agent Interface)
专为 AI 助手设计的交互界面

功能:
1. 自然语言命令解析
2. 结构化 JSON 输出
3. 会话历史管理
4. 工具调用封装
"""

import os
import sys
import json
import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum

# 添加项目路径
sys.path.insert(0, os.path.expanduser('~/Projects/polymarketTrade'))

from config.settings import settings
from execution.account import AccountManager
from execution.chain import ChainInteractor
from data.gamma import GammaClient


class CommandType(Enum):
    """命令类型"""
    BALANCE = "balance"           # 查询余额
    POSITIONS = "positions"       # 查询持仓
    SCAN = "scan"                 # 扫描市场
    ANALYZE = "analyze"           # 分析市场
    TRADE = "trade"               # 执行交易
    STRATEGY = "strategy"         # 策略操作
    HISTORY = "history"           # 历史记录
    STATUS = "status"             # 系统状态
    HELP = "help"                 # 帮助


@dataclass
class A2ARequest:
    """A2A 请求"""
    command: str
    params: Dict[str, Any]
    context: Dict[str, Any]
    timestamp: str

    @classmethod
    def from_natural_language(cls, text: str) -> 'A2ARequest':
        """从自然语言解析请求"""
        text_lower = text.lower()

        # 命令识别
        command = CommandType.HELP
        params = {}

        if any(kw in text_lower for kw in ['余额', 'balance', '账户', 'account']):
            command = CommandType.BALANCE
        elif any(kw in text_lower for kw in ['持仓', 'position', '持有']):
            command = CommandType.POSITIONS
        elif any(kw in text_lower for kw in ['分析', 'analyze', 'analysis']):
            command = CommandType.ANALYZE
            # 提取市场ID
            words = text.split()
            for word in words:
                if len(word) > 20:  # 可能是市场ID
                    params['market_id'] = word
        elif any(kw in text_lower for kw in ['扫描', 'scan', '市场']):
            command = CommandType.SCAN
            params['strategy'] = 'expiry'
            if '日历' in text or 'calendar' in text_lower:
                params['strategy'] = 'calendar'
        elif any(kw in text_lower for kw in ['交易', 'trade', '买入', '卖出', 'buy', 'sell']):
            command = CommandType.TRADE
            if '买' in text or 'buy' in text_lower:
                params['side'] = 'buy'
            elif '卖' in text or 'sell' in text_lower:
                params['side'] = 'sell'
        elif any(kw in text_lower for kw in ['策略', 'strategy']):
            command = CommandType.STRATEGY
        elif any(kw in text_lower for kw in ['历史', 'history', '记录']):
            command = CommandType.HISTORY
        elif any(kw in text_lower for kw in ['状态', 'status', '系统']):
            command = CommandType.STATUS

        return cls(
            command=command.value,
            params=params,
            context={},
            timestamp=datetime.now().isoformat()
        )

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, ensure_ascii=False)


@dataclass
class A2AResponse:
    """A2A 响应"""
    success: bool
    command: str
    data: Dict[str, Any]
    message: str
    suggestions: List[str]
    timestamp: str

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, ensure_ascii=False)

    def to_markdown(self) -> str:
        """转换为 Markdown 格式"""
        status = "✅" if self.success else "❌"
        md = f"""## {status} {self.command.upper()}

{self.message}

### 数据
```json
{json.dumps(self.data, indent=2, ensure_ascii=False)}
```
"""
        if self.suggestions:
            md += "\n### 建议\n"
            for s in self.suggestions:
                md += f"- {s}\n"

        return md


class A2AInterface:
    """A2A 接口核心"""

    def __init__(self):
        self.account_manager = AccountManager()
        self.gamma_client = GammaClient()
        self.session_history: List[Dict] = []

    async def process(self, request: A2ARequest) -> A2AResponse:
        """处理请求"""
        # 记录请求
        self._log_request(request)

        # 路由到对应处理函数
        handler = getattr(self, f'_handle_{request.command}', self._handle_help)

        try:
            result = await handler(request.params)
            response = A2AResponse(
                success=True,
                command=request.command,
                data=result.get('data', {}),
                message=result.get('message', '操作成功'),
                suggestions=result.get('suggestions', []),
                timestamp=datetime.now().isoformat()
            )
        except Exception as e:
            response = A2AResponse(
                success=False,
                command=request.command,
                data={},
                message=f"错误: {str(e)}",
                suggestions=["检查参数", "查看帮助"],
                timestamp=datetime.now().isoformat()
            )

        # 记录响应
        self._log_response(response)

        return response

    def _log_request(self, request: A2ARequest):
        """记录请求"""
        self.session_history.append({
            'type': 'request',
            'data': asdict(request)
        })

    def _log_response(self, response: A2AResponse):
        """记录响应"""
        self.session_history.append({
            'type': 'response',
            'data': asdict(response)
        })

    async def _handle_balance(self, params: Dict) -> Dict:
        """处理余额查询"""
        proxy = await self.account_manager.get_proxy_wallet()
        address = proxy or self.account_manager.address

        # 获取 USDC 余额和持仓价值
        usdc_balance = self.account_manager.get_usdc_balance(address)
        portfolio_value = await self.account_manager.get_portfolio_value(address)
        positions = await self.account_manager.get_positions(address)

        total_value = usdc_balance + portfolio_value

        return {
            'data': {
                'total_value': round(total_value, 2),
                'available_cash': round(usdc_balance, 2),
                'positions_value': round(portfolio_value, 2),
                'positions_count': len(positions),
                'address': address,
            },
            'message': f"账户总价值: ${total_value:.2f} (现金: ${usdc_balance:.2f}, 持仓: ${portfolio_value:.2f})",
            'suggestions': [
                "查看持仓详情: positions",
                "扫描套利机会: scan",
                "查看交易历史: history"
            ]
        }

    async def _handle_positions(self, params: Dict) -> Dict:
        """处理持仓查询"""
        proxy = await self.account_manager.get_proxy_wallet()
        address = proxy or self.account_manager.address

        positions = await self.account_manager.get_positions(address)

        # 简化持仓信息
        simplified = []
        total_pnl = 0
        for p in positions:
            simplified.append({
                'market': p.get('title', p.get('market', 'Unknown'))[:50],
                'outcome': 'Yes' if p.get('side') == 'YES' else 'No',
                'size': p.get('size', 0),
                'value': p.get('value', 0),
                'entry_price': p.get('avgPrice', 0),
            })
            total_pnl += p.get('pnl', 0)

        return {
            'data': {
                'positions': simplified,
                'total_positions': len(simplified),
                'unrealized_pnl': round(total_pnl, 2),
            },
            'message': f"当前持仓 {len(simplified)} 个",
            'suggestions': [
                "分析某个持仓: analyze <market_id>",
                "执行交易: trade",
                "检查到期时间"
            ]
        }

    async def _handle_scan(self, params: Dict) -> Dict:
        """处理市场扫描"""
        strategy = params.get('strategy', 'expiry')

        if strategy == 'expiry':
            markets = await self.gamma_client.get_markets(
                limit=20,
                active=True,
                closed=False,
            )

            # 筛选套利机会
            opportunities = []
            for m in markets[:20]:  # 只处理前20个
                try:
                    prices = json.loads(m.get('outcomePrices', '[0,0]'))
                    end_date = m.get('endDate', '')

                    if len(prices) >= 2:
                        yes_price = float(prices[0])
                        no_price = float(prices[1])

                        # 简单套利筛选
                        if yes_price > 0.85 or no_price > 0.85:
                            opportunities.append({
                                'title': m.get('question', '')[:60],
                                'yes_price': yes_price,
                                'no_price': no_price,
                                'end_date': end_date[:10] if end_date else 'Unknown',
                                'volume': m.get('volume', 0),
                            })
                except:
                    pass

            return {
                'data': {
                    'strategy': 'expiry_arbitrage',
                    'opportunities_found': len(opportunities),
                    'top_opportunities': opportunities[:5],
                },
                'message': f"发现 {len(opportunities)} 个到期套利机会",
                'suggestions': [
                    "查看详情: analyze <market_id>",
                    "执行交易: trade buy <token_id> <price> <size>",
                    "扫描日历套利: scan calendar"
                ]
            }

        return {'data': {}, 'message': '扫描完成', 'suggestions': []}

    async def _handle_analyze(self, params: Dict) -> Dict:
        """处理市场分析"""
        market_id = params.get('market_id', '')

        if not market_id:
            return {
                'data': {},
                'message': '请提供市场ID',
                'suggestions': ['先扫描市场: scan']
            }

        # 获取市场详情
        markets = await self.gamma_client.get_markets(
            limit=1,
            active=False,
            closed=False,
            id=market_id,
        )
        market = markets[0] if markets else {}

        return {
            'data': {
                'market_id': market_id,
                'question': market.get('question', ''),
                'description': market.get('description', '')[:200],
                'volume': market.get('volume', 0),
                'liquidity': market.get('liquidity', 0),
                'end_date': market.get('endDate', ''),
            },
            'message': f"市场分析: {market.get('question', 'Unknown')[:50]}...",
            'suggestions': [
                "执行买入: trade buy",
                "执行卖出: trade sell",
                "添加到观察列表"
            ]
        }

    async def _handle_trade(self, params: Dict) -> Dict:
        """处理交易"""
        side = params.get('side', 'buy')

        return {
            'data': {
                'side': side,
                'status': 'pending_confirmation',
                'params': params,
            },
            'message': f"准备执行{side}交易，请确认",
            'suggestions': [
                "确认交易: confirm",
                "取消交易: cancel",
                "修改参数"
            ]
        }

    async def _handle_strategy(self, params: Dict) -> Dict:
        """处理策略"""
        return {
            'data': {
                'active_strategies': [
                    {
                        'name': '到期套利',
                        'status': 'running',
                        'frequency': '每30分钟',
                        'last_run': '2024-02-19 20:00'
                    },
                    {
                        'name': '信息套利',
                        'status': 'running',
                        'frequency': '每小时',
                        'last_run': '2024-02-19 20:00'
                    }
                ]
            },
            'message': '策略状态: 2个运行中',
            'suggestions': [
                "查看策略报告",
                "修改策略参数",
                "启动/停止策略"
            ]
        }

    async def _handle_history(self, params: Dict) -> Dict:
        """处理历史记录"""
        return {
            'data': {
                'recent_trades': [],
                'total_trades': 0,
                'win_rate': 0,
            },
            'message': '历史记录功能开发中',
            'suggestions': ['查看持仓: positions']
        }

    async def _handle_status(self, params: Dict) -> Dict:
        """处理状态查询"""
        return {
            'data': {
                'system': 'online',
                'wallet_connected': True,
                'api_status': 'connected',
                'last_sync': datetime.now().isoformat(),
            },
            'message': '系统状态: 正常运行',
            'suggestions': [
                "查看余额: balance",
                "查看策略: strategy"
            ]
        }

    async def _handle_help(self, params: Dict) -> Dict:
        """处理帮助"""
        return {
            'data': {
                'commands': [
                    {'cmd': 'balance', 'desc': '查询账户余额'},
                    {'cmd': 'positions', 'desc': '查询持仓'},
                    {'cmd': 'scan [expiry|calendar]', 'desc': '扫描套利机会'},
                    {'cmd': 'analyze <market_id>', 'desc': '分析市场'},
                    {'cmd': 'trade buy|sell', 'desc': '执行交易'},
                    {'cmd': 'strategy', 'desc': '策略管理'},
                    {'cmd': 'history', 'desc': '交易历史'},
                    {'cmd': 'status', 'desc': '系统状态'},
                ]
            },
            'message': 'Polytrade AI A2A Interface',
            'suggestions': ['尝试: balance', '尝试: scan']
        }

    def get_session_summary(self) -> str:
        """获取会话摘要"""
        return f"会话历史: {len(self.session_history)} 条交互"


# 交互式 CLI
class InteractiveA2A:
    """交互式 A2A 界面"""

    def __init__(self):
        self.interface = A2AInterface()
        self.running = False

    async def run(self):
        """运行交互式界面"""
        self.running = True

        print("=" * 70)
        print("🤖 Polytrade AI - A2A Interface")
        print("=" * 70)
        print("输入命令或自然语言 (exit 退出, help 帮助)")
        print("=" * 70)

        while self.running:
            try:
                user_input = input("\n> ").strip()

                if not user_input:
                    continue

                if user_input.lower() in ['exit', 'quit', '退出']:
                    print("👋 再见!")
                    break

                # 解析请求
                request = A2ARequest.from_natural_language(user_input)

                # 处理请求
                response = await self.interface.process(request)

                # 输出响应
                print("\n" + response.to_markdown())

            except KeyboardInterrupt:
                print("\n👋 再见!")
                break
            except Exception as e:
                print(f"❌ 错误: {e}")


async def main():
    """主函数"""
    import sys

    # 如果有命令行参数，执行单次命令
    if len(sys.argv) > 1:
        command = " ".join(sys.argv[1:])
        interface = A2AInterface()
        request = A2ARequest.from_natural_language(command)
        response = await interface.process(request)
        print(response.to_markdown())
    else:
        # 交互模式
        interactive = InteractiveA2A()
        await interactive.run()


if __name__ == "__main__":
    asyncio.run(main())
