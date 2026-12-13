import os
import ccxt
import requests

candele = ccxt.kraken().fetch_ohlcv("BTC/EUR", "1d", limit=100)[:-1]
prezzi = [c[4] for c in candele]
veloce = sum(prezzi[-20:]) / 20
lenta = sum(prezzi[-50:]) / 50
stato = "DENTRO" if veloce > lenta else "FUORI"
testo = f"BTC/EUR: {prezzi[-1]:.0f} EUR (ultima chiusura), segnale {stato}"

risposta = requests.post(
    f"https://api.telegram.org/bot{os.environ['TOKEN']}/sendMessage",
    data={"chat_id": os.environ["CHAT_ID"], "text": testo},
)
risposta.raise_for_status()
