# app.py

from flask import Flask, render_template, request, jsonify
from stock_data import STOCK_PRICES
from portfolio_manager import calculate_investment, save_to_portfolio, get_portfolio_history

app = Flask(__name__)

@app.route("/")
def index():
    """
    Renders the homepage/dashboard of the Stock Portfolio Tracker.
    """
    return render_template("index.html")

@app.route("/api/stocks", methods=["GET"])
def get_stocks():
    """
    API endpoint that returns the list of supported stocks and their prices.
    This allows the frontend to show supported assets dynamically.
    """
    return jsonify({
        "status": "success",
        "stocks": STOCK_PRICES
    })

@app.route("/api/calculate", methods=["POST"])
def calculate():
    """
    API endpoint to handle the investment calculation.
    Expects JSON request with 'symbol' and 'quantity'.
    Validates input, performs calculation, saves to files, and returns the result.
    """
    data = request.get_json() or {}
    symbol = data.get("symbol")
    quantity = data.get("quantity")

    try:
        # Calculate investment metrics using the portfolio manager
        result = calculate_investment(symbol, quantity)
        
        # Save calculation to portfolio.txt and portfolio.csv
        save_to_portfolio(
            symbol=result["symbol"],
            price=result["price"],
            quantity=result["quantity"],
            total_value=result["total_value"]
        )
        
        return jsonify({
            "status": "success",
            "message": "Calculation successful and saved to files.",
            "data": result
        })
    except ValueError as ve:
        # Handle validation errors gracefully and report to client
        return jsonify({
            "status": "error",
            "message": str(ve)
        }), 400
    except Exception as e:
        # Handle unexpected server errors
        return jsonify({
            "status": "error",
            "message": f"An unexpected error occurred: {str(e)}"
        }), 500

@app.route("/api/history", methods=["GET"])
def get_history():
    """
    API endpoint that returns the portfolio calculation history parsed from the CSV file.
    """
    try:
        history = get_portfolio_history()
        return jsonify({
            "status": "success",
            "history": history
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Could not retrieve portfolio history: {str(e)}"
        }), 500

if __name__ == "__main__":
    # Start the Flask development server on localhost:5000 with hot reloading enabled
    app.run(host="127.0.0.1", port=5000, debug=True)
