#!/usr/bin/env python3
"""
Polytrade AI - Tool Interface
供 AI 助手通过工具调用的接口

输出格式: JSON
"""

import os
import sys
import json
import asyncio
from datetime import datetime

sys.path.insert(0, os.path.expanduser('~/Projects/polymarketTrade'))

from a2a_interface import A2AInterface, A2ARequest


class PolytradeTool:
    """Polytrade 工具接口"""

    def __init__(self):
        self.interface = A2AInterface()

    async def execute(self, command: str, **kwargs) -> str:
        """
        执行命令并返回 JSON 结果

        Args:
            command: 命令名称
            **kwargs: 参数

        Returns:
            JSON 字符串
        """
        request = A2ARequest(
            command=command,
            params=kwargs,
            context={},
            timestamp=datetime.now().isoformat()
        )

        response = await self.interface.process(request)
        return response.to_json()

    # 便捷方法
    async def get_balance(self) -> str:
        """获取余额"""
        return await self.execute('balance')

    async def get_positions(self) -> str:
        """获取持仓"""
        return await self.execute('positions')

    async def scan_markets(self, strategy: str = 'expiry') -> str:
        """扫描市场"""
        return await self.execute('scan', strategy=strategy)

    async def analyze_market(self, market_id: str) -> str:
        """分析市场"""
        return await self.execute('analyze', market_id=market_id)

    async def get_status(self) -> str:
        """获取状态"""
        return await self.execute('status')

    async def get_strategies(self) -> str:
        """获取策略"""
        return await self.execute('strategy')


# 同步包装函数 (方便直接调用)
def polytrade(command: str, **kwargs) -> str:
    """
    Polytrade 工具入口

    使用示例:
        result = polytrade('balance')
        result = polytrade('scan', strategy='expiry')
        result = polytrade('analyze', market_id='xxx')

    Args:
        command: 命令 (balance, positions, scan, analyze, trade, strategy, status, help)
        **kwargs: 参数

    Returns:
        JSON 字符串
    """
    tool = PolytradeTool()
    return asyncio.run(tool.execute(command, **kwargs))


def polytrade_natural(text: str) -> str:
    """
    自然语言入口

    使用示例:
        result = polytrade_natural('查询余额')
        result = polytrade_natural('扫描到期套利机会')
        result = polytrade_natural('分析市场 xxx')

    Args:
        text: 自然语言文本

    Returns:
        JSON 字符串
    """
    tool = PolytradeTool()
    request = A2ARequest.from_natural_language(text)
    response = asyncio.run(tool.interface.process(request))
    return response.to_json()


# 命令行接口
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print(json.dumps({
            'error': '请提供命令',
            'usage': 'python tool_interface.py <command> [args...]',
            'examples': [
                'python tool_interface.py balance',
                'python tool_interface.py scan expiry',
                'python tool_interface.py positions',
            ]
        }, indent=2, ensure_ascii=False))
        sys.exit(1)

    command = sys.argv[1]
    args = sys.argv[2:]

    # 构建参数
    kwargs = {}
    for arg in args:
        if '=' in arg:
            key, value = arg.split('=', 1)
            kwargs[key] = value
        else:
            kwargs['arg'] = arg

    result = polytrade(command, **kwargs)
    print(result)
