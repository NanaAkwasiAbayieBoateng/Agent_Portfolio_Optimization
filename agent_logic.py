import numpy as np
import pandas as pd
import yfinance as yf
from scipy.optimize import minimize
from typing import List, Dict, Union

def calculate_min_vol_weights(tickers: List[str], period: str = "2y") -> Dict[str, Union[str, Dict[str, float]]]:
    """
    Optimizes asset allocation by maximizing risk-adjusted performance.
    Enforces that the portfolio's Sharpe Ratio must outperform the S&P 500 (SPY) 
    over the user's custom backtest window.
    """
    try:
        tickers = [t.strip().upper() for t in tickers]
        benchmark_ticker = "SPY"
        all_tickers = list(set(tickers + [benchmark_ticker]))
        
        # Pull historical pricing across the user-configured window
        df = yf.download(all_tickers, period=period, progress=False)['Close']
        if df.empty or benchmark_ticker not in df.columns or asset_df_cols := [t for t in tickers if t in df.columns] != tickers: 
            return {"status": "error", "message": f"Historical data footprint unavailable or partial for window: {period}."}
        
        # Calculate daily percentage changes
        returns_df = df[tickers].pct_change().dropna()
        benchmark_returns = df[benchmark_ticker].pct_change().dropna()
        
        # Calculate annualized metrics for the S&P 500 benchmark
        # Assuming a standard risk-free rate of 0.04 (4%) for local calculations
        rf_rate = 0.04 
        daily_rf = rf_rate / 252
        
        bench_ann_return = benchmark_returns.mean() * 252
        bench_ann_vol = benchmark_returns.std() * np.sqrt(252)
        bench_sharpe = (bench_ann_return - rf_rate) / bench_ann_vol if bench_ann_vol > 0 else 0
        
        # Covariance matrix for asset portfolio calculations
        cov_matrix = returns_df.cov() * 252
        mean_returns = returns_df.mean() * 252
        num_assets = len(tickers)
        
        # --- SHARPE RATIO OPTIMIZATION SETUP ---
        # SciPy minimizes functions, so we minimize the Negative Sharpe Ratio
        def negative_sharpe_objective(weights):
            port_return = np.sum(weights * mean_returns)
            port_vol = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
            if port_vol == 0:
                return 0
            return -(port_return - rf_rate) / port_vol

        # Constraint 1: Fully invested capital allocations (sum to 1.0)
        def constraint_capital(weights):
            return np.sum(weights) - 1.0
            
        # Constraint 2: Portfolio Sharpe Ratio must STRICTLY beat S&P 500 Sharpe Ratio
        def constraint_risk_adjusted_alpha(weights):
            port_return = np.sum(weights * mean_returns)
            port_vol = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
            port_sharpe = (port_return - rf_rate) / port_vol if port_vol > 0 else 0
            return port_sharpe - bench_sharpe

        constraints = [
            {'type': 'eq', 'fun': constraint_capital},
            {'type': 'ineq', 'fun': constraint_risk_adjusted_alpha}
        ]
        
        # Diversification bounds: Minimum 5% to Maximum 50% allocation per ETF
        bounds = tuple((0.05, 0.50) for _ in range(num_assets))
        initial_weights = [1.0 / num_assets] * num_assets
        
        res = minimize(negative_sharpe_objective, initial_weights, method='SLSQP', bounds=bounds, constraints=constraints)
        
        # Evaluate optimization output metrics
        opt_return = np.sum(res.x * mean_returns) if res.success else 0
        opt_vol = np.sqrt(np.dot(res.x.T, np.dot(cov_matrix, res.x))) if res.success else 1
        opt_sharpe = (opt_return - rf_rate) / opt_vol
        
        # --- STRATEGIC RISK-ADJUSTED FAILURE MODE ---
        if not res.success or (opt_sharpe <= bench_sharpe):
            return {
                "status": "fail",
                "message": (
                    f"RISK-ADJUSTED CRITERIA FAILURE: No allocation combination among the chosen assets could be found "
                    f"to outperform the S&P 500 ({benchmark_ticker}) on a risk-adjusted basis over the requested window ({period}).\\n\\n"
                    f"• S&P 500 Annualized Return: {round(bench_ann_return * 100, 2)}% | Volatility: {round(bench_ann_vol * 100, 2)}%\\n"
                    f"• S&P 500 Sharpe Ratio: {round(bench_sharpe, 2)}\\n\\n"
                    f"STRATEGIC DIRECTIVE: Buy and hold the standard S&P 500 Index directly. No combination of your selected ETFs "
                    f"offers a superior risk-adjusted alternative for this specific period."
                )
            }
            
        return {
            "status": "success",
            "period_analyzed": period,
            "benchmark_sharpe": round(bench_sharpe, 2),
            "portfolio_sharpe": round(opt_sharpe, 2),
            "portfolio_expected_return": f"{round(opt_return * 100, 2)}%",
            "portfolio_expected_volatility": f"{round(opt_vol * 100, 2)}%",
            "weights": {t: round(float(w), 4) for t, w in zip(tickers, res.x)}
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Execution processing exception: {str(e)}"}