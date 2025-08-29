from django.urls import path
from . import views
from django.contrib.auth.views import LoginView, LogoutView
from django.conf import settings

urlpatterns = [
    path('signin_user/', views.signin_user, name='signin_user'),
    path('signup_user/', views.signup_user, name='signup_user'),
    # path('home/', views.home_view, name='home-alt'),
    path('home/', views.home_view, name='home'),
    path('logout/', views.custom_logout, name='logout'),
    path('stock_data/', views.stock_data_view, name='stock_data'),
    path('trend_analysis/', views.trend_analysis_view, name='trend_analysis'),
    path('recommend/', views.recommend_view, name='recommend'),
    path('summary/', views.summary_view, name='summary'),
    path('history/', views.history_view, name='history'),
    path('macd/', views.macd_view, name='macd'),
    # path('user_management/', views.user_management_view, name='user_management'),
    path('get-stock-news/', views.get_stock_news, name='get_stock_news'),
    path('user_management/', views.user_management, name='user_management'),
    path('user_management/add/', views.add_user, name='add_user'),
    path('user_management/get-details/', views.get_user_details, name='get_user_details'),
    path('delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
    path('toggle-status/<int:user_id>/', views.toggle_user_status, name='toggle_user_status'),
    path('update-user/<int:user_id>/', views.update_user, name='update_user'),
    path('update-market-data/', views.update_market_data, name='update_market_data'),
    # path('toggle-status/', views.toggle_user_status, name='toggle_user_status'),
]