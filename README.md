## Task Compliance

This project was developed as part of an internship assignment to create a Stock Portfolio Tracker.

## Original Task Requirements

* Accept stock symbol input from the user.
* Accept quantity/shares input.
* Use hardcoded stock prices.
* Calculate total investment value.
* Display the result to the user.

## Implemented Solution

The project successfully fulfills all required objectives by:

* Using a predefined stock price dictionary in the backend.
* Accepting stock symbols and share quantities through a web interface.
* Calculating total investment value dynamically using Flask APIs.
* Displaying results instantly without page refresh.

## Additional Enhancements

Beyond the original requirements, the project includes:

* Modern Glassmorphic UI
* Calculation History Dashboard
* CSV and TXT Data Logging
* Interactive Market Cards
* Form Validation and Error Handling
* Responsive Design
* Real-Time User Feedback with Toast Notifications

# Stock Portfolio Tracker

A Python-based web application that allows users to calculate, log, and track stock investments in real time.

Built with a Python Flask backend and a responsive HTML/CSS/JavaScript frontend.
---

## Features

- **Dynamic Valuation Calculator**: Enter a supported stock symbol and number of shares to instantly calculate the total investment value without reloading the page.
- **Visual Market Cards**: Display of supported assets with current prices. Click on any market card to auto-fill the form ticker field.
- **Double File Log Persistence**: Logs every estimation to:
  - `portfolio.txt`: A clean, human-readable text log format.
  - `portfolio.csv`: A structured database log format.
- **History Dashboard**: Retrieves estimation records from the CSV file and displays recent history in a modern responsive table inside the UI.
- **Interactive UI Feedback**: Includes loading spinner indicators, dynamic HSL glow styling, and animated floating success/error toast notifications.

---

## Tech Stack

- **Backend**: Python Flask
- **Frontend**: HTML5, Vanilla CSS3 (Custom Variables, backdrop blur, custom keyframe animations), Modern JavaScript (Fetch API, DOM manipulation)
- **Icons**: Lucide Icons
- **Typography**: Google Fonts (Outfit, Inter)

---

## Project Structure

```text
Stock-Portfolio-Tracker/
│
├── app.py                  # Main Flask application (Routes, API endpoints)
├── stock_data.py           # Hardcoded stock prices dictionary
├── portfolio_manager.py    # Backend business logic & file logs handler
│
├── templates/
│   └── index.html          # Web application dashboard layout
│
├── static/
│   ├── style.css           # Custom glassmorphic styles and animations
│   └── script.js           # Client-side API calls & DOM renderer
│
├── portfolio.txt           # Text-based history log file
├── portfolio.csv           # CSV-structured history database
├── requirements.txt        # Backend dependencies
└── README.md               # Documentation
```

---

## Installation & Setup

Follow these steps to run the Stock Portfolio Tracker locally on your computer:

### 1. Prerequisites
Ensure you have **Python 3.8+** installed. You can check your version with:
```bash
python --version
```

# 2. Create and Activate a Virtual Environment
It is highly recommended to use a virtual environment to manage dependencies.

*   **On Windows (PowerShell/CMD):**
    ```powershell
    python -m venv venv
    venv\Scripts\activate
    ```
*   **On macOS/Linux:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

# 3. Install Dependencies
Install Flask using the project's requirements file:
```bash
pip install -r requirements.txt
```

## 4. Run the Application
Start the Flask local development server:
```bash
python app.py
```
By default, the server will launch on `http://127.0.0.1:5000` with debug mode enabled.

---

## How to Test the Features

1.  **Open the Web Interface**: 
    Open your favorite browser and navigate to `http://127.0.0.1:5000`. You will be welcomed by a glowing glassmorphic dark interface.
2.  **View Supported Stocks**:
    In the left panel under "Supported Markets", you will see active cards for `AAPL`, `TSLA`, `GOOGL`, and `MSFT` with their prices.
3.  **Auto-fill Ticker**:
    Click on any of the supported market cards. The ticker input box will automatically fill with the clicked stock symbol (e.g., `TSLA`) and automatically focus the shares field.
4.  **Perform a Calculation**:
    - Enter `10` in the "Quantity of Shares" field.
    - Click **Calculate Valuation**.
    - You will see a success toast notification pop up in the top right.
    - The "Calculation Details" panel will dynamically show the breakdown: Symbol, price, quantity, and a large total valuation of `$2,500.00`.
5.  **Verify File Logs**:
    - Open `portfolio.txt` in your text editor. You should see a log line similar to:
      `[2026-06-14 12:45:00] Symbol: TSLA | Price: $250.00 | Quantity: 10.0 | Total Investment: $2,500.00`
    - Open `portfolio.csv` in your spreadsheet editor or text editor. A row with the corresponding fields will be appended.
6.  **Verify History Refresh**:
    - Scroll down to the "Recent Estimations History" section. The new calculation will instantly be prepended to the table list.
    - Click the reload icon in the top right of the table panel to manually trigger a history synchronization.
7.  **Test Error Validation**:
    - Try entering an invalid stock symbol (e.g., `AMZN`) and click Calculate. An error toast will notification warning you that the ticker is not supported.
    - Try entering a quantity of `0` or a negative number. An error toast will indicate that shares must be greater than zero.
