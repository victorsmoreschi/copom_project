import numpy as np
import pandas as pd
from scipy.interpolate import interp1d
from scipy.stats import norm

class FlatForward:
    """
    Interpolates an interest rate yield curve using the Flat Forward method.
    
    Given a set of maturity points and their corresponding rates, this class
    creates a continuous flat forward curve that can be queried for rates at
    any maturity.
    """
    
    def __init__(self, days, rates):
        """
        Initialize the Flat Forward curve.
        
        Parameters
        ----------
        days : array-like
            Maturity points in business days
        rates : array-like
            Interest rates (annual) for each maturity point
        """
        self.days = np.array(days)
        self.rates = np.array(rates)
        self.log_factors = np.log((1 + self.rates) ** (self.days / 252))
        self.interp = interp1d(self.days, self.log_factors, kind='linear', fill_value='extrapolate')

    def get_rate(self, target_day):
        """
        Get the interpolated interest rate for a given maturity.
        
        Parameters
        ----------
        target_day : float
            Maturity in business days
            
        Returns
        -------
        float
            Annualized interest rate
        """
        if target_day <= 0: return 0
        log_factor_interp = self.interp(target_day)
        factor = np.exp(log_factor_interp)
        return (factor ** (252 / target_day)) - 1

    def get_fra(self, d1, d2):
        """
        Calculate forward rate agreement (FRA) rates between two maturities.
        
        Parameters
        ----------
        d1 : float
            First maturity in business days
        d2 : float
            Second maturity in business days (must be > d1)
            
        Returns
        -------
        tuple
            (expected_di, expected_selic) - DI and SELIC forward rates
        """
        d1_rate = self.get_rate(d1)
        d2_rate = self.get_rate(d2)
        
        d1_factor = (1 + d1_rate) ** (d1 / 252)
        d2_factor = (1 + d2_rate) ** (d2 / 252)
        
        factor_fwd = d2_factor / d1_factor
        business_days = d2 - d1
        
        expected_di = (factor_fwd ** (252 / business_days)) - 1
        expected_selic = expected_di + 0.001
        return expected_di, expected_selic

    def calc_copom_prob(self, market_fwd_rate, current_rate, rate_vol=0.0015):
        """
        Calculate market-implied probabilities for COPOM interest rate decisions.
        
        Uses a normal distribution to estimate the probability of different
        interest rate moves based on the market forward rate.
        
        Parameters
        ----------
        market_fwd_rate : float
            Market-implied forward rate
        current_rate : float
            Current SELIC rate
        rate_vol : float, optional
            Volatility assumption for the rate distribution (default: 0.0015)
            
        Returns
        -------
        pd.Series
            Probabilities (%) for each possible COPOM decision, sorted descending
        """
        possible_decisions = np.array([-0.0150, -0.0125, -0.0100, -0.0075, -0.0050, -0.0025, 0.0, 0.0025, 0.0050, 0.0075, 0.0100, 0.0125, 0.0150])
        step = 0.0025
        frontiers = [current_rate + move + (step/2) for move in possible_decisions]
        
        probs = []
        negative_limit = -np.inf

        for limit in frontiers:
            cum_prob = norm.cdf(limit, loc=market_fwd_rate, scale=rate_vol)
            probs_slice = cum_prob - (norm.cdf(negative_limit, loc=market_fwd_rate, scale=rate_vol) if negative_limit != -np.inf else 0)
            probs.append(probs_slice)
            negative_limit = limit

        probs[-1] = 1 - sum(probs[:-1])
        
        labels = ["-150bps", "-125bps", "-100bps", "-75bps", "-50bps", "-25bps", "Keep", "+25bps", "+50bps", "+75bps", "+100bps", "+125bps", "+150bps"]
        result = {label: float(round(prob * 100, 2)) for label, prob in zip(labels, probs) if prob > 0.001}
        
        return pd.Series(result).sort_values(ascending=False)