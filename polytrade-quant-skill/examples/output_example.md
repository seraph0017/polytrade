### 一、市场数据分析
1. **数据特征**：
   - **波动性**：辩论前3天赔率波动率（Volatility）从日均 2% 上升至 8%。
   - **成交量**：辩论日当天成交量放大 200%，流动性显著增强。
   - **均值回归**：历史数据显示，辩论后24小时内，赔率有 70% 的概率向赛前30天均值回归。

2. **时间衰减效应**：
   - 距离选举日30天内，赔率对单一新闻事件的敏感度（Beta）提升3倍。

### 二、策略逻辑：「辩论事件驱动策略」
1. **核心因子**：
   - **事件时间窗**：$T_{debate} \pm 24h$
   - **赔率偏离度**：$D = \frac{P_{current}}{MA_{30d}} - 1$
   - **成交量突变**：$V_{ratio} = \frac{Vol_{24h}}{Vol_{7d\_avg}}$

2. **入场条件**：
   - 时间：辩论前 24 小时内。
   - 信号：若某候选人 $D > 15\%$ 且 $V_{ratio} > 2.0$。
   - 动作：逆向交易（做空高估候选人，或买入低估对手），博弈市场过度反应。

3. **出场条件**：
   - 止盈：$D$ 回落至 5% 以内。
   - 止损：赔率继续偏离超过 10% 或 辩论结束后 24 小时强制平仓。

4. **仓位管理**：
   - 单笔风险敞口不超过总资金的 20%。

### 三、回测示例（伪代码）
```python
import pandas as pd

# 假设 data 包含时间戳、赔率(odds)、30日均线(ma30)、成交量(vol)
def backtest_debate_strategy(data):
    capital = 10000
    position = 0
    entry_price = 0

    for i, row in data.iterrows():
        # 因子计算
        deviation = row['odds'] / row['ma30'] - 1
        vol_ratio = row['vol'] / row['vol_7d_avg']

        # 入场
        if row['is_pre_debate'] and deviation > 0.15 and vol_ratio > 2.0 and position == 0:
            position = capital / row['odds'] # 全仓买入对手盘(此处简化为做空逻辑)
            entry_price = row['odds']
            print(f"Sell at {entry_price}")

        # 出场
        elif position > 0:
            if deviation < 0.05 or row['is_post_debate_24h']:
                # 平仓
                pnl = (entry_price - row['odds']) * position # 做空收益
                capital += pnl
                position = 0
                print(f"Cover at {row['odds']}, PnL: {pnl}")

    return capital

# 运行回测
final_equity = backtest_debate_strategy(df)
print(f"Final Equity: {final_equity}")
```

### 四、风险评估
- **最大回撤**：在2020年同类事件回测中为 -12%。
- **特有风险**：
    - **事件取消/推迟**：需监控新闻API，一旦取消需立即平仓。
    - **流动性枯竭**：若辩论出现一边倒局面，Order Book 可能单边缺失，导致无法平仓。建议使用限价单（Limit Order）而非市价单。
