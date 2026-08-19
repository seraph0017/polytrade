"""
Polytrade AI Skill 使用示例

这个文件展示了如何使用 polytrade-ai-skill 的各种功能
"""

import asyncio
import os
import sys

skill_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if skill_root not in sys.path:
    sys.path.insert(0, skill_root)

from src.commands import handle_polytrade_command

async def demo():
    """演示各种命令"""

    print("=" * 60)
    print("Polytrade AI Skill 演示")
    print("=" * 60)

    # 示例 1: 创建到期套利策略
    print("\n【示例 1】创建到期套利策略")
    response = await handle_polytrade_command(
        "创建一个到期套利策略，监控24小时内到期的市场，赔率大于0.9就买入100 USDC"
    )
    print(response)

    # 示例 2: 创建做市策略
    print("\n【示例 2】创建做市策略")
    response = await handle_polytrade_command(
        "做一个做市策略，买卖价差2%，挂单大小50 USDC"
    )
    print(response)

    # 示例 3: 查看持仓
    print("\n【示例 3】查看持仓")
    response = await handle_polytrade_command("查看我的持仓")
    print(response)

    # 示例 4: 查看余额
    print("\n【示例 4】查看余额")
    response = await handle_polytrade_command("查看余额")
    print(response)

    # 示例 5: 扫描套利机会
    print("\n【示例 5】扫描套利机会")
    response = await handle_polytrade_command("扫描套利机会")
    print(response)

    # 示例 6: 帮助
    print("\n【示例 6】帮助信息")
    response = await handle_polytrade_command("帮助")
    print(response)

if __name__ == "__main__":
    asyncio.run(demo())
