import yfinance as yf

stock = yf.Ticker('AAPL')
stock_data = stock.history(period="1d")
print(stock_data)