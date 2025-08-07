import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from optimize import otimizar_portfolio, portfolio_return, portfolio_risk, efficient_frontier
import matplotlib.pyplot as plt

# Definir os tickers das ações

#tickers = ["BBAS3.SA","ABCB4.SA","CMIG4.SA","SAPR4.SA","ITUB3.SA", "CSMG3.SA", "IVVB11.SA", "PRIO3.SA", "TAEE11.SA", "CPFE3.SA", "EGIE3.SA", "CXSE3.SA", "PSSA3.SA", "ALUP11.SA", "TRPL4.SA"]
tickers = ["BBAS3.SA","CMIG4.SA", "CSMG3.SA", "IVVB11.SA", "PRIO3.SA"]

# Definir o período específico
data_fim = datetime.now()
data_inicio = datetime(2018, 1, 1)  # 1 de janeiro de 2019

# A função calcula a rentabilidade mensal de um ticker específico, utilizando a biblioteca yfinance para obter o histórico de preços da ação.
def calcular_rentabilidade(ticker):
    acao = yf.Ticker(ticker)
    historico = acao.history(start=data_inicio, end=data_fim)
    return historico['Close'].resample('ME').last().pct_change()

# Calcular a rentabilidade mensal para todos os tickers
rentabilidades = {ticker: calcular_rentabilidade(ticker) for ticker in tickers}

# Combinar os resultados em um único DataFrame
resultado = pd.concat([rentabilidades[ticker].rename(ticker) for ticker in tickers], axis=1)

# Formatar a saída
resultado_formatado = resultado.copy()
resultado_formatado.index = resultado_formatado.index.strftime('%B %Y')
for coluna in resultado_formatado.columns:
    resultado_formatado[coluna] = resultado_formatado[coluna].apply(lambda x: f"{x:.2%}")

# Exibir o resultado
print(f"Rentabilidade mensal de {', '.join(tickers)} de {data_inicio.strftime('%d/%m/%Y')} a {data_fim.strftime('%d/%m/%Y')}:")
print(resultado_formatado.to_string())

# Calcular a rentabilidade total
rentabilidade_total = (resultado.apply(lambda x: x + 1).prod() - 1) * 100

print("\nRentabilidade total no período:")
for ticker, rent in rentabilidade_total.items():
    print(f"{ticker}: {rent:.2f}%")

# Otimizar o portfólio
retornos_medios = resultado.mean()
matriz_cov = resultado.cov()
risk_free_rate = 0.10 / 12  # 10% ao ano, convertido para mensal

optimal_weights, optimal_return, optimal_risk, sharpe_ratio = otimizar_portfolio(retornos_medios, matriz_cov, risk_free_rate)

# Calcular a Fronteira Eficiente
frontier_returns, frontier_risks, frontier_weights = efficient_frontier(retornos_medios.values, matriz_cov.values)

# Plotar o gráfico
plt.figure(figsize=(12, 8))

# Plotar a Fronteira Eficiente
plt.plot(frontier_risks, frontier_returns, 'r--', label='Fronteira Eficiente')

# Gerar portfólios aleatórios para o gráfico de dispersão
num_portfolios = 5000
results = []
for i in range(num_portfolios):
    weights = np.random.random(len(retornos_medios))
    weights /= np.sum(weights)
    returns = portfolio_return(weights, retornos_medios)
    risk = portfolio_risk(weights, matriz_cov)
    sharpe = (returns - risk_free_rate) / risk
    results.append([returns, risk, sharpe])

results = np.array(results)

# Plotar os portfólios aleatórios
plt.scatter(results[:, 1], results[:, 0], c=results[:, 2], cmap='viridis', s=10, alpha=0.3)
plt.colorbar(label='Índice de Sharpe')

# Marcar o portfólio otimizado
plt.scatter(optimal_risk, optimal_return, c='red', s=100, marker='*', label='Portfólio Otimizado')

# Adicionar os ativos individuais ao gráfico
for i, ticker in enumerate(tickers):
    plt.annotate(ticker, (np.sqrt(matriz_cov.iloc[i, i]), retornos_medios[i]), xytext=(5, 5), textcoords='offset points')
    plt.scatter(np.sqrt(matriz_cov.iloc[i, i]), retornos_medios[i], c='black', s=50)

plt.xlabel('Risco (Desvio Padrão)')
plt.ylabel('Retorno Esperado')
plt.title('Fronteira Eficiente e Portfólios')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# Exibir os resultados da otimização
print("\nAlocação otimizada (baseada no Índice de Sharpe):")
for ticker, weight in zip(tickers, optimal_weights):
    print(f"{ticker}: {weight:.2%}")

print(f"\nRetorno esperado mensal: {optimal_return:.2%}")
print(f"Retorno esperado anualizado: {optimal_return * 12:.2%}")
print(f"Risco mensal (desvio padrão): {optimal_risk:.2%}")
print(f"Índice de Sharpe anualizado: {sharpe_ratio * np.sqrt(12):.4f}")

# Criar um novo gráfico de rentabilidade mensal
plt.figure(figsize=(15, 8))

# Plotar a rentabilidade de cada ação
for ticker in tickers:
    plt.plot(resultado.index, resultado[ticker], label=ticker)

plt.xlabel('Data')
plt.ylabel('Rentabilidade Mensal')
plt.title('Rentabilidade Mensal por Ação')
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
plt.grid(True)
plt.tight_layout()

# Rotacionar e formatar as datas no eixo x
plt.xticks(rotation=45)
plt.gca().xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%b %Y'))
plt.gca().xaxis.set_major_locator(plt.matplotlib.dates.MonthLocator(interval=3))

plt.show()
