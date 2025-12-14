from src.data_loader import get_b3_curve, get_copom_history
from src.curves import FlatForward
from src.analytics import TransitionMatrixCOPOM
from src.visualisation import plot_term_structure, plot_transition_heatmap

def main():
    print("1. Fetching Data...")
    # Get data
    curve_df = get_b3_curve()
    copom_df = get_copom_history()
    
    print(f"   Curve Data: {len(curve_df)} vertices found.")
    
    # Initializate Flat Forward curve
    print("2. Calculating Flat Forward...")
    ff = FlatForward(curve_df.index, curve_df['rate_252'])
    
    # Example
    selic_today = ff.get_rate(1)
    print(f"   Projected Overnight Rate: {selic_today*100:.2f}%")

    # Calculate Implied rates from market
    days_meeting_1 = 22
    days_meeting_2 = 65
    _, fra_selic = ff.get_fra(days_meeting_1, days_meeting_2)
    
    probs = ff.calc_copom_prob(fra_selic, selic_today)
    print("\n   Implied Probabilities for next meeting:")
    print(probs)

    # Graph 1
    print("3. Plotting Term Structure...")
    plot_term_structure(curve_df, ff)

    # Transition Matrix
    print("4. Calculating Transition Matrix...")
    decisions = copom_df['Decisão (bps)'].values
    tm = TransitionMatrixCOPOM(decisions)
    
    # Graph 2
    print("5. Plotting Transition Matrix Heatmap...")
    plot_transition_heatmap(tm._transition_matrix) 

if __name__ == "__main__":
    main()