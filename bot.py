import os
import ccxt
import requests

candele = ccxt.kraken().fetch_ohlcv("BTC/EUR", "1d", limit=200)[:-1]
massimi = [c[2] for c in candele]
minimi = [c[3] for c in candele]
prezzi = [c[4] for c in candele]


def dentro(p):
    return sum(p[-20:]) / 20 > sum(p[-50:]) / 50


def rsi(p, n=14):
    diff = [b - a for a, b in zip(p, p[1:])]
    su = sum(max(x, 0) for x in diff[:n]) / n
    giu = sum(max(-x, 0) for x in diff[:n]) / n
    for x in diff[n:]:
        su = (su * (n - 1) + max(x, 0)) / n
        giu = (giu * (n - 1) + max(-x, 0)) / n
    return 100 * su / (su + giu) if su + giu else 50


oggi = dentro(prezzi)
ieri = dentro(prezzi[:-1])
if oggi and not ieri:
    avviso = "🟢 Segnale di ACQUISTO"
elif ieri and not oggi:
    avviso = "🔴 Segnale di VENDITA"
else:
    avviso = "⚪ Nessun cambio"
stato = "DENTRO" if oggi else "FUORI"

valore = rsi(prezzi)
zona = "ipercomprato" if valore > 70 else "ipervenduto" if valore < 30 else "neutro"

# Breakout: chiusura oltre il massimo o il minimo dei 20 giorni precedenti
resistenza = max(massimi[-21:-1])
supporto = min(minimi[-21:-1])
if prezzi[-1] > resistenza:
    breakout = "🚀 Breakout al RIALZO"
elif prezzi[-1] < supporto:
    breakout = "🔻 Breakout al RIBASSO"
else:
    breakout = "Nessun breakout"

testo = (
    f"BTC/EUR: {prezzi[-1]:.0f} EUR (ultima chiusura)\n\n"
    f"Medie 20/50: {avviso} (stato {stato})\n"
    f"RSI: {valore:.0f} ({zona})\n"
    f"{breakout}\n"
    f"Massimo 20 giorni: {resistenza:.0f}\n"
    f"Minimo 20 giorni: {supporto:.0f}"
)

risposta = requests.post(
    f"https://api.telegram.org/bot{os.environ['TOKEN']}/sendMessage",
    data={"chat_id": os.environ["CHAT_ID"], "text": testo},
)
risposta.raise_for_status()
