import json
import yfinance as yf
import requests
from datetime import datetime,timedelta

stocks = {
    'BBAS3.SA': 0,
    'PETR4.SA': 0,
    'TAEE11.SA': 0,
    'ITUB3.SA': 0,
    'ISAE4.SA': 0,
    'ALUP11.SA': 0,
    'CXSE3.SA': 0,
    'CSMG3.SA': 0,
    'EGIE3.SA': 0,
    'ELET3.SA': 0,
    'PRIO3.SA': 0,
    'SAPR4.SA': 0,
    'CMIG3.SA': 0,
    'BRBI11.SA': 0,
    'ABCB4.SA': 0,
    'BBSE3.SA': 0,
    'CSAN3.SA': 0,
    'KLBN4.SA': 0.5,
    'PSSA3.SA': 0,
    'BRSR6.SA': 0,
    'BPAC11.SA': 0,
    'CPFE3.SA': 0,
    'BTC-USD': 0
}


def lambda_handler(stocks):
    print('Ações: \n')
    response = []
    for acao, preco in stocks.items():
        print(f"Verificando {acao} com preço alvo de {preco}")
        data_acao = yf.Ticker(acao)
        data = data_acao.history()


        last_quote = data['Close'].iloc[-1]

        if last_quote <= preco:
            recommendation = {
                "stock": acao,
                "last_price": round(last_quote, 2),
                "target_price": preco,
                "action": "Buy",
                "color": 65280  # Green
            }
            print(f"Buy {acao} for {round(last_quote, 2)}")
            response.append(recommendation)
        else:
            print(f"Do not buy {acao} for {round(last_quote, 2)}")
    return response


def send_discord_webhook(stock_recommendations):
    # Your Discord webhook URL
    webhook_url = ""
    # Get the current timestamp in ISO 8601 format
    
    now_utc = datetime.utcnow()
    #now_brt = now_utc - timedelta(hours=3)  # Subtract 3 hours for BRT
    timestamp = now_utc.isoformat()  # Convert to ISO 8601 format    
    if len(stock_recommendations) == 0:
        # If there are no stocks to buy, send a message saying that
        data = {
            "content": "No stocks to buy today. 📉",
        }
    else:
        # Prepare embeds for stocks to buy
        embeds = []
        for recommendation in stock_recommendations:
            embed = {
                "title": f"Stock: {recommendation['stock']}",
                "color": recommendation['color'],
                "fields": [
                    {
                        "name": "Last Price",
                        "value": f"**{recommendation['last_price']}** BRL",
                        "inline": True
                    },
                    {
                        "name": "Target Price",
                        "value": f"**{recommendation['target_price']}** BRL",
                        "inline": True
                    },
                    {
                        "name": "Action",
                        "value": f"**{recommendation['action']}**",
                        "inline": True
                    }
                ],
                "footer": {
                    "text": "Faria Limer",
                    #"icon_url": "https://i.imgur.com/AfFp7pu.png"  # You can add an icon here if needed
                },
                "timestamp": timestamp
            }
            embeds.append(embed)

        # Prepare payload
        data = {
            "content": "**Stock Recommendations to Buy** 📊",  # Title of the message
            "embeds": embeds
        }

    # Send the POST request
    response = requests.post(webhook_url, json=data)

    # Check the response status
    if response.status_code == 204:
        print("Webhook sent successfully!")
    else:
        print(f"Failed to send webhook. Status code: {response.status_code}")
        print(f"Response: {response.text}")


# Get stock recommendations
stock_recommendations = lambda_handler(stocks)

# Send recommendations to Discord
send_discord_webhook(stock_recommendations)
