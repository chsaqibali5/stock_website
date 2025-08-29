from django.shortcuts import render
# from django.contrib.auth.models import User
from django.contrib.auth import get_user_model

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.shortcuts import render, redirect
import json
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
User = get_user_model()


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
        user = User.objects.create_user(
            username=email,
            email=email,
            first_name=first_name,
            last_name=last_name,
            password=password
        )

        return JsonResponse({'status': 'success', 'message': 'Account created successfully.'})

    return render(request, 'stockwebsite/signup.html')

# views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.contrib import messages
from .models import CustomUser
from .forms import CustomUserCreationForm, CustomUserChangeForm
from django.views.decorators.http import require_http_methods
from django.db.models import Q

# views.py
from django.http import JsonResponse
from django.contrib.auth import get_user_model
from django.views.decorators.csrf import csrf_exempt

CustomUser = get_user_model()

@csrf_exempt  # Temporary for debugging
def add_user(request):
    if request.method == 'POST':
        try:
            logger.debug(f"Received POST data: {request.POST}")
            
            # Validate required fields
            required = ['username', 'email', 'password1', 'password2']
            if any(field not in request.POST for field in required):
                missing = [f for f in required if f not in request.POST]
                return JsonResponse({
                    'success': False,
                    'message': f'Missing fields: {missing}'
                }, status=400)
            
            # Password match check
            if request.POST['password1'] != request.POST['password2']:
                return JsonResponse({
                    'success': False,
                    'message': 'Passwords do not match'
                }, status=400)
            
            # Create user
            user = CustomUser.objects.create_user(
                username=request.POST['username'],
                email=request.POST['email'],
                password=request.POST['password1'],
                first_name=request.POST.get('first_name', ''),
                last_name=request.POST.get('last_name', ''),
                status=request.POST.get('status', 'active'),
                is_verified=request.POST.get('is_verified') == 'true'
            )
            
            return JsonResponse({
                'success': True,
                'message': 'User created successfully',
                'user_id': user.id
            })
            
        except Exception as e:
            logger.exception("Error creating user")
            return JsonResponse({
                'success': False,
                'message': str(e)
            }, status=400)
    
    return JsonResponse({
        'success': False,
        'message': 'Invalid request method'
    }, status=405)

def is_admin(user):
    return user.is_staff

from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required
@login_required
def user_management(request):
    # Get search parameters
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    verified_filter = request.GET.get('is_verified', '')

    # Start with all users
    users = CustomUser.objects.all().order_by('-date_joined')

    # Apply filters
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )

    if status_filter:
        users = users.filter(status=status_filter)

    if verified_filter:
        users = users.filter(is_verified=(verified_filter == 'true'))

    # Pagination
    paginator = Paginator(users, 25)  # Show 25 users per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    users = CustomUser.objects.all().order_by('-date_joined')
    # context = {'users': users}
    # return render(request, 'user_management.html', context)
    context = {
        'users': users,
        'search_query': search_query,
        'status_filter': status_filter,
        'verified_filter': verified_filter,
    }
    return render(request, 'stockwebsite/user_management.html', context)

@require_http_methods(["POST"])
@login_required
@user_passes_test(is_admin)
def add_user(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_verified = request.POST.get('is_verified') == 'true'
            user.status = request.POST.get('status', 'active')
            user.save()
            
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'User created successfully!'
                })
            messages.success(request, 'User created successfully!')
            return redirect('stockwebsite/user_management')
        else:
            errors = []
            for field, error_list in form.errors.items():
                for error in error_list:
                    errors.append(f"{field}: {error}")
            
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'errors': errors
                }, status=400)
            
            for error in errors:
                messages.error(request, error)
            return redirect('stockwebsite/user_management')

@login_required
@user_passes_test(is_admin)
def get_user_details(request):
    user_id = request.GET.get('user_id')
    try:
        user = CustomUser.objects.get(id=user_id)
        return JsonResponse({
            'success': True,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'status': user.status,
                'is_verified': user.is_verified,
            }
        })
    except CustomUser.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'User not found'
        }, status=404)

@require_http_methods(["POST"])
@login_required
@user_passes_test(is_admin)
def update_user(request, user_id):
    try:
        user = CustomUser.objects.get(id=user_id)
        form = CustomUserChangeForm(request.POST, instance=user)
        
        if form.is_valid():
            updated_user = form.save(commit=False)
            updated_user.is_verified = request.POST.get('is_verified') == 'true'
            updated_user.status = request.POST.get('status', 'active')
            
            # Update password if provided
            new_password = request.POST.get('new_password')
            if new_password:
                updated_user.set_password(new_password)
            
            updated_user.save()
            
            return JsonResponse({
                'success': True,
                'message': 'User updated successfully!'
            })
        else:
            errors = []
            for field, error_list in form.errors.items():
                for error in error_list:
                    errors.append(f"{field}: {error}")
            
            return JsonResponse({
                'success': False,
                'errors': errors
            }, status=400)
    except CustomUser.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'User not found'
        }, status=404)

from django.contrib.auth import get_user_model

@require_http_methods(["POST"])
@login_required
@user_passes_test(is_admin)
def toggle_user_status(request, user_id):
    if request.method == 'POST':
        User = get_user_model()  # This will get your custom user model
        try:
            user = User.objects.get(id=user_id)
            action = request.POST.get('action')
            
            if action == 'suspend':
                user.status = 'suspended'
                message = 'User suspended successfully'
            else:
                user.status = 'active'
                message = 'User activated successfully'
                
            user.save()
            return JsonResponse({'success': True, 'message': message})
            
        except User.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'User not found'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=500)
    
    return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)

@require_http_methods(["POST"])
@login_required
@user_passes_test(is_admin)
def delete_user(request, user_id):
    try:
        user = CustomUser.objects.get(id=user_id)
        if user == request.user:
            return JsonResponse({
                'success': False,
                'message': 'You cannot delete your own account'
            }, status=400)
        
        user.delete()
        return JsonResponse({
            'success': True,
            'message': 'User has been deleted'
        })
    except CustomUser.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'User not found'
        }, status=404)
    

import yfinance as yf
from django.shortcuts import render
import json
from datetime import datetime, timedelta


from django.core.cache import cache
from django.conf import settings
import yfinance as yf
import pandas as pd
import json
from datetime import datetime, timedelta

# Cache timeout settings (in seconds)
STOCK_CACHE_TIMEOUT = 60 * 15  # 15 minutes
CRYPTO_CACHE_TIMEOUT = 60 * 15  # 15 minutes
NEWS_CACHE_TIMEOUT = 60 * 30    # 30 minutes

def get_sp500_tickers():
    """Get S&P 500 tickers with caching"""
    cache_key = 'sp500_tickers'
    tickers = cache.get(cache_key)
    
    if not tickers:
        try:
            sp500_url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
            sp500_table = pd.read_html(sp500_url)
            tickers = sp500_table[0]['Symbol'].tolist()
            cache.set(cache_key, tickers, timeout=STOCK_CACHE_TIMEOUT)
        except Exception as e:
            print(f"Error fetching S&P 500 tickers: {str(e)}")
            tickers = ['AAPL', 'MSFT', 'GOOG']  # Fallback tickers
    return tickers

def get_crypto_tickers():
    """Get crypto tickers with caching"""
    cache_key = 'crypto_tickers'
    tickers = cache.get(cache_key)
    
    if not tickers:
        tickers = ['BTC-USD', 'ETH-USD', 'SOL-USD', 'ADA-USD', 'DOGE-USD', 
                  'XRP-USD', 'DOT-USD', 'AVAX-USD', 'BNB-USD', 'MATIC-USD']
        cache.set(cache_key, tickers, timeout=CRYPTO_CACHE_TIMEOUT)
    return tickers

def get_stock_data(symbol):
    """Get stock data with caching"""
    cache_key = f'stock_data_{symbol}'
    data = cache.get(cache_key)
    
    if not data:
        try:
            stock = yf.Ticker(symbol)
            hist = stock.history(period="7d")
            info = stock.info
            
            if not hist.empty:
                data = {
                    'symbol': symbol,
                    'info': info,
                    'history': hist
                }
                cache.set(cache_key, data, timeout=STOCK_CACHE_TIMEOUT)
        except Exception as e:
            print(f"Error fetching stock data for {symbol}: {str(e)}")
            return None
    
    return data

def get_crypto_data(symbol):
    """Get crypto data with caching"""
    cache_key = f'crypto_data_{symbol}'
    data = cache.get(cache_key)
    
    if not data:
        try:
            if not symbol.endswith('-USD'):
                symbol = f"{symbol}-USD"
            crypto = yf.Ticker(symbol)
            info = crypto.info
            hist = crypto.history(period='7d', interval='1d')
            
            if not hist.empty:
                data = {
                    'symbol': symbol,
                    'info': info,
                    'history': hist
                }
                cache.set(cache_key, data, timeout=CRYPTO_CACHE_TIMEOUT)
        except Exception as e:
            print(f"Error fetching crypto data for {symbol}: {str(e)}")
            return None
    
    return data

def get_crypto_news(cryptos):
    """Get crypto news with caching"""
    cache_key = f'crypto_news_{"_".join(sorted(cryptos))}'
    news = cache.get(cache_key)
    
    if not news:
        news = []
        try:
            for crypto in cryptos[:3]:  # Limit to top 3 cryptos
                try:
                    ticker = yf.Ticker(crypto)
                    items = ticker.news[:2]  # Get latest 2 news items per crypto
                    
                    for item in items:
                        if 'content' in item:
                            content = item['content']
                            news.append({
                                'title': content.get('title', 'Crypto News'),
                                'description': content.get('summary', 'Latest cryptocurrency news'),
                                'source': content.get('provider', {}).get('displayName', 'News Source'),
                                'time': format_news_date(content.get('pubDate')),
                                'url': content.get('canonicalUrl', {}).get('url', '#'),
                                'thumbnail': content.get('thumbnail', {}).get('originalUrl', '')
                            })
                except Exception as e:
                    print(f"Error fetching news for {crypto}: {str(e)}")
                    continue
            
            # If no crypto-specific news, get general crypto market news
            if not news:
                btc = yf.Ticker('BTC-USD')
                items = btc.news[:3]
                for item in items:
                    if 'content' in item:
                        content = item['content']
                        news.append({
                            'title': content.get('title', 'Crypto Market News'),
                            'description': content.get('summary', 'Latest cryptocurrency market updates'),
                            'source': content.get('provider', {}).get('displayName', 'Market News'),
                            'time': format_news_date(content.get('pubDate')),
                            'url': content.get('canonicalUrl', {}).get('url', '#'),
                            'thumbnail': content.get('thumbnail', {}).get('originalUrl', '')
                        })
            
            cache.set(cache_key, news, timeout=NEWS_CACHE_TIMEOUT)
        except Exception as e:
            print(f"Error fetching crypto news: {str(e)}")
            news = []  # Will use fallback later
    
    return news

def format_news_date(pub_date):
    """Format news publication date"""
    if not pub_date:
        return 'Today'
    try:
        dt = datetime.strptime(pub_date, '%Y-%m-%dT%H:%M:%SZ')
        if dt.date() == datetime.today().date():
            return 'Today | ' + dt.strftime('%H:%M')
        return dt.strftime('%Y-%m-%d | %H:%M')
    except:
        return 'Today'

def stock_data_view(request):
    # Get available tickers (cached)
    sp500_tickers = get_sp500_tickers()
    crypto_tickers = get_crypto_tickers()
    
    # Get selected stocks/cryptos from GET params or use defaults
    selected_stocks = request.GET.getlist('stocks', ['AAPL', 'MSFT', 'GOOG'])
    selected_cryptos = request.GET.getlist('cryptos', ['BTC-USD', 'ETH-USD', 'SOL-USD'])
    
    # Process selected stocks with caching
    stocks_data = []
    for symbol in selected_stocks:
        data = get_stock_data(symbol)
        if data:
            try:
                hist = data['history']
                info = data['info']
                
                today_data = hist.iloc[-1]
                current_price = info.get('currentPrice', today_data['Close'])
                day_high = info.get('dayHigh', today_data['High'])
                day_low = info.get('dayLow', today_data['Low'])
                
                prev_data = hist.iloc[-2] if len(hist) > 1 else today_data
                previous_close = info.get('regularMarketPreviousClose', prev_data['Close'])
                previous_high = prev_data['High']
                previous_low = prev_data['Low']
                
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
                    'previous_high': previous_high,
                    'previous_low': previous_low,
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
                print(f"Error processing stock data for {symbol}: {str(e)}")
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
    # Process simple stocks data for individual cards
    simple_stocks_data = []
    for symbol in selected_stocks:
        data = get_stock_data(symbol)
        if data:
            try:
                hist = data['history']
                info = data['info']
                
                current_price = info.get('currentPrice', hist['Close'].iloc[-1])
                previous_close = info.get('regularMarketPreviousClose', 
                                       hist['Close'].iloc[-2] if len(hist) > 1 else current_price)
                change_pct = ((current_price - previous_close) / previous_close) * 100
                
                simple_stocks_data.append({
                    'symbol': symbol,
                    'name': info.get('shortName', info.get('longName', symbol)),
                    'current_price': current_price,
                    'change_pct': change_pct,
                    'history': {
                        'dates': hist.index.strftime('%Y-%m-%d').tolist(),
                        'prices': hist['Close'].tolist()
                    }
                })
            except Exception as e:
                print(f"Error processing simple stock data for {symbol}: {str(e)}")
                continue

    # Calculate aggregate metrics (same as before)
    # ... [keep your existing aggregate metrics calculation code] ...

    # Process crypto data with caching
    cryptos = []
    for symbol in selected_cryptos:
        data = get_crypto_data(symbol)
        if data:
            try:
                hist = data['history']
                info = data['info']
                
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
                print(f"Error processing crypto data for {symbol}: {str(e)}")
                continue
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
    # Get crypto news with caching
    crypto_news = get_crypto_news(selected_cryptos)
    if not crypto_news:  # Fallback if no news from API
        crypto_news = [
            {'title': 'Bitcoin, Ethereum, Crypto', 'description': 'News and Price Data', 
             'source': 'News Media', 'time': '1h ago', 'url': '#', 'thumbnail': ''},
            {'title': "Coinbase's Junk Bonds Show", 'description': 'Crypto Rally is Going...', 
             'source': 'News Media', 'time': '2h ago', 'url': '#', 'thumbnail': ''},
            {'title': "JPMorgan CEO's statement", 'description': 'made Bitcoin price fell...', 
             'source': 'News Media', 'time': '3h ago', 'url': '#', 'thumbnail': ''}
        ]
    active_tab = request.GET.get('active_tab', 'normal')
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
    
    return render(request, "stockwebsite/stock_data.html", context)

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



from django.http import JsonResponse


def get_stock_news(symbol):
    """Get stock news with caching"""
    cache_key = f'stock_news_{symbol}'
    news = cache.get(cache_key)
    # Try to get cached news
    news_data = cache.get(cache_key)
    if news_data is not None:
        return news_data
    if not news:
        news = []
        try:
            ticker = yf.Ticker(symbol)
            items = ticker.news[:5]  # Get latest 5 news items
            
            for item in items:
                if 'content' in item:
                    content = item['content']
                    news.append({
                        'title': content.get('title', 'Stock News'),
                        'description': content.get('summary', 'Latest stock news'),
                        'source': content.get('provider', {}).get('displayName', 'News Source'),
                        'time': format_news_date(content.get('pubDate')),
                        'url': content.get('canonicalUrl', {}).get('url', '#'),
                        'thumbnail': content.get('thumbnail', {}).get('originalUrl', '')
                    })
            
            # Cache for 1 hour (3600 seconds)
            cache.set(cache_key, news, timeout=3600)
        except Exception as e:
            print(f"Error fetching stock news: {str(e)}")
            news = []  # Will use fallback later
    # print(news)
    return news

def trend_analysis_view(request):
    def replace_nan(obj):
        if isinstance(obj, float) and math.isnan(obj):
            return None
        return obj
    # Get symbol from request or default to AAPL
    symbol = request.GET.get('symbol', 'AAPL')
    period = request.GET.get('period', '1y')  # Default to 1 year
    
    stock = yf.Ticker(symbol)
    hist = stock.history(period="1y")
    
    # Calculate moving averages
    hist['MA50'] = hist['Close'].rolling(window=50).mean()
    try:
        stock = yf.Ticker(symbol)
        
        # Get historical data for different periods
        hist_1y = stock.history(period="1y")
        hist_6mo = stock.history(period="6mo")
        hist_1mo = stock.history(period="1mo")
        
        # Get basic stock info
        info = stock.info
        
        # Calculate moving averages
        hist_1y['MA50'] = hist_1y['Close'].rolling(window=50).mean().fillna(0)
        hist_1y['MA200'] = hist_1y['Close'].rolling(window=200).mean().fillna(0)

        
        # Prepare data for visualizations
        trend_data = {
            'symbol': symbol,
            'name': info.get('shortName', info.get('longName', symbol)),
            'current_price': info.get('currentPrice', hist_1y['Close'].iloc[-1]),
            'previous_close': info.get('regularMarketPreviousClose', hist_1y['Close'].iloc[-2] if len(hist_1y) > 1 else hist_1y['Close'].iloc[-1]),
            'hist_1y': {
                'dates': hist_1y.index.strftime('%Y-%m-%d').tolist(),
                'prices': hist_1y['Close'].tolist(),
                'ma50': hist_1y['MA50'].tolist(),
                'ma200': hist_1y['MA200'].tolist(),
                'volumes': hist_1y['Volume'].tolist()
            },
            'hist_6mo': {
                'dates': hist_6mo.index.strftime('%Y-%m-%d').tolist(),
                'prices': hist_6mo['Close'].tolist()
            },
            'hist_1mo': {
                'dates': hist_1mo.index.strftime('%Y-%m-%d').tolist(),
                'prices': hist_1mo['Close'].tolist()
            },
            'sector': info.get('sector', 'N/A'),
            'industry': info.get('industry', 'N/A'),
            'market_cap': info.get('marketCap', 0),
            'pe_ratio': info.get('trailingPE', 0),
            'beta': info.get('beta', 0),
            '52_week_high': info.get('fiftyTwoWeekHigh', 0),
            '52_week_low': info.get('fiftyTwoWeekLow', 0)
        }
        
        # Calculate performance metrics
        if len(hist_1y) > 1:
            start_price = hist_1y['Close'].iloc[0]
            current_price = hist_1y['Close'].iloc[-1]
            trend_data['ytd_return'] = ((current_price - start_price) / start_price) * 100
        # Convert NaN to null before JSON serialization
        trend_data_cleaned = json.loads(json.dumps(trend_data, default=str))
        trend_data_cleaned = json.loads(json.dumps(trend_data_cleaned, default=replace_nan))
        # Prepare context
        stock_news = get_stock_news(symbol)
        # Get stock news
        context = {
            'trend_data': trend_data,
            'trend_data_json': json.dumps(trend_data_cleaned),
            'all_stocks': get_sp500_tickers(),
            'selected_symbol': symbol,
            'stock_news': stock_news,
            'selected_period': period
        }
        
        return render(request, "stockwebsite/trend_analysis.html", context)
        
    except Exception as e:
        print(f"Error in trend analysis: {str(e)}")
        return render(request, "stockwebsite/trend_analysis.html", {
            'error': str(e),
            'all_stocks': get_sp500_tickers(),
            'stock_news': []
        })



import yfinance as yf
import pandas as pd
from django.shortcuts import render
from django.core.serializers.json import DjangoJSONEncoder
import json
from datetime import datetime
from django.core.serializers.json import DjangoJSONEncoder
import pandas as pd
import numpy as np
from datetime import datetime

class CustomJSONEncoder(DjangoJSONEncoder):
    def default(self, obj):
        if isinstance(obj, (pd.Timestamp, datetime)):
            return obj.strftime('%Y-%m-%d')
        elif isinstance(obj, (np.integer, np.int_, np.intc, np.intp, np.int8,
                            np.int16, np.int32, np.int64, np.uint8,
                            np.uint16, np.uint32, np.uint64)):
            return int(obj)
        elif isinstance(obj, (np.floating, np.float_, np.float16, np.float32, np.float64)):
            return float(obj)
        elif isinstance(obj, (np.ndarray,)):
            return obj.tolist()
        elif isinstance(obj, (pd.Series, pd.DataFrame)):
            return obj.to_dict()
        elif hasattr(obj, 'to_json'):
            return obj.to_json()
        return super().default(obj)
    
def summary_view(request):
    symbol = request.GET.get('symbol', 'AAPL')
    symbol = symbol.lstrip('$')
    # all_stocks = ['AAPL', 'MSFT', 'GOOG', 'AMZN', 'META', 'TSLA', 'NVDA', 'JPM', 'V', 'WMT']
    
    try:
        stock = yf.Ticker(symbol)
        info = stock.info
        
        # Get historical data (1 year daily)
        hist_1y = stock.history(period='1y', interval='1d')
        hist_1y.index = pd.to_datetime(hist_1y.index).tz_localize(None)
        
        # Update your financial_metrics definition to match Yahoo Finance's column names
        financial_metrics = {
            'income': [
                'Total Revenue',
                'Gross Profit', 
                'Operating Income',
                'Net Income'
            ],
            'balance': [
                'Total Assets',
                'Total Liabilities Net Minority Interest',
                'Total Equity Gross Minority Interest'
            ],
            'cashflow': [
                'Operating Cash Flow',
                'Investing Cash Flow',
                'Financing Cash Flow'
            ]
        }

        # Update the process_financials function to handle metric name variations
        def process_financials(df, statement_type=''):
            if df is None or df.empty:
                return {}
            
            # Mapping of your preferred names to possible Yahoo Finance names
            key_mapping = {
                'totalRevenue': ['Total Revenue', 'totalRevenue'],
                'grossProfit': ['Gross Profit', 'grossProfit'],
                'operatingIncome': ['Operating Income', 'operatingIncome'],
                'netIncome': ['Net Income', 'netIncome'],
                'totalAssets': ['Total Assets', 'totalAssets'],
                'totalLiabilities': ['Total Liabilities Net Minority Interest', 'totalLiabilities'],
                'totalStockholderEquity': ['Total Equity Gross Minority Interest', 'totalStockholderEquity'],
                'operatingCashflow': ['Operating Cash Flow', 'operatingCashflow'],
                'investingCashflow': ['Investing Cash Flow', 'investingCashflow'],
                'financingCashflow': ['Financing Cash Flow', 'financingCashflow']
            }
            
            processed = {}
            df = df.T
            df.index = df.index.astype(str)
            
            for date, row in df.iterrows():
                date_data = {}
                for your_key, possible_keys in key_mapping.items():
                    for key in possible_keys:
                        if key in row:
                            date_data[your_key] = row[key]
                            break
                processed[date] = date_data
            
            return processed
        
        # Process financial statements
        financials = {
            'income': process_financials(stock.financials),
            'balance': process_financials(stock.balance_sheet),
            'cashflow': process_financials(stock.cashflow)
        }

        # Before passing to template, print the financial data structure
        # print("Final financials data structure:")
        # for stmt_type in financials:
        #     print(f"\n{stmt_type.upper()} STATEMENT DATA:")
        #     for date, metrics in financials[stmt_type].items():
        #         print(f"\nDate: {date}")
        #         for metric, value in metrics.items():
        #             print(f"  {metric}: {value}")
        # Only use N/A placeholder if absolutely no data exists
        for statement_type in ['income', 'balance', 'cashflow']:
            if not financials[statement_type]:
                financials[statement_type] = {'N/A': {'N/A': 'No data available'}}
        # Define financial metrics to display
        financial_metrics = {
            'income': ['totalRevenue', 'grossProfit', 'operatingIncome', 'netIncome'],
            'balance': ['totalAssets', 'totalLiabilities', 'totalStockholderEquity'],
            'cashflow': ['operatingCashflow', 'investingCashflow', 'financingCashflow']
        }
        
        # Process analyst recommendations
        analyst_ratings = []
        if stock.recommendations is not None:
            try:
                # Convert the recommendations DataFrame to a list of dictionaries
                ratings_data = stock.recommendations.to_dict('records')
                
                # Process each period's data
                for period_data in ratings_data:
                    analyst_ratings.append({
                        'period': period_data.get('period', 'N/A'),
                        'strong_buy': period_data.get('strongBuy', 0),
                        'buy': period_data.get('buy', 0),
                        'hold': period_data.get('hold', 0),
                        'sell': period_data.get('sell', 0),
                        'strong_sell': period_data.get('strongSell', 0)
                    })
            except Exception as e:
                print(f"Error processing analyst ratings: {str(e)}")
                analyst_ratings = []
        
        # Process splits data
        splits_data = {}
        if stock.splits is not None:
            for date, ratio in stock.splits.items():
                try:
                    date_str = date.strftime('%Y-%m-%d') if hasattr(date, 'strftime') else str(date)
                    splits_data[date_str] = float(ratio)
                except Exception as e:
                    print(f"Skipping split entry: {str(e)}")
                    continue
        
        # Process dividends history
        dividends_history = {}
        if stock.dividends is not None:
            for date, amount in stock.dividends.tail(5).items():
                try:
                    date_str = date.strftime('%Y-%m-%d') if hasattr(date, 'strftime') else str(date)
                    dividends_history[date_str] = float(amount)
                except Exception as e:
                    print(f"Skipping dividend entry: {str(e)}")
                    continue

        # Prepare the complete data structure
        summary_data = {
            'market': {
                
                'price': info.get('currentPrice', info.get('regularMarketPrice', 0)),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 'N/A'),
                'beta': info.get('beta', 'N/A'),
                '52_week_high': info.get('fiftyTwoWeekHigh', 'N/A'),
                '52_week_low': info.get('fiftyTwoWeekLow', 'N/A'),
                'volume': info.get('volume', 'N/A'),
                'avg_volume': info.get('averageVolume', 'N/A')
            },
            'profile': {
                'name': info.get('longName', symbol),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'country': info.get('country', 'N/A'),
                'website': info.get('website', 'N/A'),
                'employees': info.get('fullTimeEmployees', 'N/A'),
                'description': info.get('longBusinessSummary', 'N/A')
            },
            'history': {
                'dates': [date.strftime('%Y-%m-%d') for date in hist_1y.index],
                'prices': [round(float(p), 2) for p in hist_1y['Close']],
                'volumes': [int(v) for v in hist_1y['Volume']]
            },
            # 'financials': {
            #     'income': financials,
                # 'balance': balance_sheet,
                # 'cashflow': cashflow
            # },
            'analysts': {
                'ratings': analyst_ratings,
                'target_price': info.get('targetMeanPrice', 'N/A')
            },
            'options': {
                'expirations': [str(d) for d in stock.options] if stock.options else []
            },
            'dividends': {
                'annual': info.get('dividendRate', 0),
                'yield': info.get('dividendYield', 0),
                'history': dividends_history
            },
            'splits': splits_data,
            'financials': financials,
            'financial_metrics': financial_metrics
        }
        
        # Get data for different time periods
        symbol = symbol.lstrip('$')
        stock = yf.Ticker(symbol)
        info = stock.info
        hist_1mo = stock.history(period='1mo', interval='1d')
        hist_1y = stock.history(period='1y', interval='1d')
        hist_max = stock.history(period='max', interval='1wk')
        
        # Convert indices to timezone-naive
        for hist in [hist_1mo, hist_1y, hist_max]:
            hist.index = pd.to_datetime(hist.index).tz_localize(None)
        
        # Calculate returns
        def calculate_return(hist):
            if len(hist) < 2:
                return None
            return ((hist['Close'].iloc[-1] - hist['Close'].iloc[0]) / hist['Close'].iloc[0]) * 100
        
        # Calculate MACD
        def calculate_macd(hist):
            close = hist['Close']
            exp12 = close.ewm(span=12, adjust=False).mean()
            exp26 = close.ewm(span=26, adjust=False).mean()
            macd = exp12 - exp26
            signal = macd.ewm(span=9, adjust=False).mean()
            return {
                'current': float(round(macd.iloc[-1], 4)),
                'signal': float(round(signal.iloc[-1], 4))
            }
        # Prepare chart data
        def prepare_chart_data(hist):
            return {
                'dates': [date.strftime('%Y-%m-%d') for date in hist.index],
                'prices': [round(float(p), 2) for p in hist['Close']]
            }
        # Prepare summary data
        summary_data_2 = {
            'basic_info': {
                'name': info.get('longName', symbol),
                'symbol': symbol,
                'price': float(round(hist_1mo['Close'].iloc[-1], 2)),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': float(round(info.get('trailingPE', 0), 2)) if info.get('trailingPE') else 'N/A'
            },
            'performance': {
                '1mo': calculate_return(hist_1mo),
                '1y': calculate_return(hist_1y),
                'max': calculate_return(hist_max),
                'ytd': calculate_return(hist_1y[hist_1y.index.year == pd.Timestamp.now().year])
            },
            'technical': {
                '1mo_macd': calculate_macd(hist_1mo),
                '1y_macd': calculate_macd(hist_1y)
            },
            'chart_data_1mo': prepare_chart_data(hist_1mo),
            'chart_data_1y': prepare_chart_data(hist_1y),
            'volatility': {
                '30_day': float(round(hist_1mo['Close'].pct_change().std() * np.sqrt(252) * 100, 2)),
                '1y': float(round(hist_1y['Close'].pct_change().std() * np.sqrt(252) * 100, 2))
            }
        }

        # print("Data types in summary_data:")
        # for key, value in summary_data.items():
        #     print(f"{key}: {type(value)}")
        #     if isinstance(value, dict):
        #         for subkey, subvalue in value.items():
        #             print(f"  {subkey}: {type(subvalue)}")

        def check_json_serializable(data, path=""):
            if isinstance(data, (str, int, float, bool, type(None))):
                return True
            elif isinstance(data, dict):
                for k, v in data.items():
                    if not isinstance(k, (str, int, float, bool, type(None))):
                        print(f"Invalid key at {path}: {k} ({type(k)})")
                        return False
                    if not check_json_serializable(v, f"{path}.{k}"):
                        return False
                return True
            elif isinstance(data, (list, tuple)):
                for i, item in enumerate(data):
                    if not check_json_serializable(item, f"{path}[{i}]"):
                        return False
                return True
            else:
                print(f"Non-serializable object at {path}: {data} ({type(data)})")
                return False

        # print("Checking summary_data serializability...")
        # check_json_serializable(summary_data)
        # print("Financials data:", stock.financials)
        # print("Balance sheet:", stock.balance_sheet)
        # print("Cash flow:", stock.cashflow)
        # print("Raw financials data:")
        # print(stock.financials.head())

        # print("Raw balance sheet:")
        # print(stock.balance_sheet.head())

        # print("Raw cash flow:")
        # print(stock.cashflow.head())
        import json
        import math

        def clean_financial_data(data):
            # Recursively replace NaN with None
            if isinstance(data, dict):
                return {k: clean_financial_data(v) for k, v in data.items()}
            elif isinstance(data, list):
                return [clean_financial_data(item) for item in data]
            elif isinstance(data, float) and math.isnan(data):
                return None
            return data

        # Before sending to frontend:
        summary_data = clean_financial_data(summary_data)
        
        context = {
            'all_stocks': get_sp500_tickers(),
            'selected_symbol': symbol,
            'data': summary_data,
            'summary_data': summary_data_2,
            'summary_data_json': json.dumps(summary_data_2,),
            'summary_data_json': json.dumps(summary_data_2, cls=CustomJSONEncoder),
            'data_json': json.dumps(summary_data, cls=CustomJSONEncoder)
        }
        # print(stock.financials.head())
        # print(stock.recommendations.head())
        # print(stock.financials.head())
        # print(stock.recommendations.head())
    except Exception as e:
        context = {
            'error': f"Failed to fetch summary for {symbol}: {str(e)}",
            'all_stocks': get_sp500_tickers(),
            'selected_symbol': symbol
        }
        
        print(f"Error processing {symbol} at {datetime.now()}:")
        print(f"Error type: {type(e)}")
        print(f"Error details: {str(e)}")
        raise  # Re-raise the error after logging
    return render(request, 'stockwebsite/summary.html', context)

import yfinance as yf
from django.shortcuts import render
from django.utils import timezone
from datetime import timedelta
import json
import numpy as np

def history_view(request):
    # Get parameters from request
    symbol = request.GET.get('symbol', 'AAPL')  # Default to AAPL
    range = request.GET.get('range', '1y')      # Default to 1 year
    
    try:
        # Get stock data from Yahoo Finance
        stock = yf.Ticker(symbol)
        info = stock.info
        
        # Determine period and interval based on selected range
        period_map = {
            '1mo': ('1mo', '1d'),
            '6mo': ('6mo', '1d'),
            '1y': ('1y', '1d'),
            '5y': ('5y', '1wk'),
            'max': ('max', '3mo')
        }
        period, interval = period_map.get(range, ('1y', '1d'))
        
        # Get historical data
        hist = stock.history(period=period, interval=interval)
        
        # Handle missing 'Adj Close' column
        if 'Adj Close' not in hist.columns:
            hist['Adj Close'] = hist['Close']

        # Calculate returns and metrics
        current_price = hist['Close'].iloc[-1]
        prev_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
        daily_change = ((current_price - prev_close) / prev_close) * 100
        
        # Calculate returns for different periods
        def calculate_return(data, days):
            if len(data) < days:
                return None
            start_price = data['Close'].iloc[-days]
            end_price = data['Close'].iloc[-1]
            return ((end_price - start_price) / start_price) * 100
            
        ytd_return = calculate_return(hist, min(len(hist), 252))  # Approx trading days in year
        one_year_return = calculate_return(hist, min(len(hist), 252))
        three_year_cagr = None
        five_year_cagr = None
        
        # For longer periods, calculate CAGR
        if range in ['5y', 'max']:
            if len(hist) > 252 * 3:  # At least 3 years of data
                start_price_3y = hist['Close'].iloc[0]
                end_price = hist['Close'].iloc[-1]
                years = len(hist) / 252
                three_year_cagr = ((end_price / start_price_3y) ** (1/years) - 1) * 100
                
            if len(hist) > 252 * 5:  # At least 5 years of data
                start_price_5y = hist['Close'].iloc[0]
                five_year_cagr = ((end_price / start_price_5y) ** (1/5) - 1) * 100
        
        # Prepare dividend data
        dividends = stock.dividends
        dividend_history = []
        if not dividends.empty:
            dividends = dividends.reset_index()
            for _, row in dividends.iterrows():
                dividend_history.append({
                    'date': row['Date'].strftime('%Y-%m-%d'),
                    'amount': round(row['Dividends'], 4)
                })
            
            # Group dividends by year
            dividend_years = {}
            for div in dividend_history:
                year = div['date'][:4]
                if year not in dividend_years:
                    dividend_years[year] = 0
                dividend_years[year] += div['amount']
            
            dividend_summary = {
                'annual': round(sum(dividend_years.values()) / len(dividend_years), 2),
                'yield': round(info.get('dividendYield', 0) * 100, 2),
                'payout_ratio': round(info.get('payoutRatio', 0) * 100, 2),
                'growth_5y': round(info.get('fiveYearAvgDividendYield', 0), 2)
            }
        else:
            dividend_summary = None
            dividend_years = {}
        
        splits = stock.splits
        split_history = []
        if not splits.empty:
            # Get full historical data (pre-adjusted)
            hist = stock.history(period="max", interval="1d", auto_adjust=False)
            hist.index = hist.index.tz_localize(None)
            
            splits = splits.reset_index()
            splits['Date'] = splits['Date'].dt.tz_localize(None)
            
            for _, row in splits.iterrows():
                split_date = row['Date']
                split_ratio = row['Stock Splits']
                
                if split_ratio > 1:  # Only process actual splits
                    try:
                        # Find the trading day before the split
                        pre_split_data = hist[hist.index < split_date].iloc[-1:]
                        # Find the trading day after the split
                        post_split_data = hist[hist.index >= split_date].iloc[:1]
                        
                        if not pre_split_data.empty and not post_split_data.empty:
                            price_before = round(pre_split_data['Close'].iloc[0], 2)
                            price_after = round(post_split_data['Close'].iloc[0], 2)
                            
                            # Verify the ratio matches price change
                            expected_ratio = price_before / price_after
                            if abs(expected_ratio - split_ratio) > 0.1:  # Allow 10% tolerance
                                print(f"Warning: Split ratio mismatch on {split_date.date()}")
                                print(f"Expected: {split_ratio:.2f}:1, Actual: {expected_ratio:.2f}:1")
                            
                            split_history.append({
                                'date': split_date.strftime('%Y-%m-%d'),
                                'ratio': f"1:{int(split_ratio)}",
                                'price_before': price_before,
                                'price_after': price_after,
                                'actual_ratio': round(expected_ratio, 2)
                            })
                    except Exception as e:
                        print(f"Error processing split on {split_date.date()}: {str(e)}")

        # Debug output
        print("\nVerified Stock Splits:")
        print(f"{'Date':<12} | {'Ratio':<8} | {'Price Before':>12} | {'Price After':>12} | {'Expected':<10}")
        print("-" * 65)
        for split in split_history:
            print(f"{split['date']} | {split['ratio']:<8} | ${split['price_before']:>11.2f} | ${split['price_after']:>11.2f} | {split['actual_ratio']:>4.2f}:1")
        # Calculate 30-day volatility
        if len(hist) >= 30:
            hist['returns'] = hist['Close'].pct_change()
            rolling_volatility = hist['returns'].rolling(window=30).std() * np.sqrt(252) * 100
            volatility_dates = hist.index[29:].strftime('%Y-%m-%d').tolist()
            volatility_values = rolling_volatility.dropna().round(2).tolist()
            volatility_data = {
                'dates': volatility_dates,
                'values': volatility_values
            }
        else:
            volatility_data = None
        

        # Get historical data (max 5 years) with timezone-naive timestamps
        hist = stock.history(period="5y", auto_adjust=False)
        hist.index = hist.index.tz_localize(None)  # Remove timezone info
        
        if hist.empty:
            raise ValueError("No historical data available")
        
        # Ensure Adj Close exists
        if 'Adj Close' not in hist.columns:
            hist['Adj Close'] = hist['Close']
        
        current_price = hist['Close'].iloc[-1]
        prev_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price

        # Helper function for return calculation
        def calculate_return(start_price, end_price):
            return ((end_price - start_price) / start_price) * 100 if start_price else None

        # Get timezone-naive current date
        now = pd.Timestamp.now().tz_localize(None)
        
        # 1. YTD Return (from first trading day of current year)
        current_year = now.year
        ytd_data = hist[hist.index.year >= current_year]
        ytd_return = calculate_return(ytd_data['Close'].iloc[0], current_price) if len(ytd_data) > 0 else None

        # 2. 1-Year Return (last 365 calendar days)
        one_year_ago = now - pd.DateOffset(years=1)
        one_year_data = hist[hist.index >= one_year_ago]
        one_year_return = calculate_return(one_year_data['Close'].iloc[0], current_price) if len(one_year_data) > 0 else None

        # 3. 3-Year CAGR (annualized)
        three_years_ago = now - pd.DateOffset(years=3)
        three_year_data = hist[hist.index >= three_years_ago]
        if len(three_year_data) > 0:
            years = len(three_year_data) / 252  # Approx trading days per year
            three_year_cagr = ((current_price / three_year_data['Close'].iloc[0]) ** (1/years) - 1) * 100
        else:
            three_year_cagr = None

        # 4. 5-Year CAGR (annualized)
        five_years_ago = now - pd.DateOffset(years=5)
        five_year_data = hist[hist.index >= five_years_ago]
        if len(five_year_data) > 0:
            years = len(five_year_data) / 252  # Approx trading days per year
            five_year_cagr = ((current_price / five_year_data['Close'].iloc[0]) ** (1/years) - 1) * 100
        else:
            five_year_cagr = None
        
        
        # Prepare historical data for table
        history_table = []
        for i, (date, row) in enumerate(hist.iterrows()):
            prev_close = hist['Close'].iloc[i-1] if i > 0 else row['Close']
            change = ((row['Close'] - prev_close) / prev_close) * 100 if i > 0 else 0
            
            history_table.append({
                'date': date.strftime('%Y-%m-%d'),
                'open': round(row['Open'], 2),
                'high': round(row['High'], 2),
                'low': round(row['Low'], 2),
                'close': round(row['Close'], 2),
                'adj_close': round(row['Adj Close'], 2),
                'volume': int(row['Volume']),
                'change': round(change, 2)
            })
        

        hist2 = stock.history(period="1y", interval="1d")
        
        # # Debug: Print raw data
        # print("Raw data sample:")
        # print(hist2[['Open', 'High', 'Low', 'Close']].tail())
        
        # Calculate daily returns
        hist2['returns'] = hist2['Close'].pct_change()
        
        # # Debug: Check returns
        # print("\nReturns sample:")
        # print(hist2['returns'].tail(30))
        
        # Calculate rolling volatility (skip NaN/inf values)
        hist2['volatility'] = (
            hist2['returns']
            .replace([np.inf, -np.inf], np.nan)
            .rolling(30, min_periods=15)
            .std() * np.sqrt(252) * 100  # Annualized
        )
        
        # Filter out zero/nan volatility
        volatility_df = hist2[['volatility']].dropna()
        volatility_df = volatility_df[volatility_df['volatility'] > 0]
        
        # Prepare volatility data
        volatility_data = {
            'dates': volatility_df.index.strftime('%Y-%m-%d').tolist(),
            'values': volatility_df['volatility'].round(2).tolist()
        }
        
        # # Debug output
        # print("\nVolatility calculation results:")
        # print(f"Total data points: {len(volatility_df)}")
        # print(f"Sample volatility: {volatility_df['volatility'].head().to_list()}")
        # print(f"Average volatility: {volatility_df['volatility'].mean():.2f}%")
        
        # Prepare chart data
        chart_data = {
            'dates': hist.index.strftime('%Y-%m-%d').tolist(),
            'prices': hist['Close'].round(2).tolist(),
            'adj_prices': hist['Adj Close'].round(2).tolist(),
            'volumes': hist['Volume'].tolist(),
            'ytd_return': round(ytd_return, 2) if ytd_return else None,
            '1y_return': round(one_year_return, 2) if one_year_return else None,
            '3y_cagr': round(three_year_cagr, 2) if three_year_cagr else None,
            '5y_cagr': round(five_year_cagr, 2) if five_year_cagr else None,
            'volatility': volatility_data
        }
        # Prepare context for template
        context = {
            'all_stocks': get_sp500_tickers(),
            'selected_symbol': symbol,
            'selected_range': range,
            'history_data': {
                'name': info.get('longName', symbol),
                'symbol': symbol,
                'current_price': round(current_price, 2),
                'previous_close': round(prev_close, 2),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': round(info.get('trailingPE', 0), 2),
                '52_week_high': round(info.get('fiftyTwoWeekHigh', 0), 2),
                '52_week_low': round(info.get('fiftyTwoWeekLow', 0), 2),
                'ytd_return': round(ytd_return, 2) if ytd_return else None,
                '1y_return': round(one_year_return, 2) if one_year_return else None,
                '3y_cagr': round(three_year_cagr, 2) if three_year_cagr else None,
                '5y_cagr': round(five_year_cagr, 2) if five_year_cagr else None,
                'dividends': dividend_history,
                'dividend_summary': dividend_summary,
                'dividend_years': json.dumps(list(dividend_years.keys())),
                'dividend_amounts': json.dumps(list(dividend_years.values())),
                'splits': split_history,
                'history': history_table,
                'volatility': volatility_data if len(volatility_df) > 0 else None,
                'avg_volatility': round(volatility_df['volatility'].mean(), 2) if len(volatility_df) > 0 else 0,
                'chart_json': json.dumps(chart_data)
            }
        }
        
    except Exception as e:
        context = {
            'error': f"Failed to fetch data for {symbol}: {str(e)}",
            'all_stocks': ['AAPL', 'MSFT', 'GOOG', 'AMZN', 'META', 'TSLA', 'NVDA', 'JPM', 'V', 'WMT'],
            'selected_symbol': symbol,
            'selected_range': range
        }
    
    # print(context)
    return render(request, 'stockwebsite/history.html', context)


def macd_view(request):
    symbol = request.GET.get('symbol', 'AAPL')
    range = request.GET.get('range', '1y')  # Default to 1 year
    
    try:
        stock = yf.Ticker(symbol)
        info = stock.info
        
        # Get historical data
        period_map = {
            '1mo': ('1mo', '1d'),
            '6mo': ('6mo', '1d'),
            '1y': ('1y', '1d'),
            '5y': ('5y', '1wk'),
            'max': ('max', '1mo')
        }
        period, interval = period_map.get(range, ('1y', '1d'))
        hist = stock.history(period=period, interval=interval)
        
        # Ensure index is datetime and convert to timezone-naive
        hist.index = pd.to_datetime(hist.index).tz_localize(None)
        
        # Calculate MACD (12, 26, 9)
        close_prices = hist['Close']
        exp12 = close_prices.ewm(span=12, adjust=False).mean()
        exp26 = close_prices.ewm(span=26, adjust=False).mean()
        macd = exp12 - exp26
        signal = macd.ewm(span=9, adjust=False).mean()
        histogram = macd - signal
        
        # Prepare chart data with proper date formatting
        macd_data = {
            'dates': [date.strftime('%Y-%m-%d') for date in hist.index],
            'prices': [float(round(price, 2)) for price in close_prices],
            'macd': [float(round(val, 2)) for val in macd],
            'signal': [float(round(val, 2)) for val in signal],
            'histogram': [float(round(val, 2)) for val in histogram],
            'current': {
                'macd': float(round(macd.iloc[-1], 2)),
                'signal': float(round(signal.iloc[-1], 2)),
                'histogram': float(round(histogram.iloc[-1], 2))
            }
        }
        
        context = {
            'all_stocks': get_sp500_tickers(),
            'selected_symbol': symbol,
            'selected_range': range,
            'stock_info': {
                'name': info.get('longName', symbol),
                'symbol': symbol,
                'price': float(round(hist['Close'].iloc[-1], 2))
            },
            'macd_data': macd_data,
            'macd_data_json': json.dumps(macd_data)
        }
        
    except Exception as e:
        context = {
            'error': f"Failed to calculate MACD for {symbol}: {str(e)}",
            'all_stocks': ['AAPL', 'MSFT', 'GOOG', 'AMZN', 'META', 'TSLA', 'NVDA', 'JPM', 'V', 'WMT'],
            'selected_symbol': symbol,
            'selected_range': range
        }
    
    return render(request, 'stockwebsite/macd.html', context)


import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from textblob import TextBlob
import yfinance as yf
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

def recommend_view(request):
    if request.method == 'GET':
        ticker = request.GET.get('ticker', 'AAPL').strip().upper()
        days_back = min(int(request.GET.get('days', 365)), 365)  # Limit to 1 year max
        
        try:
            # Get stock data and technical indicators
            stock_data = get_stock_data_with_indicators(ticker, days_back)
            if stock_data.empty:
                raise ValueError(f"No data available for {ticker}")
                
            if len(stock_data) < 30:  # Require minimum 30 data points
                raise ValueError(f"Insufficient data points for {ticker}")

            # Get news sentiment
            news_sentiment = get_news_sentiment(ticker)
            
            # Prepare features for ML model
            features = prepare_features(stock_data, news_sentiment)
            
            # Generate recommendation with confidence score
            recommendation = generate_recommendation(features)
            
            # Prepare historical data for chart
            chart_data = stock_data[['Close']].reset_index()
            chart_data['Date'] = chart_data['Date'].dt.strftime('%Y-%m-%d')
            
            context = {
                'all_stocks': get_sp500_tickers(),
                'selected_symbol': ticker,
                'recommendation': {
                    'decision': recommendation['decision'],
                    'confidence': f"{recommendation['confidence']:.1f}%",
                    'reason': recommendation.get('reason', 'Based on technical indicators and news sentiment')
                },
                'stock_info': {
                    'name': stock_data['Name'].iloc[-1],
                    'price': f"{stock_data['Close'].iloc[-1]:.2f}",
                    'change': f"{((stock_data['Close'].iloc[-1] - stock_data['Close'].iloc[-2]) / stock_data['Close'].iloc[-2] * 100):.2f}%",
                },
                'technical_indicators': {
                    'rsi': f"{stock_data['RSI'].iloc[-1]:.2f}",
                    'macd': f"{stock_data['MACD'].iloc[-1]:.4f}",
                    'signal': f"{stock_data['Signal'].iloc[-1]:.4f}",
                    'sma_20': f"{stock_data['SMA_20'].iloc[-1]:.2f}",
                },
                'news_sentiment': {
                    'score': f"{news_sentiment['average_sentiment']:.2f}",
                    'articles': news_sentiment['articles'][:3]  # Show top 3 articles
                },
                'chart_data': chart_data.to_dict('records'),
                'days_back': days_back
            }
            
            return render(request, 'stockwebsite/recommend.html', context)
            
        except ValueError as e:
            logger.error(f"ValueError in recommendation: {str(e)}")
            return render(request, 'stockwebsite/recommend.html', {
                'error': str(e),
                'all_stocks': get_sp500_tickers(),
                'selected_symbol': ticker
            })
        except Exception as e:
            logger.error(f"Unexpected error in recommendation: {str(e)}", exc_info=True)
            return render(request, 'stockwebsite/recommend.html', {
                'error': "An unexpected error occurred while generating the recommendation",
                'all_stocks': get_sp500_tickers(),
                'selected_symbol': ticker
            })

def get_stock_data_with_indicators(ticker, days_back):
    """Fetch stock data with technical indicators"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days_back)
    
    # Download data
    stock = yf.Ticker(ticker)
    data = stock.history(start=start_date, end=end_date)
    
    if data.empty:
        return pd.DataFrame()
    
    # Calculate indicators
    data['SMA_20'] = data['Close'].rolling(window=20).mean()
    data['RSI'] = calculate_rsi(data['Close'])
    data['MACD'], data['Signal'] = calculate_macd(data['Close'])
    data['Name'] = stock.info.get('shortName', ticker)
    
    return data.dropna()

def calculate_rsi(prices, window=14):
    """Calculate Relative Strength Index"""
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

def calculate_macd(prices, slow=26, fast=12, signal=9):
    """Calculate MACD and Signal line"""
    ema_fast = prices.ewm(span=fast, adjust=False).mean()
    ema_slow = prices.ewm(span=slow, adjust=False).mean()
    macd = ema_fast - ema_slow
    signal_line = macd.ewm(span=signal, adjust=False).mean()
    return macd, signal_line

def get_news_sentiment(ticker):
    """Analyze sentiment from stock news"""
    articles = get_stock_news(ticker)
    sentiments = []
    
    for article in articles:
        try:
            text = f"{article.get('title', '')} {article.get('description', '')}"
            analysis = TextBlob(text)
            sentiments.append(analysis.sentiment.polarity)
        except Exception as e:
            logger.warning(f"Error analyzing sentiment for article: {str(e)}")
            continue
    
    avg_sentiment = sum(sentiments)/len(sentiments) if sentiments else 0
    
    return {
        'average_sentiment': avg_sentiment,
        'articles': articles,
        'news_source': 'Yahoo Finance'
    }

def prepare_features(stock_data, news_sentiment):
    """Prepare features for ML model"""
    latest = stock_data.iloc[-1]
    
    return {
        'price': latest['Close'],
        'price_sma20_ratio': latest['Close'] / latest['SMA_20'],
        'rsi': latest['RSI'],
        'macd_diff': latest['MACD'] - latest['Signal'],
        'volume_change': stock_data['Volume'].pct_change()[-1],
        'news_sentiment': news_sentiment['average_sentiment']
    }

def generate_recommendation(features):
    """Generate recommendation using ML model"""
    # This is a simplified version - in production you would:
    # 1. Load a pre-trained model
    # 2. Use proper feature engineering
    # 3. Have a more sophisticated prediction system
    
    # Simple rules-based approach as fallback
    decision = "HOLD"
    confidence = 50
    reasons = []
    
    # RSI rules
    if features['rsi'] < 30:
        decision = "BUY"
        confidence = 80
        reasons.append("Oversold (RSI < 30)")
    elif features['rsi'] > 70:
        decision = "SELL"
        confidence = 80
        reasons.append("Overbought (RSI > 70)")
    
    # MACD rules
    if features['macd_diff'] > 0:
        if decision == "BUY":
            confidence += 5
            reasons.append("Bullish MACD crossover")
        else:
            decision = "BUY"
            confidence = 60
            reasons.append("Bullish MACD crossover")
    elif features['macd_diff'] < 0:
        if decision == "SELL":
            confidence += 5
            reasons.append("Bearish MACD crossover")
        else:
            decision = "SELL"
            confidence = 60
            reasons.append("Bearish MACD crossover")
    
    # News sentiment rules
    if features['news_sentiment'] > 0.2:
        if decision == "BUY":
            confidence += 5
            reasons.append("Positive news sentiment")
        else:
            confidence -= 5
    elif features['news_sentiment'] < -0.2:
        if decision == "SELL":
            confidence += 5
            reasons.append("Negative news sentiment")
        else:
            confidence -= 5
    
    # Cap confidence at 100
    confidence = min(confidence, 100)
    
    return {
        'decision': decision,
        'confidence': confidence,
        'reason': ", ".join(reasons) if reasons else "Neutral technical indicators"
    }





########################################################HOME#############################################################################################



from django.contrib.auth.decorators import login_required
from django.core.cache import cache
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

@login_required
def home_view(request):
    # Get market indices data
    indices = {
        'SP500': get_index_data('^GSPC', 'S&P 500'),
        'DOW': get_index_data('^DJI', 'Dow Jones'),
        'NASDAQ': get_index_data('^IXIC', 'NASDAQ'),
        'RUSSELL2000': get_index_data('^RUT', 'Russell 2000')
    }
    
    # Get trending stocks (from cache or API)
    trending_stocks = cache.get('trending_stocks')
    if not trending_stocks:
        trending_stocks = get_trending_stocks()
        cache.set('trending_stocks', trending_stocks, timeout=3600)  # Cache for 1 hour
    
    # Get market news
    market_news = get_market_news()[:3]
    
    # For logged-in users, get watchlist if available
    watchlist = []
    if hasattr(request.user, 'watchlist'):
        watchlist = request.user.watchlist.stocks.all()[:5]
    
    context = {
        'indices': indices,
        'trending_stocks': trending_stocks,
        'market_news': market_news,
        'watchlist': watchlist,
        'active_tab': 'home'
    }
    return render(request, "stockwebsite/home.html", context)

def get_index_data(symbol, name):
    """Helper function to get index data"""
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period='2d')
        if len(hist) < 2:
            current = prev = ticker.history(period='1d')['Close'].iloc[-1]
        else:
            current = hist['Close'].iloc[-1]
            prev = hist['Close'].iloc[-2]
        
        change = current - prev
        change_pct = (change / prev) * 100
        
        return {
            'name': name,
            'symbol': symbol,
            'price': round(current, 2),
            'change': round(change, 2),
            'change_pct': round(change_pct, 2)
        }
    except Exception as e:
        print(f"Error fetching index data for {symbol}: {str(e)}")
        return {
            'name': name,
            'symbol': symbol,
            'price': 0,
            'change': 0,
            'change_pct': 0
        }

def get_trending_stocks():
    """Get trending stocks based on volume and price movement"""
    sp500_tickers = get_sp500_tickers()[:20]  # Use first 20 for demo
    trending = []
    
    for symbol in sp500_tickers:
        try:
            stock = yf.Ticker(symbol)
            hist = stock.history(period='2d')
            if len(hist) < 2:
                continue
                
            current = hist['Close'].iloc[-1]
            prev = hist['Close'].iloc[-2]
            change_pct = ((current - prev) / prev) * 100
            volume = hist['Volume'].iloc[-1]
            
            # Simple trending algorithm - high volume and significant movement
            if volume > 5000000 and abs(change_pct) > 1:
                trending.append({
                    'symbol': symbol,
                    'name': stock.info.get('shortName', symbol),
                    'price': round(current, 2),
                    'change_pct': round(change_pct, 2),
                    'volume': volume
                })
        except:
            continue
    
    # Sort by absolute percentage change
    trending.sort(key=lambda x: abs(x['change_pct']), reverse=True)
    return trending[:5]  # Return top 5 trending stocks

def get_market_news():
    """Get general market news"""
    try:
        news = []
        ticker = yf.Ticker('^GSPC')  # Using SP500 for market news
        items = ticker.news[:5]  # Get top 5 news items
        
        for item in items:
            if 'content' in item:
                content = item['content']
                news.append({
                    'title': content.get('title', 'Market News'),
                    'description': content.get('summary', 'Latest market updates'),
                    'source': content.get('provider', {}).get('displayName', 'Source'),
                    'time': format_news_date(content.get('pubDate')),
                    'url': content.get('canonicalUrl', {}).get('url', '#'),
                    'thumbnail': content.get('thumbnail', {}).get('originalUrl', '')
                })
        return news
    except Exception as e:
        print(f"Error fetching market news: {str(e)}")
        return []

from django.http import JsonResponse

def update_market_data(request):
    """AJAX endpoint for updating market data"""
    if request.method == 'GET' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        indices = {
            'SP500': get_index_data('^GSPC', 'S&P 500'),
            'DOW': get_index_data('^DJI', 'Dow Jones'),
            'NASDAQ': get_index_data('^IXIC', 'NASDAQ'),
            'RUSSELL2000': get_index_data('^RUT', 'Russell 2000')
        }
        return JsonResponse({'indices': indices})
    return JsonResponse({'error': 'Invalid request'}, status=400)