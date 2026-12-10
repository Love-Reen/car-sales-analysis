# Car Sales Analysis: What Sells, and What Holds Its Value

An exploratory analysis of 157 car models from 30 manufacturers. It looks at sales volume, price, resale value and performance specs. It answers four questions:

1. Which manufacturers and models dominate sales?
2. Does price drive how many units a model sells?
3. Do trucks, SUVs and vans behave differently from passenger cars?
4. Which manufacturers' cars hold their value best?

![Ten best-selling models](charts/top_models.png)

## Key findings

| Metric | Value |
|---|---|
| Units sold | 8.32 million (8,320.7k) |
| Models / manufacturers | 157 / 30 |
| Median price | $22.8k |
| Median resale value | 65.4% of the new price |

- **Ford dominates.** Ford sold 24.3% of all units, more than double the next maker, Dodge (10.9%). Its F-Series pickup is the single best-selling model at 540.6k units, almost twice the runner-up.
- **Cheaper models sell more.** On a log scale, price and units sold correlate at **−0.52**. Higher volumes cluster at the low end of the market.
- **Trucks, SUVs and vans punch above their weight.** They are only 41 of the 157 models but sell 39.7% of all units. That is a median of 51.2k units per model, against 25.4k for passenger cars (about 2×). Half of the top ten are pickups, SUVs or minivans.
- **Power costs fuel.** Horsepower correlates with fuel efficiency at −0.61 and curb weight at −0.82. Horsepower is also the strongest driver of price (0.84).
- **Resale value varies widely by brand.** Porsche (90%), Lexus (85%) and Saturn (84%) keep the most of their price. Buick (56%) and Nissan (58%) keep the least. Ford sells the most but holds value below average (60%).

| | |
|---|---|
| ![Price vs sales](charts/price_vs_sales.png) | ![Horsepower vs fuel efficiency](charts/horsepower_vs_mpg.png) |
| ![Units sold by manufacturer](charts/manufacturers.png) | ![Resale retention by maker](charts/resale_retention.png) |

## Data

`data/Car_sales.csv` has one row per model and 16 columns:

| Column | Meaning |
|---|---|
| `Manufacturer`, `Model` | Make and model |
| `Sales_in_thousands` | Units sold, in thousands |
| `__year_resale_value` | Resale value, in $ thousands (renamed `Resale_value` in the script) |
| `Vehicle_type` | `Passenger`, or `Car` (see the data quality notes below) |
| `Price_in_thousands` | New price, in $ thousands |
| `Engine_size`, `Horsepower`, `Wheelbase`, `Width`, `Length`, `Curb_weight`, `Fuel_capacity`, `Fuel_efficiency` | Specifications (fuel efficiency in mpg) |
| `Latest_Launch` | Date of the model's latest launch (2008–2012) |
| `Power_perf_factor` | Composite performance score |

### Data quality issues found and how they were handled

- **Mislabelled category:** `Vehicle_type = "Car"` actually holds pickups, SUVs and minivans (F-Series, Explorer, Caravan, Grand Cherokee and so on). The analysis relabels it as *Trucks, SUVs & vans*.
- **Missing resale values:** 36 of the 157 models (23%) have none. Volvo, Saab, Subaru and Jaguar have none at all. Resale figures use only the models that have one, and the brand comparison only includes makers with at least three such models.
- **Incomplete row:** Chrysler Town & Country has sales and resale figures but no price or specs. It is kept in sales totals and left out of price and spec charts.
- **Spreadsheet date corruption:** Saab's `9-5` and `9-3` were stored as `5-Sep` and `3-Sep`. The script restores the real names.
- No duplicate manufacturer–model rows.

## How to run

```bash
pip install -r requirements.txt
python analysis/car_sales_analysis.py
```

The script prints the data quality checks and headline figures, and saves the five charts to `charts/`.

## Project structure

```
├── analysis/
│   └── car_sales_analysis.py   # cleaning, metrics and charts
├── charts/                     # generated PNG charts
├── data/
│   └── Car_sales.csv           # source data
├── requirements.txt
└── README.md
```

## Tools

Python (pandas, NumPy, Matplotlib). An interactive version of this analysis was built as a web dashboard with D3.js.

## Limitations

- Correlations describe association, not cause. For example, cheaper cars selling more also reflects which segments they compete in.
- Sales are a single snapshot per model, with no time series, so trends over time can't be assessed.
- Resale retention is resale value ÷ new price. The source doesn't state the resale horizon.

## Author

**Doreen Wathimu Gitari**, Data Analyst · [GitHub](https://github.com/Love-Reen)
