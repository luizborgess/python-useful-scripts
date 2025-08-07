import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime

def calcular_rentabilidade(ticker, data_inicio, data_fim):
    acao = yf.Ticker(ticker)
    historico = acao.history(start=data_inicio, end=data_fim)
    return historico['Close'].resample('M').last().pct_change()

def calcular_sharpe_e_retorno(alocacoes, tickers, data_inicio, data_fim, risk_free_rate):
    """
    Calcula o Índice de Sharpe e o retorno anual de um portfólio de investimentos.
    Parâmetros:
    alocacoes (list): Lista de alocações iniciais para cada ativo no portfólio.
    tickers (list): Lista de tickers dos ativos no portfólio.
    data_inicio (str): Data de início para o cálculo das rentabilidades (formato 'YYYY-MM-DD').
    data_fim (str): Data de fim para o cálculo das rentabilidades (formato 'YYYY-MM-DD').
    risk_free_rate (float): Taxa de retorno livre de risco.
    Retorna:
    tuple: Uma tupla contendo o Índice de Sharpe, o retorno anual e as alocações normalizadas.
    """
    # Normalizar alocações para garantir que somem 1
    alocacoes = np.array(alocacoes) / np.sum(alocacoes)
    
    # Calcular rentabilidades
    rentabilidades = pd.DataFrame({ticker: calcular_rentabilidade(ticker, data_inicio, data_fim) for ticker in tickers})
    
    # Calcular retornos do portfólio
    retornos_portfolio = (rentabilidades * alocacoes).sum(axis=1)
    
    # Calcular estatísticas
    retorno_medio = retornos_portfolio.mean()
    risco = retornos_portfolio.std()
    
    # Calcular Índice de Sharpe
    sharpe_ratio = (retorno_medio - risk_free_rate) / risco
    
    # Calcular retorno anual
    retorno_anual = (1 + retorno_medio) ** 12 - 1
    
    return sharpe_ratio, retorno_anual, alocacoes

# Definir os tickers e alocações
tickers = ["BBAS3.SA", "ABCB4.SA", "CMIG4.SA", "SAPR4.SA", "ITUB3.SA", "CSMG3.SA", "IVVB11.SA", "PRIO3.SA", "EGIE3.SA", "CPFE3.SA", "NASD11.SA"]
alocacoes = [0.1156, 0.03, 0.1163, 0.03, 0.03, 0.03, 0.23, 0.0521, 0.03, 0.03, 0.23]

# Verificar se o somatório das alocações é igual a 1
soma_alocacoes = sum(alocacoes)
if abs(soma_alocacoes - 1) > 1e-6:  # Permitir uma pequena margem de erro devido a arredondamentos
    print(f"Aviso: O somatório das alocações ({soma_alocacoes:.4f}) não é exatamente 1. As alocações serão normalizadas.")

# Definir o período
data_inicio = datetime(2021, 1, 1)
data_fim = datetime.now()

# Definir taxa livre de risco (10% ao ano, convertido para mensal)
risk_free_rate = 0.10 / 12

# Calcular Sharpe e retorno anual
sharpe_ratio, retorno_anual, alocacoes_normalizadas = calcular_sharpe_e_retorno(alocacoes, tickers, data_inicio, data_fim, risk_free_rate)

# Exibir resultados
print(f"Índice de Sharpe anualizado: {sharpe_ratio * np.sqrt(12):.4f}")
print(f"Retorno anual esperado: {retorno_anual:.2%}")

# Exibir alocações normalizadas
print("\nAlocação do portfólio (normalizada):")
for ticker, alocacao in zip(tickers, alocacoes_normalizadas):
    print(f"{ticker}: {alocacao:.2%}")

# Verificar o somatório das alocações normalizadas
print(f"\nSomatório das alocações normalizadas: {sum(alocacoes_normalizadas):.6f}")
