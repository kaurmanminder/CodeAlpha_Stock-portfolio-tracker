# portfolio_manager.py

import os
import csv
from datetime import datetime
from stock_data import STOCK_PRICES

# Define file paths for storing portfolio data
TXT_FILE_PATH = "portfolio.txt"
CSV_FILE_PATH = "portfolio.csv"

def calculate_investment(symbol, quantity):
    """
    Validates inputs and calculates the total investment value.
    Returns a dictionary containing the calculation results.
    """
    # Clean and uppercase the stock symbol
    symbol = symbol.strip().upper()

    # Validate that the symbol is not empty
    if not symbol:
        raise ValueError("Stock symbol cannot be empty.")

    # Validate if the symbol exists in our database
    if symbol not in STOCK_PRICES:
        raise ValueError(f"Stock symbol '{symbol}' is not supported. Supported symbols: {', '.join(STOCK_PRICES.keys())}")

    # Validate the quantity
    try:
        qty = float(quantity)
    except ValueError:
        raise ValueError("Quantity must be a valid number.")

    if qty <= 0:
        raise ValueError("Quantity must be greater than zero.")

    # Get the stock price from our database
    price = STOCK_PRICES[symbol]
    
    # Calculate the total investment value
    total_value = price * qty

    return {
        "symbol": symbol,
        "price": price,
        "quantity": qty,
        "total_value": total_value
    }

def save_to_portfolio(symbol, price, quantity, total_value):
    """
    Saves the investment calculation details into both portfolio.txt and portfolio.csv files.
    Includes the date and time of the calculation.
    """
    # Get the current date and time formatted nicely
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 1. Save to portfolio.txt (Human-readable log format)
    log_line = f"[{current_time}] Symbol: {symbol} | Price: {price:,.2f} | Quantity: {quantity} | Total Investment: {total_value:,.2f}\n"
    try:
        with open(TXT_FILE_PATH, mode="a", encoding="utf-8") as txt_file:
            txt_file.write(log_line)
    except Exception as e:
        # Log error to console, but don't crash the entire app if file write fails
        print(f"Error saving to {TXT_FILE_PATH}: {e}")

    # 2. Save to portfolio.csv (Structured format for data parsing)
    csv_headers = ["Date_Time", "Stock_Symbol", "Stock_Price", "Quantity", "Total_Investment"]
    file_exists = os.path.exists(CSV_FILE_PATH) and os.path.getsize(CSV_FILE_PATH) > 0

    try:
        with open(CSV_FILE_PATH, mode="a", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            # Write headers if the file is new or empty
            if not file_exists:
                writer.writerow(csv_headers)
            # Write calculation details
            writer.writerow([current_time, symbol, price, quantity, total_value])
    except Exception as e:
        print(f"Error saving to {CSV_FILE_PATH}: {e}")

def get_portfolio_history():
    """
    Reads the portfolio.csv file and returns a list of dictionaries
    representing the history of calculations.
    """
    history = []
    if not os.path.exists(CSV_FILE_PATH) or os.path.getsize(CSV_FILE_PATH) == 0:
        return history

    try:
        with open(CSV_FILE_PATH, mode="r", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            for row in reader:
                # Convert numeric fields back to float for proper representation if needed
                history.append({
                    "time": row.get("Date_Time"),
                    "symbol": row.get("Stock_Symbol"),
                    "price": float(row.get("Stock_Price", 0)),
                    "quantity": float(row.get("Quantity", 0)),
                    "total_value": float(row.get("Total_Investment", 0))
                })
    except Exception as e:
        print(f"Error reading history from {CSV_FILE_PATH}: {e}")
        
    # Return history in reverse order (most recent calculations first)
    return list(reversed(history))
