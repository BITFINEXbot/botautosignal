import tkinter as tk
from tkinter import ttk
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import datetime
import threading

# Настройки на темата
BG_COLOR = "#121212"
BUY_COLOR = "#00ff00"
SELL_COLOR = "#ff4444"
TEXT_COLOR = "#ffffff"

# Активи
ASSETS = {
    "EUR/USD": "EURUSD=X",
    "GBP/USD": "GBPUSD=X",
    "USD/JPY": "USDJPY=X",
    "GBP/JPY": "GBPJPY=X",
    "AUD/USD": "AUDUSD=X"
}

current_asset = "EUR/USD"
last_signal = None
signal_history = []

# Логика за изчисляване на EMA и сигнал
def get_signal(symbol):
    data = yf.download(symbol, interval="1m", period="1d")
    if len(data) < 20:
        return None, data
    data["EMA5"] = data["Close"].ewm(span=5, adjust=False).mean()
    data["EMA20"] = data["Close"].ewm(span=20, adjust=False).mean()

    # Винаги показваме текущото състояние
    if data["EMA5"].iloc[-1] > data["EMA20"].iloc[-1]:
        return "BUY", data
    elif data["EMA5"].iloc[-1] < data["EMA20"].iloc[-1]:
        return "SELL", data
    else:
        return None, data

# Обновяване на графиката и сигналите
def update_chart():
    global last_signal
    signal, data = get_signal(ASSETS[current_asset])

    if signal and signal != last_signal:
        last_signal = signal
        signal_history.insert(0, f"{datetime.datetime.now().strftime('%H:%M:%S')} - {signal}")
        history_box.delete(0, tk.END)
        for h in signal_history[:10]:
            history_box.insert(tk.END, h)

    # Обновяваме надписа винаги според текущия сигнал
    if signal == "BUY":
        signal_label.config(text="КУПУВАЙ", fg=BUY_COLOR)
    elif signal == "SELL":
        signal_label.config(text="ПРОДАВАЙ", fg=SELL_COLOR)
    else:
        signal_label.config(text="---", fg=TEXT_COLOR)

    # Рисуване на графиката
    ax.clear()
    ax.plot(data.index, data["Close"], color="white", label="Цена")
    ax.plot(data.index, data["EMA5"], color="green", label="EMA 5")
    ax.plot(data.index, data["EMA20"], color="red", label="EMA 20")
    ax.set_facecolor(BG_COLOR)
    ax.legend(facecolor=BG_COLOR, labelcolor=TEXT_COLOR)
    canvas.draw()

    # Таймер
    now = datetime.datetime.now()
    seconds_left = 60 - now.second
    timer_label.config(text=f"Оставащо време: {seconds_left} сек.")

    root.after(1000, update_chart)

# Смяна на актива
def change_asset(asset):
    global current_asset
    current_asset = asset
    asset_label.config(text=f"Актив: {asset}")

# UI
root = tk.Tk()
root.title("Binary Options Bot")
root.configure(bg=BG_COLOR)
root.geometry("900x600")

style = ttk.Style()
style.configure("TButton", background=BG_COLOR, foreground=TEXT_COLOR)

# Бутони за активи
btn_frame = tk.Frame(root, bg=BG_COLOR)
btn_frame.pack(pady=5)
for asset in ASSETS:
    ttk.Button(btn_frame, text=asset, command=lambda a=asset: change_asset(a)).pack(side=tk.LEFT, padx=5)

# Информация
asset_label = tk.Label(root, text=f"Актив: {current_asset}", font=("Arial", 14), fg=TEXT_COLOR, bg=BG_COLOR)
asset_label.pack()

signal_label = tk.Label(root, text="---", font=("Arial", 32, "bold"), bg=BG_COLOR)
signal_label.pack(pady=10)

timer_label = tk.Label(root, text="", font=("Arial", 14), fg=TEXT_COLOR, bg=BG_COLOR)
timer_label.pack()

# Графика
fig, ax = plt.subplots(figsize=(7, 4))
fig.patch.set_facecolor(BG_COLOR)
canvas = FigureCanvasTkAgg(fig, master=root)
canvas.get_tk_widget().pack()

# История
tk.Label(root, text="История на сигналите:", font=("Arial", 12), fg=TEXT_COLOR, bg=BG_COLOR).pack()
history_box = tk.Listbox(root, height=8, width=40, bg=BG_COLOR, fg=TEXT_COLOR)
history_box.pack(pady=5)

# Стартираме обновяването
threading.Thread(target=update_chart).start()

root.mainloop()
