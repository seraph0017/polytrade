"""
Polytrade AI Quant Skill
OpenClaw Skill for Polymarket AI-powered quantitative trading
"""

from .intent_parser import parse_intent, IntentType
from .strategy_generator import generate_strategy, create_and_save_strategy
from .commands import PolytradeAI, handle_polytrade_command

__version__ = "2.0.0"
__all__ = [
    "parse_intent",
    "IntentType",
    "generate_strategy",
    "create_and_save_strategy",
    "PolytradeAI",
    "handle_polytrade_command"
]
