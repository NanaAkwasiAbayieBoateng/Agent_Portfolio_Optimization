import numpy as np
import pandas as pd
import yfinance as yf
from scipy.stats import linregress
from scipy.optimize import minimize

def get_quality_momentum(series):
    if len(series) < 90: return 0
    y = np.log(series.tail(90).values)
    x = np.arange(len(y))
    slope, _, r_value, _, _ = linregress(x, y)
    return (slope * 252) * (r_value**2)

def calculate_min_vol_weights(tickers):
    df = yf.download(tickers, period="2y")['Close']
    returns = df.pct_change().dropna()
    cov_matrix = returns.cov() * 252
    num_assets = len(tickers)
    def objective(weights):
        return np.dot(weights.T, np.dot(cov_matrix, weights))
    constraints = ({'type': 'eq', 'fun': lambda x: np.sum(x) - 1})
    bounds = tuple((0, 1) for _ in range(num_assets))
    res = minimize(objective, [1./num_assets]*num_assets, method='SLSQP', bounds=bounds, constraints=constraints)
    return {t: round(w, 4) for t, w in zip(tickers, res.x)} if res.success else None
