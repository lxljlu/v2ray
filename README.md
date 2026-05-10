# Asset Analyzer

一个轻量级资产分析程序，用 CSV 记录持仓，并输出投资组合的市值、成本、浮动盈亏、收益率、资产类别占比、币种占比和集中度指标。

## CSV 格式

必填列：

- `symbol`：资产代码或名称
- `quantity`：持仓数量
- `price`：当前单价
- `cost_basis`：买入成本单价

可选列：

- `asset_class`：资产类别，例如 `Stock`、`Bond`、`Commodity`
- `currency`：币种，例如 `USD`、`CNY`

示例：

```csv
symbol,quantity,price,cost_basis,asset_class,currency
AAPL,10,190.25,150,Stock,USD
BND,40,72.50,75,Bond,USD
GLD,5,220,180,Commodity,USD
```

## 使用方法

直接用 Python 模块运行：

```bash
python -m asset_analyzer.cli sample_holdings.csv
```

输出 JSON：

```bash
python -m asset_analyzer.cli sample_holdings.csv --format json
```

也可以安装为命令行工具：

```bash
python -m pip install -e .
asset-analyzer sample_holdings.csv
```

## 输出指标

- 总市值：全部持仓的当前市场价值。
- 总成本：全部持仓的成本金额。
- 浮动盈亏：总市值减总成本。
- 总收益率：浮动盈亏除以总成本。
- 资产类别占比：按 `asset_class` 汇总后的权重。
- 币种占比：按 `currency` 汇总后的权重。
- HHI 集中度：各资产权重平方和，数值越高代表组合越集中。

> 说明：本工具只做本地数据分析，不联网获取实时行情。请先在 CSV 中填入你希望分析的价格。
