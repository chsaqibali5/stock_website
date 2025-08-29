def home_view(request):
    # Get available tickers
    sp500_tickers = get_sp500_tickers()
    crypto_tickers = get_crypto_tickers()
    
    # Get selected stocks from GET parameters or use defaults
    selected_stocks = request.GET.getlist('stocks', ['AAPL', 'MSFT', 'GOOG'])
    selected_cryptos = request.GET.getlist('cryptos', ['BTC-USD', 'ETH-USD'])
    
    # Process selected stocks
    stocks_data = []
    for symbol in selected_stocks:
        try:
            stock = yf.Ticker(symbol)
            hist = stock.history(period="1d")  # Get today's data
            info = stock.info
            
            current_price = info.get('currentPrice', hist['Close'].iloc[-1] if not hist.empty else 0)
            previous_close = info.get('regularMarketPreviousClose', hist['Close'].iloc[-2] if len(hist) > 1 else current_price)
            change_pct = ((current_price - previous_close) / previous_close) * 100 if previous_close > 0 else 0
            volume = info.get('regularMarketVolume', 0)
            day_high = info.get('dayHigh', hist['High'].iloc[-1] if not hist.empty else current_price)
            day_low = info.get('dayLow', hist['Low'].iloc[-1] if not hist.empty else current_price)
            
            stocks_data.append({
                'symbol': symbol,
                'name': info.get('shortName', info.get('longName', symbol)),
                'current_price': current_price,
                'previous_close': previous_close,
                'change_pct': change_pct,
                'volume': volume,
                'day_high': day_high,
                'day_low': day_low,
                'history': {
                    'dates': hist.index.strftime('%Y-%m-%d').tolist() if not hist.empty else [],
                    'prices': hist['Close'].tolist() if not hist.empty else []
                }
            })
        except Exception as e:
            print(f"Error fetching {symbol}: {str(e)}")
            continue

    # Calculate aggregate metrics
    if stocks_data:
        # Highest current price among selected stocks
        stock_top_price = max(stock['current_price'] for stock in stocks_data)
        
        # Lowest current price among selected stocks
        stock_lowest_price = min(stock['current_price'] for stock in stocks_data)
        
        # Highest daily high among selected stocks
        today_high = max(stock['day_high'] for stock in stocks_data)
        
        # Lowest daily low among selected stocks
        today_low = min(stock['day_low'] for stock in stocks_data)
        
        # Volume-weighted average for today's close
        total_volume = sum(stock['volume'] for stock in stocks_data)
        if total_volume > 0:
            today_close = sum(stock['current_price'] * (stock['volume'] / total_volume) 
                            for stock in stocks_data)
        else:
            today_close = stocks_data[0]['current_price'] if stocks_data else 0
        
        # Volume-weighted average for previous close
        if total_volume > 0:
            previous_close = sum(stock['previous_close'] * (stock['volume'] / total_volume) 
                               for stock in stocks_data)
        else:
            previous_close = stocks_data[0]['previous_close'] if stocks_data else 0
        
        previous_high = max(stock['day_high'] for stock in stocks_data)  # Could use previous day's high if available
        previous_low = min(stock['day_low'] for stock in stocks_data)    # Could use previous day's low if available
    else:
        # Default values when no stocks are selected
        stock_top_price = 0
        stock_lowest_price = 0
        today_high = 0
        today_low = 0
        today_close = 0
        previous_close = 0
        previous_high = 0
        previous_low = 0

    # Prepare chart data (using first selected stock or default)
    chart_stock = stocks_data[0] if stocks_data else {'history': {'dates': [], 'prices': []}}
    chart_labels = json.dumps(chart_stock['history']['dates'])
    chart_close = json.dumps(chart_stock['history']['prices'])
    
    # Process all selected stocks for individual cards
    stocks_data = []
    for symbol in selected_stocks:
        try:
            stock = yf.Ticker(symbol)
            stock_hist = stock.history(period="1mo")
            stock_info = stock.info
            
            if not stock_hist.empty:
                current_price = stock_info.get('currentPrice', stock_hist['Close'].iloc[-1])
                previous_close = stock_info.get('regularMarketPreviousClose', stock_hist['Close'].iloc[-2] if len(stock_hist) > 1 else current_price)
                change_pct = ((current_price - previous_close) / previous_close) * 100
                
                stocks_data.append({
                    'symbol': symbol,
                    'name': stock_info.get('shortName', stock_info.get('longName', symbol)),
                    'current_price': current_price,
                    'change_pct': change_pct,
                    'history': {
                        'dates': stock_hist.index.strftime('%Y-%m-%d').tolist(),
                        'prices': stock_hist['Close'].tolist()
                    }
                })
        except Exception as e:
            print(f"Error fetching {symbol}: {str(e)}")
            continue
    
    # Get top performers data (using selected stocks)
    top_performers = []
    for stock in stocks_data:
        top_performers.append({
            'symbol': stock['symbol'],
            'price': stock['current_price']
        })
    
    top_performer_symbols = [stock['symbol'] for stock in top_performers]
    top_performer_prices = [stock['price'] for stock in top_performers]
    
    
    
    # Process campaign performance using selected stocks
    campaign_performance = []
    for stock_data in stocks_data:
        try:
            stock = yf.Ticker(stock_data['symbol'])
            info = stock.info
            
            current_price = info.get('currentPrice', 0)
            previous_close = info.get('regularMarketPreviousClose', 0)
            change_pct = ((current_price - previous_close) / previous_close) * 100 if previous_close > 0 else 0
            total_volume = info.get('regularMarketVolume', 0)
            fifty_two_week_low = info.get('fiftyTwoWeekLow', 0)
            
            campaign_performance.append({
                'name': stock_data['name'],
                'ticker': stock_data['symbol'],
                'total': f"{total_volume/1000:.1f}k" if total_volume < 1000000 else f"{total_volume/1000000:.1f}M",
                'low': f"${fifty_two_week_low:.2f}",
                'benchmark': f"${previous_close:.2f}",
                'value': f"${current_price:.2f}",
                'change_pct': change_pct
            })
        except Exception as e:
            print(f"Error processing campaign performance for {stock_data['symbol']}: {str(e)}")
            continue

    # Make sure we have at least 3 items for the table (fill with defaults if needed)
    while len(campaign_performance) < 3:
        campaign_performance.append({
            'name': 'N/A',
            'ticker': 'N/A',
            'total': '0',
            'low': '$0.00',
            'benchmark': '$0.00',
            'value': '$0.00',
            'change_pct': 0
        })
    
    # Process crypto data (existing implementation)
    cryptos = []
    for symbol in selected_cryptos:
        try:
            crypto = yf.Ticker(symbol)
            info = crypto.info
            hist = crypto.history(period='7d', interval='1d')
            
            if not hist.empty:
                current_price = info.get('currentPrice', hist['Close'].iloc[-1])
                prev_price = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
                change_pct = ((current_price - prev_price) / prev_price) * 100
                
                cryptos.append({
                    'symbol': symbol.replace('-USD', ''),
                    'name': info.get('shortName', symbol),
                    'price': current_price,
                    'change': change_pct,
                    'history': {
                        'dates': hist.index.strftime('%Y-%m-%d').tolist(),
                        'prices': hist['Close'].tolist()
                    }
                })
        except Exception as e:
            print(f"Error fetching {symbol}: {str(e)}")
            continue
    
    context = {
        'all_stocks': sp500_tickers,
        'all_cryptos': [c.replace('-USD', '') for c in crypto_tickers],
        'selected_stocks': selected_stocks,
        'selected_cryptos': [c.replace('-USD', '') for c in selected_cryptos],
        'stocks_data': stocks_data,
        'stock_top_price': stock_top_price,
        'stock_lowest_price': stock_lowest_price,
        'today_high': today_high,
        'today_low': today_low,
        'today_close': today_close,
        'previous_high': previous_high,
        'previous_low': previous_low,
        'previous_close': previous_close,
        'chart_labels': json.dumps(chart_labels),
        'chart_close': json.dumps(chart_close),
        'top_performers': top_performers,
        'top_performer_symbols': json.dumps(top_performer_symbols),
        'top_performer_prices': json.dumps(top_performer_prices),
        'campaign_performance': campaign_performance,
        'cryptos': cryptos,
        'crypto_activities': [
            {'coin': 'Bitcoin', 'type': 'Sell', 'amount': 2435.80, 'time': 'Today | 18:40'},
            {'coin': 'Ethereum', 'type': 'Buy', 'amount': 1435.72, 'time': 'Today | 14:02'},
            {'coin': 'Algorand', 'type': 'Buy', 'amount': 435.24, 'time': 'Today | 19:12'}
        ],
        'crypto_news': [
            {'title': 'Bitcoin, Ethereum, Crypto', 'description': 'News and Price Data', 'source': 'News Media', 'time': '1h ago'},
            {'title': "Coinbase's Junk Bonds Show", 'description': 'Crypto Rally is Going...', 'source': 'News Media', 'time': '2h ago'},
            {'title': "JPMorgan CEO's statement", 'description': 'made Bitcoin price fell...', 'source': 'News Media', 'time': '3h ago'}
        ],
        'working_balance': 2400.172
    }
    
    return render(request, "stockwebsite/home.html", context)