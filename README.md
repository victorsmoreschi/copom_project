# COPOM Project

Analysis of Brazilian Central Bank (BCB) interest rate decisions and term structure of the DI curve using a Flat Forward interpolation model and transition matrix analysis.

## Features

- **DI Curve Analysis**: Fetches real-time B3 interest rate curve data
- **Flat Forward Interpolation**: Interpolates the yield curve for any maturity
- **Implied Probabilities**: Calculates market-implied COPOM decision probabilities
- **Transition Matrix**: Analyzes historical COPOM decision patterns and transition probabilities
- **Visualizations**: Term structure plots and transition heatmaps

## Installation

1. Clone the repository:
```bash
git clone https://github.com/YOUR_USERNAME/copom-project.git
cd copom_project
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the main analysis:
```bash
python main.py
```

### Example: Using Individual Components

```python
from src.data_loader import get_b3_curve, get_copom_history
from src.curves import FlatForward
from src.analytics import TransitionMatrixCOPOM

curve_df = get_b3_curve()
ff = FlatForward(curve_df.index, curve_df['rate_252'])

selic_rate = ff.get_rate(1)
print(f"Overnight Rate: {selic_rate*100:.2f}%")

days_meeting_1 = 22
days_meeting_2 = 65
_, fra_selic = ff.get_fra(days_meeting_1, days_meeting_2)
probs = ff.calc_copom_prob(fra_selic, selic_rate)
print(probs)

copom_df = get_copom_history()
tm = TransitionMatrixCOPOM(copom_df['Decisão (bps)'].values)
print(tm.transition_matrix)
```

## Project Structure

```
copom_project/
├── main.py                 # Main execution script
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── src/
    ├── data_loader.py     # B3 and COPOM data fetching
    ├── curves.py          # Flat Forward curve class
    ├── analytics.py       # Transition Matrix analysis
    └── visualisation.py   # Plotting functions
```

## Requirements

- Python 3.7+
- pandas
- numpy
- scipy
- requests
- beautifulsoup4
- matplotlib
- seaborn

## Data Sources

- **DI Curve**: B3 (Brazil's stock exchange) - Real-time interest rate vertices
- **COPOM History**: Brazilian Central Bank API - Historical interest rate decisions

## Author

Victor Moreschi - [GitHub](https://github.com/YOUR_USERNAME)

## License

MIT - See [LICENSE](LICENSE) file for details

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.
