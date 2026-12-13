import os
import ccxt
import requests

candele = ccxt.kraken().fetch_ohlcv("BTC/EUR", "1d", limit=100)[:-1]
prezzi = [c[4] for c in candele]


def dentro(p):
    return sum(p[-20:]) / 20 > sum(p[-50:]) / 50


oggi = dentro(prezzi)
ieri = dentro(prezzi[:-1])

if oggi and not ieri:
    avviso = "🟢 Segnale di ACQUISTO"
elif ieri and not oggi:
    avviso = "🔴 Segnale di VENDITA"
else:
    avviso = "⚪ Nessun cambio"

stato = "DENTRO" if oggi else "FUORI"
testo = f"{avviso}\nBTC/EUR: {prezzi[-1]:.0f} EUR (ultima chiusura)\nStato: {stato}"

risposta = requests.post(
    f"https://api.telegram.org/bot{os.environ['TOKEN']}/sendMessage",
    data={"chat_id": os.environ["CHAT_ID"], "text": testo},
)
risposta.raise_for_status()
