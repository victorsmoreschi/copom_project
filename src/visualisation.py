import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import numpy as np

def plot_term_structure(interest_curve, flat_forward_obj):
    plt.figure(figsize=(12, 6))
    
    # Interpolated data
    interpolated_days = np.arange(1, interest_curve.index.max(), 1)
    interpolated_rates = [flat_forward_obj.get_rate(d) for d in interpolated_days]

    plt.scatter(interest_curve.index / 252, interest_curve['rate_252'] * 100,
                color='orange', label='Market Vertex', zorder=5, s=30)
    
    plt.plot(interpolated_days / 252, np.array(interpolated_rates) * 100,
             color='navy', label='Interpolated Flat Forward', linewidth=2)

    plt.title('Term Structure of Interest Rates - DI Curve', fontsize=14)
    plt.xlabel('Years')
    plt.ylabel('Rate (%)')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.gca().yaxis.set_major_formatter(mtick.PercentFormatter())
    plt.tight_layout()
    plt.show()

def plot_transition_heatmap(transition_matrix):
    plt.figure(figsize=(10, 8))
    sns.heatmap(transition_matrix, annot=True, cmap='Blues')
    plt.title("COPOM Decision Transition Matrix")
    plt.show()