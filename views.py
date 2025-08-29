from django.shortcuts import render
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.shortcuts import render, redirect
import json
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required


@csrf_exempt
def signin_user(request):
    # Render sign-in page on GET request
    if request.method == "GET":
        if request.user.is_authenticated:
            return redirect('home')  # If already logged in, redirect to home
        return render(request, "stockwebsite/signin.html")

    # Handle login via POST (AJAX or regular form)
    if request.method == "POST":
        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            try:
                data = json.loads(request.body)
                email = data.get("email")
                password = data.get("password")
            except json.JSONDecodeError:
                return JsonResponse({"status": "error", "message": "Invalid JSON."})
        else:
            # Non-AJAX fallback (e.g., from form submission)
            email = request.POST.get("email")
            password = request.POST.get("password")

        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)  # Starts the session

            # For AJAX request
            if request.headers.get("x-requested-with") == "XMLHttpRequest":
                return JsonResponse({
                    "status": "success",
                    "message": f"Welcome back, {user.first_name or user.username}!",
                    "redirect_url": "/home/"  # Use absolute URL
                })

            # For regular form submission
            return redirect('home')  # Redirect to home after login

        else:
            if request.headers.get("x-requested-with") == "XMLHttpRequest":
                return JsonResponse({"status": "error", "message": "Invalid email or password."})
            else:
                messages.error(request, "Invalid email or password.")
                return render(request, "stockwebsite/signin.html")

    return JsonResponse({"status": "error", "message": "Invalid request method."})

@login_required
def home_view(request):
    return render(request, "stockwebsite/home.html")

@csrf_exempt
def signup_user(request):
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON.'})

        email = data.get('email', '').strip()
        password = data.get('password', '')
        retypepassword = data.get('retypepassword', '')
        first_name = data.get('first_name', '').strip()
        last_name = data.get('last_name', '').strip()

        # Field presence and length checks
        if not all([email, password, retypepassword, first_name, last_name]):
            return JsonResponse({'status': 'error', 'message': 'All fields are required.'})

        if len(first_name) < 3:
            return JsonResponse({'status': 'error', 'message': 'First name must be at least 3 characters.'})

        if len(last_name) < 3:
            return JsonResponse({'status': 'error', 'message': 'Last name must be at least 3 characters.'})

        if User.objects.filter(username=email).exists():
            return JsonResponse({'status': 'error', 'message': 'Email already exists.'})

        if password != retypepassword:
            return JsonResponse({'status': 'error', 'message': 'Passwords do not match.'})

        if len(password) < 6:
            return JsonResponse({'status': 'error', 'message': 'Password must be at least 6 characters.'})

        # Create user
        user = User.objects.create(
            username=email,
            email=email,
            first_name=first_name,
            last_name=last_name,
            password=make_password(password)
        )

        return JsonResponse({'status': 'success', 'message': 'Account created successfully.'})

    return render(request, 'stockwebsite/signup.html')


# views.py
import yfinance as yf
from django.shortcuts import render
import json
from datetime import datetime, timedelta


import yfinance as yf
import pandas as pd
from django.shortcuts import render
import json
from django.http import JsonResponse

# Cache these lists to avoid repeated Wikipedia scraping
def get_sp500_tickers():
    sp500_url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
    sp500_table = pd.read_html(sp500_url)
    return sp500_table[0]['Symbol'].tolist()

def get_crypto_tickers():
    return ['BTC-USD', 'ETH-USD', 'SOL-USD', 'ADA-USD', 'DOGE-USD', 
            'XRP-USD', 'DOT-USD', 'AVAX-USD', 'BNB-USD', 'MATIC-USD']

def home_view(request):
    # Get available tickers
    sp500_tickers = get_sp500_tickers()
    crypto_tickers = get_crypto_tickers()
    
    # Get selected stocks from GET parameters or use defaults
    selected_stocks = request.GET.getlist('stocks', ['AAPL', 'MSFT', 'GOOG'])
    selected_cryptos = request.GET.getlist('cryptos', ['BTC-USD', 'ETH-USD', 'SOL-USD'])
    
    # Process selected stocks with 2 days of data for proper comparisons
    stocks_data = []
    for symbol in selected_stocks:
        try:
            stock = yf.Ticker(symbol)
            hist = stock.history(period="2d")  # Get 2 days of data for comparison
            info = stock.info
            
            if not hist.empty:
                # Current day values
                today_data = hist.iloc[-1]
                current_price = info.get('currentPrice', today_data['Close'])
                day_high = info.get('dayHigh', today_data['High'])
                day_low = info.get('dayLow', today_data['Low'])
                
                # Previous day values
                prev_data = hist.iloc[-2] if len(hist) > 1 else today_data
                previous_close = info.get('regularMarketPreviousClose', prev_data['Close'])
                previous_high = prev_data['High']  # Get previous day's high
                previous_low = prev_data['Low']    # Get previous day's low
                
                # Calculate changes
                high_change = day_high - previous_close
                high_change_pct = (high_change / previous_close * 100) if previous_close > 0 else 0
                low_change = day_low - previous_close
                low_change_pct = (low_change / previous_close * 100) if previous_close > 0 else 0
                change_pct = ((current_price - previous_close) / previous_close) * 100 if previous_close > 0 else 0
                stocks_data.append({
                    'symbol': symbol,
                    'name': info.get('shortName', info.get('longName', symbol)),
                    'current_price': current_price,
                    'day_high': day_high,
                    'day_low': day_low,
                    'previous_close': previous_close,
                    'previous_high': previous_high,  # Include previous high
                    'previous_low': previous_low,    # Include previous low
                    'high_change_pct': high_change_pct,
                    'low_change_pct': low_change_pct,
                    'change_pct': change_pct,
                    'volume': info.get('regularMarketVolume', 0),
                    'history': {
                        'dates': hist.index.strftime('%Y-%m-%d').tolist(),
                        'prices': hist['Close'].tolist()
                    }
                })
        except Exception as e:
            print(f"Error fetching {symbol}: {str(e)}")
            continue
    # Process all selected stocks for individual cards
    simple_stocks_data = []
    for symbol in selected_stocks:
        try:
            stock = yf.Ticker(symbol)
            stock_hist = stock.history(period="7d")  # Using 2d instead of 1mo for consistency
            stock_info = stock.info
            
            if not stock_hist.empty:
                current_price = stock_info.get('currentPrice', stock_hist['Close'].iloc[-1])
                previous_close = stock_info.get('regularMarketPreviousClose', 
                                            stock_hist['Close'].iloc[-2] if len(stock_hist) > 1 else current_price)
                change_pct = ((current_price - previous_close) / previous_close) * 100
                
                simple_stocks_data.append({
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
    # Calculate aggregate metrics
    if stocks_data:
        # Find stock with today's highest price
        stock_with_high = max(stocks_data, key=lambda x: x['day_high'])
        today_high = stock_with_high['day_high']
        high_change_pct = stock_with_high['high_change_pct']
        
        # Find stock with today's lowest price
        stock_with_low = min(stocks_data, key=lambda x: x['day_low'])
        today_low = stock_with_low['day_low']
        low_change_pct = stock_with_low['low_change_pct']
        
        # Volume-weighted averages
        total_volume = sum(stock['volume'] for stock in stocks_data)
        if total_volume > 0:
            today_close = sum(stock['current_price'] * (stock['volume'] / total_volume) 
                            for stock in stocks_data)
            previous_close_avg = sum(stock['previous_close'] * (stock['volume'] / total_volume)
                               for stock in stocks_data)
        else:
            today_close = stocks_data[0]['current_price']
            previous_close_avg = stocks_data[0]['previous_close']
        
        # Other metrics
        stock_top_price = max(stock['current_price'] for stock in stocks_data)
        stock_lowest_price = min(stock['current_price'] for stock in stocks_data)
        
        # Calculate aggregate previous high/low (max/min of previous highs/lows)
        previous_high = max(stock['previous_high'] for stock in stocks_data)
        previous_low = min(stock['previous_low'] for stock in stocks_data)
        
    else:
        # Default values when no stocks are selected
        today_high = 0
        today_low = 0
        today_close = 0
        stock_top_price = 0
        stock_lowest_price = 0
        previous_close_avg = 0
        previous_high = 0
        previous_low = 0
        high_change_pct = 0
        low_change_pct = 0

    # Prepare chart data (using first selected stock)
    chart_stock = simple_stocks_data[0] if simple_stocks_data else {'history': {'dates': [], 'prices': []}}
    
    # Prepare campaign performance data
    campaign_performance = []
    for stock in stocks_data[:3]:  # Only show first 3 selected stocks
        try:
            campaign_performance.append({
                'name': stock['name'],
                'ticker': stock['symbol'],
                'total': f"{stock['volume']/1000:.1f}k" if stock['volume'] < 1000000 else f"{stock['volume']/1000000:.1f}M",
                'low': f"${stock['previous_low']:.2f}",
                'benchmark': f"${stock['previous_close']:.2f}",
                'value': f"${stock['current_price']:.2f}",
                'change_pct': ((stock['current_price'] - stock['previous_close']) / stock['previous_close'] * 100) if stock['previous_close'] > 0 else 0
            })
        except Exception as e:
            print(f"Error processing campaign data for {stock['symbol']}: {str(e)}")
            continue

    # Fill remaining slots if less than 3 stocks selected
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

    # Add this to your context preparation in home_view()
    trend_chart_data = {
        'labels': chart_stock['history']['dates'],
        'datasets': [{
            'label': 'Price Trend',
            'data': chart_stock['history']['prices'],
            'borderColor': '#4e73df',
            'backgroundColor': 'rgba(78, 115, 223, 0.05)',
            'borderWidth': 2
        }]
    }

    top_performers_chart_data = {
        'labels': [stock['symbol'] for stock in stocks_data[:3]],
        'datasets': [{
            'label': 'Current Price',
            'data': [stock['current_price'] for stock in stocks_data[:3]],
            'backgroundColor': [
                'rgba(54, 185, 204, 0.8)',
                'rgba(255, 99, 132, 0.8)',
                'rgba(75, 192, 192, 0.8)'
            ],
            'borderColor': [
                'rgba(54, 185, 204, 1)',
                'rgba(255, 99, 132, 1)',
                'rgba(75, 192, 192, 1)'
            ],
            'borderWidth': 1
        }]
    }
    # Process crypto data
    cryptos = []
    
    for symbol in selected_cryptos:
        # symbol = symbol+'-USD'
        try:
            if not symbol.endswith('-USD'):
                symbol = f"{symbol}-USD"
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
    active_tab = request.GET.get('active_tab', 'normal')
    # print("Cryptos being sent to template:")
    # Get crypto news from yfinance
    crypto_news = []
    try:
        # Get news for top 3 cryptocurrencies
        top_cryptos = selected_cryptos[:3] if selected_cryptos else ['BTC-USD', 'ETH-USD', 'SOL-USD']
        for crypto in top_cryptos:
            try:
                ticker = yf.Ticker(crypto)
                news = ticker.news[:2]  # Get latest 2 news items per crypto
                
                for item in news:
                    if 'content' in item:
                        content = item['content']
                        crypto_news.append({
                            'title': content.get('title', 'Crypto News'),
                            'description': content.get('summary', 'Latest cryptocurrency news'),
                            'source': content.get('provider', {}).get('displayName', 'News Source'),
                            'time': content.get('pubDate', '').split('T')[0] + ' | ' + content.get('pubDate', '')[:16][-5:] if 'pubDate' in content else 'Today',
                            'url': content.get('canonicalUrl', {}).get('url', '#') if 'canonicalUrl' in content else '#',
                            'thumbnail': content.get('thumbnail', {}).get('originalUrl', '') if 'thumbnail' in content else ''
                        })
            except Exception as e:
                print(f"Error fetching news for {crypto}: {str(e)}")
                continue
        
        # If no crypto-specific news, get general crypto market news
        if not crypto_news:
            btc = yf.Ticker('BTC-USD')
            general_news = btc.news[:3]
            for item in general_news:
                if 'content' in item:
                    content = item['content']
                    crypto_news.append({
                        'title': content.get('title', 'Crypto Market News'),
                        'description': content.get('summary', 'Latest cryptocurrency market updates'),
                        'source': content.get('provider', {}).get('displayName', 'Market News'),
                        'time': content.get('pubDate', '').split('T')[0] + ' | ' + content.get('pubDate', '')[:16][-5:] if 'pubDate' in content else 'Today',
                        'url': content.get('canonicalUrl', {}).get('url', '#') if 'canonicalUrl' in content else '#',
                        'thumbnail': content.get('thumbnail', {}).get('originalUrl', '') if 'thumbnail' in content else ''
                    })
    except Exception as e:
        print(f"Error fetching crypto news: {str(e)}")
        # Fallback to hardcoded news if API fails
        crypto_news = [
            {'title': 'Bitcoin, Ethereum, Crypto', 'description': 'News and Price Data', 'source': 'News Media', 'time': '1h ago', 'url': '#', 'thumbnail': ''},
            {'title': "Coinbase's Junk Bonds Show", 'description': 'Crypto Rally is Going...', 'source': 'News Media', 'time': '2h ago', 'url': '#', 'thumbnail': ''},
            {'title': "JPMorgan CEO's statement", 'description': 'made Bitcoin price fell...', 'source': 'News Media', 'time': '3h ago', 'url': '#', 'thumbnail': ''}
        ]
    # for crypto in cryptos:
    #     print(f"{crypto['symbol']}: {crypto['price']}")
    context = {
        'all_stocks': sp500_tickers,
        'active_tab': active_tab,
        'all_cryptos': [c.replace('-USD', '') for c in crypto_tickers],
        'selected_stocks': selected_stocks,
        'selected_cryptos': selected_cryptos,
        'stocks_data': stocks_data,
        'stock_top_price': stock_top_price,
        'stock_lowest_price': stock_lowest_price,
        'today_high': today_high,
        'today_low': today_low,
        'today_close': today_close,
        'high_change_pct': high_change_pct,
        'low_change_pct': low_change_pct,
        'previous_close_avg': previous_close_avg,
        'simple_stocks_data': simple_stocks_data,
        'previous_high': previous_high,  # Include aggregate previous high
        'previous_low': previous_low,    # Include aggregate previous low
        'chart_labels': json.dumps(chart_stock['history']['dates']),
        'chart_close': json.dumps(chart_stock['history']['prices']),
        'campaign_performance': campaign_performance,
        'trend_chart_data': json.dumps(trend_chart_data),
        'top_performers_chart_data': json.dumps(top_performers_chart_data),
        'cryptos': cryptos,
        'crypto_activities': [
            {'coin': 'Bitcoin', 'type': 'Sell', 'amount': 2435.80, 'time': 'Today | 18:40'},
            {'coin': 'Ethereum', 'type': 'Buy', 'amount': 1435.72, 'time': 'Today | 14:02'},
            {'coin': 'Algorand', 'type': 'Buy', 'amount': 435.24, 'time': 'Today | 19:12'}
        ],
        'crypto_news': crypto_news[:3],
        'working_balance': 2400.172
    }
    
    return render(request, "stockwebsite/home.html", context)

def stock_data(request):
    symbol = request.GET.get('symbol')
    if not symbol:
        return JsonResponse({'error': 'No symbol provided'}, status=400)
    
    try:
        stock = yf.Ticker(symbol)
        hist = stock.history(period="1mo")
        
        return JsonResponse({
            'symbol': symbol,
            'history': {
                'dates': hist.index.strftime('%Y-%m-%d').tolist(),
                'prices': hist['Close'].tolist()
            }
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
    
from django.contrib.auth import logout
from django.shortcuts import redirect

def custom_logout(request):
    logout(request)
    return redirect('signin_user')