import numpy as np
import pandas as pd

class TransitionMatrixCOPOM:
    """
    Analyzes historical COPOM decision patterns and calculates transition probabilities.
    
    Models the probability of transitioning from one interest rate decision to another
    based on historical COPOM meeting data.
    """
    
    def __init__(self, decisions, probability=True):
        """
        Initialize the transition matrix from historical decisions.
        
        Parameters
        ----------
        decisions : array-like
            Historical COPOM decisions in basis points (bps)
        probability : bool, optional
            If True, returns normalized probabilities. If False, returns counts.
            Default is True.
        """
        self.decisions = self._process_input(decisions)
        self.__transition_matrix__(probability=probability)

    def _process_input(self, decisions):
        if isinstance(decisions, (pd.Series, pd.DataFrame)):
            decisions = decisions.values
        decisions = np.array(decisions).astype(str)
        return np.array([d.split('.')[0] for d in decisions])

    def __transition_matrix__(self, probability=True):
        unique_decs = sorted(pd.Series(self.decisions).unique().astype(int))
        txt_decs = [f'Hike {dec}' if int(dec) > 0 else ('Keep' if int(dec) == 0 else f'Dove {dec}') for dec in unique_decs]
        
        self.df_headers = txt_decs
        self.df_index = self.df_headers
        
        df = pd.DataFrame(self.decisions, columns = ['Decision'],
                      dtype = str)

        decision_pairs = df[:-1] + ',' + df.shift(-1)[:-1]

        transition_matrix = pd.DataFrame(columns = unique_decs, index = unique_decs, dtype=float).fillna(0)

        for idx, vls in transition_matrix.iterrows():
            for cel in vls.index.values:
                occ = np.count_nonzero(decision_pairs == f'{cel},{vls.name}')
                transition_matrix.iloc[transition_matrix.index.get_loc(cel),
                                   transition_matrix.columns.get_loc(vls.name)] = occ

        np.seterr(divide = 'ignore', invalid = 'ignore')

        if probability:
            for idx, vls in transition_matrix.iterrows():
                transition_matrix.loc[idx,
                                  transition_matrix.columns] = vls.values/np.sum(vls)

        self._transition_matrix = transition_matrix.copy()
        self._transition_matrix.columns = self._transition_matrix.columns.values.astype(str)
        self._transition_matrix.index   = self._transition_matrix.index.values.astype(str)
        # Make a version with full names
        self.transition_matrix = self._transition_matrix.copy()
        self.transition_matrix.columns = self.df_headers
        self.transition_matrix.index   = self.df_index

        # Returns numpy error
        np.seterr(divide='warn', invalid='warn')

    def probability_pair(self, pair, matrix = None):
        """
        Get transition probability between two decisions.
        
        Parameters
        ----------
        pair : str
            Decision pair as "decision1,decision2" (in bps)
        matrix : pd.DataFrame, optional
            Matrix to query. Defaults to internal transition matrix.
            
        Returns
        -------
        float
            Probability of transition from first to second decision
        """
        pair = pair.split(',')
        matrix = matrix if not isinstance(matrix, type(None)) else self._transition_matrix

        try:
            idx = matrix.index.get_loc(pair[0])
            col = matrix.columns.get_loc(pair[1])
            return matrix.iloc[idx, col]
        except:
            return 0

    def path_probability(self, path):
        """
        Calculate probability of a specific sequence of decisions.
        
        Uses matrix exponentiation to find the probability of following
        a given path through the state space.
        
        Parameters
        ----------
        path : array-like
            Sequence of decisions (in bps) to evaluate
            
        Returns
        -------
        float
            Probability of the complete path
        """

        path = path.astype(str) \
            if isinstance(path, (np.ndarray,
                                    pd.core.series.Series,
                                    pd.core.frame.DataFrame)) \
            else np.array(path).astype(str)

        path = pd.Series(np.array([d.split('.')[0] for d in path]))
        n_steps = len(path) - 1

        matrix = self._transition_matrix
        matrix_steps = np.linalg.matrix_power(matrix, n_steps)
        matrix_steps = pd.DataFrame(matrix_steps, columns = matrix.columns, index = matrix.index)

        first_step = path.values[0]
        last_step = path.values[-1]

        return self.probability_pair(f'{first_step},{last_step}', matrix_steps)

# Example
# transition_obj = TransitionMatrixCOPOM(get_copom('2020-01-01')['Decisão (bps)'].values)
# transition_obj.transition_matrix # object with decision full names
# transition_obj._transition_matrix # object with decision, just bps
# # Ways to find same result
# transition_obj.probability_pair('25,50')
# transition_obj.path_probability([25,50])
# # more complex
# transition_obj.path_probability([25, 50, 50, 50, 25])