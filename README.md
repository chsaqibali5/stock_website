````markdown
# Stock Insights Dashboard

This project is a **Stock Insights Dashboard**, built using **Django**, which allows users to analyze, view, and interact with stock data. The dashboard provides various features such as:

- **Stock Data**: View current and historical stock prices.
- **Trend Analysis**: Analyze stock trends and moving averages.
- **Stock Recommendation**: View stock recommendations based on technical indicators.
- **Stock Summary**: Get detailed stock information, including market metrics, financials, and historical performance.
- **MACD Analysis**: View MACD and its associated signal line.
- **User Management**: Admin functionality to manage users.

## Table of Contents

- [Project Setup](#project-setup)
- [Technologies Used](#technologies-used)
- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [Folder Structure](#folder-structure)
- [Contributing](#contributing)
- [License](#license)

## Project Setup

1. **Clone the repository** to your local machine:
   ```bash
   git clone https://github.com/your-username/stock-insights-dashboard.git
   cd stock-insights-dashboard
````

2. **Create a virtual environment**:

   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:

   * On Windows:

     ```bash
     venv\Scripts\activate
     ```
   * On MacOS/Linux:

     ```bash
     source venv/bin/activate
     ```

4. **Install the required dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

5. **Set up the database**:

   ```bash
   python manage.py migrate
   ```

6. **Create a superuser** (for admin access):

   ```bash
   python manage.py createsuperuser
   ```

7. **Run the development server**:

   ```bash
   python manage.py runserver
   ```

8. Visit `http://127.0.0.1:8000` in your browser to access the dashboard.

## Technologies Used

* **Django**: The web framework used to build the dashboard.
* **Bootstrap 5**: Used for responsive design and layout.
* **Chart.js**: Used to display stock data in various charts.
* **yFinance**: To fetch real-time stock data.
* **SQLite**: Default database for development, can be swapped with PostgreSQL or MySQL.

## Features

### Stock Data

* Users can select stock symbols (e.g., **AAPL**, **MSFT**, **GOOG**) and view their historical price data, including price trends and other statistics.
* **Stock Charts**: Line charts to visualize stock prices over different periods (1 Month, 6 Months, 1 Year).

### Trend Analysis

* View trend analysis data, including **Moving Averages** (MA50, MA200) and historical stock performance.
* **Time Period Selection**: Users can analyze stocks for different periods such as **1 month**, **6 months**, **1 year**, and **5 years**.

### Stock Recommendation

* The system recommends whether to **BUY** or **SELL** a stock based on various indicators like **RSI** and **MACD**.

### Stock Summary

* Provides a detailed stock profile, including:

  * **Market Data**: Current price, market cap, P/E ratio, etc.
  * **Financials**: Income statement, balance sheet, and cash flow.
  * **Analyst Recommendations**: Summary of buy/sell ratings and target price.
  * **Dividend History**: Shows recent dividend payouts.
  * **Stock Splits**: Shows any historical stock splits.

### MACD Analysis

* Displays **MACD** (Moving Average Convergence Divergence) data and signals for stock symbols.
* Visual representation of MACD values with real-time updates.

### User Management (Admin Only)

* **CRUD Operations**: Admin users can add, update, delete, and toggle the status (active/suspended) of users.
* **Custom User Model**: The project uses a custom user model with fields such as `email`, `phone_number`, and `status`.

### Authentication

* Users can **Sign Up** and **Sign In** to access personalized data and features.
* **Login** and **Logout** functionality for managing user sessions.

## Installation

1. **Clone the repository**:

   ```bash
   git clone https://github.com/your-username/stock-insights-dashboard.git
   ```

2. **Set up your virtual environment**:

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

4. **Migrate database**:

   ```bash
   python manage.py migrate
   ```

5. **Create a superuser** to access the admin panel:

   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**:

   ```bash
   python manage.py runserver
   ```

7. Open `http://127.0.0.1:8000` in your browser to view the dashboard.

## Usage

* **User Management**: Accessed via `/user_management` for managing users.
* **Stock Data**: View stock data by selecting a symbol at `/stock_data`.
* **Trend Analysis**: View trend analysis at `/trend_analysis`.
* **Recommendations**: Get stock recommendations at `/recommend`.
* **MACD Analysis**: View MACD charts at `/macd`.
* **History**: View historical stock data at `/history`.

## Folder Structure

```bash
.
├── stockwebsite/
│   ├── templates/
│   │   ├── stockwebsite/
│   │   │   ├── base_header.html        # Base template for header
│   │   │   ├── header.html             # Main header for the dashboard
│   │   │   ├── home.html               # Home page
│   │   │   ├── stock_data.html         # Stock data page
│   │   │   ├── trend_analysis.html     # Trend analysis page
│   │   │   ├── recommend.html          # Stock recommendation page
│   │   │   ├── summary.html            # Stock summary page
│   │   │   ├── history.html            # History of stock page
│   │   │   ├── macd.html               # MACD analysis page
│   │   │   └── user_management.html    # User management page
│   ├── forms.py                        # Forms for user authentication and management
│   ├── models.py                       # Custom user model and other database models
│   ├── urls.py                         # URL routing for views
│   ├── views.py                        # Views for handling the user requests
├── manage.py
└── requirements.txt                    # List of Python dependencies
```

## Contributing

If you would like to contribute to this project, please fork the repository and submit a pull request with your proposed changes.

### Steps for contributing:

1. Fork the repository.
2. Create a new branch (`git checkout -b feature-branch`).
3. Make your changes.
4. Commit your changes (`git commit -am 'Add feature'`).
5. Push to your fork (`git push origin feature-branch`).
6. Open a pull request to merge your changes.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

Feel free to reach out with any questions or feedback. Happy coding!
