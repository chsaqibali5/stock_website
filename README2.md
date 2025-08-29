# StockInsights - Comprehensive Stock Market Analysis Platform

![StockInsights Screenshot](screenshot.png)

## Table of Contents
- [Project Overview](#project-overview)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Installation Guide](#installation-guide)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Usage Guide](#usage-guide)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)
- [Support](#support)

## Project Overview

StockInsights is a Django-based web application that provides comprehensive stock market analysis tools using real-time stock data from Yahoo Finance. The platform offers intuitive visualizations and technical indicators for better investment decision-making.

## Key Features

### 1. Dashboard Interface
- Clean, modern UI with customizable widgets
- Market overview with major indices performance
- Personalized welcome section with quick actions
- Overview of market indices and trending stocks

### 2. Stock Data Analysis
- Real-time stock and cryptocurrency data via yfinance
- Detailed historical price charts with volume analysis
- Interactive charts with configurable time periods
- Performance metrics (1M, YTD, 1Y returns)
- Company financial summaries

### 3. Advanced Analysis Tools
- **Trend Analysis**: Moving averages (50-day and 200-day)
- **Technical Indicators**: 
  - MACD (Moving Average Convergence Divergence)
  - RSI (Relative Strength Index)
  - Volatility measurements
- Customizable time ranges (1M, 6M, 1Y, 5Y, Max)

### 4. User Management
- Secure authentication system
- User profile customization
- Password reset functionality

## Technology Stack

### Frontend
- HTML5, CSS3, JavaScript
- Bootstrap 5 for responsive design
- Chart.js for interactive data visualization
- Font Awesome for icons

### Backend
- Django 4.x (Python web framework)
- yfinance (Yahoo Finance data access)
- Pandas for data analysis
- NumPy for numerical calculations

### Database
- SQLite (default Django database)

## Installation Guide

### Prerequisites
- Python 3.9+
- pip

### Setup Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/StockInsights.git
   cd StockInsights
   ```

2. Create and activate virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate  # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Apply migrations:
   ```bash
   python manage.py migrate
   ```

5. Create superuser:
   ```bash
   python manage.py createsuperuser
   ```

6. Run development server:
   ```bash
   python manage.py runserver
   ```

7. Access the application at: `http://localhost:8000`

## Project Structure

```
stockinsights/
├── stockwebsite/              # Main Django app
│   ├── templates/             # HTML templates
│   │   ├── summary.html       # Stock summary page
│   │   ├── trend_analysis.html # Trend analysis page
│   │   └── ...                # Other templates
│   ├── views.py               # Application views
│   ├── urls.py                # URL routing
│   └── ...
├── db.sqlite3                 # Database file
├── manage.py                  # Django management script
└── requirements.txt           # Python dependencies
```

## Configuration

### Environment Variables (optional)
Create a `.env` file for additional configuration:

```
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1
```

Note: The application works out-of-the-box with SQLite and doesn't require Yahoo Finance API keys as it uses the yfinance Python package.

## Usage Guide

1. **Access the application**: Visit `http://localhost:8000` after starting the server
2. **Explore stocks**: Use the search functionality to find stocks
3. **View analysis**: Check different tabs for trend analysis and technical indicators
4. **Admin panel**: Access `/admin` with superuser credentials for user management

## Troubleshooting

### Common Issues

1. **Data Loading Issues**
   - Check your internet connection (yfinance requires web access)
   - Verify Yahoo Finance service is available
   - Try again later if getting rate-limited

2. **Database Issues**
   - If db.sqlite3 becomes corrupted:
     ```bash
     rm db.sqlite3
     python manage.py migrate
     python manage.py createsuperuser
     ```

3. **Package Conflicts**
   - Recreate virtual environment if facing dependency issues:
     ```bash
     deactivate
     rm -rf venv/
     python -m venv venv
     source venv/bin/activate
     pip install -r requirements.txt
     ```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m 'Add some feature'`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

## License

StockInsights is released under the [MIT License](LICENSE).

## Support

For support or questions, please open an issue on GitHub.
