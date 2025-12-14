# Examples

This document provides practical examples of how to use the COPOM Project.

## Example 1: Fetch and Analyze DI Curve

```python
from src.data_loader import get_b3_curve
from src.curves import FlatForward

curve_df = get_b3_curve()

ff = FlatForward(curve_df.index, curve_df['rate_252'])

overnight_rate = ff.get_rate(1)
print(f"Overnight Rate: {overnight_rate*100:.2f}%")

rate_1y = ff.get_rate(252)
print(f"1-Year Rate: {rate_1y*100:.2f}%")
```

## Example 2: Calculate Market-Implied COPOM Probabilities

```python
from src.curves import FlatForward
from src.data_loader import get_b3_curve

curve_df = get_b3_curve()
ff = FlatForward(curve_df.index, curve_df['rate_252'])

selic_today = ff.get_rate(1)

days_to_meeting = 22
fra_rate = ff.get_fra(days_to_meeting, days_to_meeting + 43)[1]

probs = ff.calc_copom_prob(
    market_fwd_rate=fra_rate, 
    current_rate=selic_today
)

print("Implied COPOM Decision Probabilities:")
print(probs)
```

## Example 3: Analyze COPOM Decision Transitions

```python
from src.data_loader import get_copom_history
from src.analytics import TransitionMatrixCOPOM

copom_df = get_copom_history('2020-01-01')

decisions = copom_df['Decisão (bps)'].values
tm = TransitionMatrixCOPOM(decisions, probability=True)

print("Transition Matrix (Probabilities):")
print(tm.transition_matrix)

prob_25_to_50 = tm.probability_pair('25,50')
print(f"Probability of 25bps -> 50bps: {prob_25_to_50:.2%}")

path_prob = tm.path_probability([25, 50, 50, 25])
print(f"Probability of path [25, 50, 50, 25]: {path_prob:.4%}")
```

## Example 4: Plot Term Structure

```python
import matplotlib.pyplot as plt
from src.data_loader import get_b3_curve
from src.curves import FlatForward
from src.visualisation import plot_term_structure

curve_df = get_b3_curve()
ff = FlatForward(curve_df.index, curve_df['rate_252'])

plot_term_structure(curve_df, ff)
plt.show()
```

## Example 5: Visualize Transition Matrix

```python
import matplotlib.pyplot as plt
from src.data_loader import get_copom_history
from src.analytics import TransitionMatrixCOPOM
from src.visualisation import plot_transition_heatmap

copom_df = get_copom_history('2020-01-01')
tm = TransitionMatrixCOPOM(copom_df['Decisão (bps)'].values)

plot_transition_heatmap(tm._transition_matrix)
plt.show()
```

## Example 6: Full Analysis Workflow

```python
from src.data_loader import get_b3_curve, get_copom_history
from src.curves import FlatForward
from src.analytics import TransitionMatrixCOPOM
from src.visualisation import plot_term_structure, plot_transition_heatmap
import matplotlib.pyplot as plt

print("1. Fetching Data...")
curve_df = get_b3_curve()
copom_df = get_copom_history()

print("2. Setting up Flat Forward Curve...")
ff = FlatForward(curve_df.index, curve_df['rate_252'])

print("3. Current Market State:")
selic_today = ff.get_rate(1)
print(f"   Overnight Rate: {selic_today*100:.2f}%")

print("4. Market-Implied COPOM Probabilities:")
fra = ff.get_fra(22, 65)[1]
probs = ff.calc_copom_prob(fra, selic_today)
print(probs)

print("5. Historical Transition Analysis:")
tm = TransitionMatrixCOPOM(copom_df['Decisão (bps)'].values)
print("\nTransition Matrix:")
print(tm.transition_matrix)

print("6. Plotting...")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
plot_term_structure(curve_df, ff)
plot_transition_heatmap(tm._transition_matrix)
plt.tight_layout()
plt.show()
```

---

For more details, see the `Full_copom_notebook.ipynb` for a complete interactive analysis!
