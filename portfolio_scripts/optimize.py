import numpy as np
from scipy.optimize import minimize

def portfolio_return(weights, returns):
    return np.dot(weights, returns)

def portfolio_risk(weights, cov_matrix):
    return np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))

def maximize_sharpe_ratio(weights, returns, cov_matrix, risk_free_rate):
    ret = portfolio_return(weights, returns)
    risk = portfolio_risk(weights, cov_matrix)
    sharpe_ratio = (ret - risk_free_rate) / risk
    return -sharpe_ratio  # Negativo porque estamos minimizando (equivalente a maximizar o Sharpe)

def constraint_sum_of_weights(weights):
    return np.sum(weights) - 1

def otimizar_portfolio(retornos_medios, matriz_cov, risk_free_rate):
    num_assets = len(retornos_medios)
    initial_weights = np.ones(num_assets) / num_assets  # Pesos iniciais iguais

    constraints = [
        {'type': 'eq', 'fun': constraint_sum_of_weights},
    ]
    bounds = tuple((0.03, 0.25) for asset in range(num_assets))  # Limitar pesos entre 3% e 25%

    result = minimize(maximize_sharpe_ratio, initial_weights, 
                      args=(retornos_medios, matriz_cov, risk_free_rate),
                      method='SLSQP', bounds=bounds, constraints=constraints)

    optimal_weights = result.x
    optimal_return = portfolio_return(optimal_weights, retornos_medios)
    optimal_risk = portfolio_risk(optimal_weights, matriz_cov)
    sharpe_ratio = (optimal_return - risk_free_rate) / optimal_risk

    return optimal_weights, optimal_return, optimal_risk, sharpe_ratio

def efficient_frontier(returns, cov_matrix, num_portfolios=100):
    num_assets = len(returns)
    
    def optimize_portfolio(target_return):
        constraints = [
            {'type': 'eq', 'fun': lambda weights: portfolio_return(weights, returns) - target_return},
            {'type': 'eq', 'fun': lambda weights: np.sum(weights) - 1}
        ]
        bounds = tuple((0, 1) for _ in range(num_assets))
        result = minimize(lambda weights: portfolio_risk(weights, cov_matrix),
                          np.ones(num_assets) / num_assets,
                          method='SLSQP', bounds=bounds, constraints=constraints)
        return result.x if result.success else None

    min_return, max_return = np.min(returns), np.max(returns)
    target_returns = np.linspace(min_return, max_return, num_portfolios)
    
    frontier_returns = []
    frontier_risks = []
    frontier_weights = []
    
    for target_return in target_returns:
        weights = optimize_portfolio(target_return)
        if weights is not None:
            frontier_weights.append(weights)
            frontier_returns.append(portfolio_return(weights, returns))
            frontier_risks.append(portfolio_risk(weights, cov_matrix))
    
    return np.array(frontier_returns), np.array(frontier_risks), np.array(frontier_weights)
