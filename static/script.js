// static/script.js

document.addEventListener("DOMContentLoaded", () => {
    // DOM Elements
    const stocksList = document.getElementById("stocks-list");
    const calcForm = document.getElementById("calculator-form");
    const stockSymbolInput = document.getElementById("stock-symbol");
    const stockQtyInput = document.getElementById("stock-quantity");
    const submitBtn = document.getElementById("submit-btn");
    
    const resultPlaceholder = document.getElementById("result-placeholder");
    const resultDisplay = document.getElementById("result-display");
    const resSymbol = document.getElementById("res-symbol");
    const resPrice = document.getElementById("res-price");
    const resQty = document.getElementById("res-qty");
    const resTotal = document.getElementById("res-total");
    
    const historyRows = document.getElementById("history-rows");
    const refreshHistoryBtn = document.getElementById("refresh-history-btn");
    const toastContainer = document.getElementById("toast-container");

    // Initialize Page Data
    fetchSupportedStocks();
    fetchHistory();
    
    // Refresh History Action
    refreshHistoryBtn.addEventListener("click", () => {
        // Add rotation animation to the icon
        const icon = refreshHistoryBtn.querySelector("i");
        icon.classList.add("spinning");
        
        fetchHistory().finally(() => {
            setTimeout(() => {
                icon.classList.remove("spinning");
            }, 600);
        });
    });

    // Handle Form Submission
    calcForm.addEventListener("submit", (e) => {
        e.preventDefault();
        
        const symbol = stockSymbolInput.value.trim();
        const quantity = stockQtyInput.value.trim();
        
        if (!symbol || !quantity) {
            showToast("Please fill in all fields.", "error");
            return;
        }

        // Set Loading State
        setLoading(true);

        fetch("/api/calculate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ symbol, quantity })
        })
        .then(response => response.json().then(data => ({ status: response.status, body: data })))
        .then(({ status, body }) => {
            if (status === 200 && body.status === "success") {
                // Success path
                showToast(body.message, "success");
                renderCalculationResult(body.data);
                fetchHistory(); // Refresh history log
                stockQtyInput.value = ""; // Clear quantity, keep ticker for convenience
            } else {
                // Error path
                showToast(body.message || "An error occurred during calculation.", "error");
            }
        })
        .catch(error => {
            console.error("Calculation error:", error);
            showToast("Failed to connect to the server. Please try again.", "error");
        })
        .finally(() => {
            setLoading(false);
        });
    });

    // Helper functions

    /**
     * Fetches supported stocks and prices from the Flask API
     */
    function fetchSupportedStocks() {
        fetch("/api/stocks")
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    renderStocksList(data.stocks);
                } else {
                    showToast("Failed to load supported stocks.", "error");
                }
            })
            .catch(err => {
                console.error("Error fetching stocks:", err);
                stocksList.innerHTML = `<p class="table-empty">Error loading stocks.</p>`;
            });
    }

    /**
     * Renders stocks list in the sidebar
     */
    function renderStocksList(stocks) {
        stocksList.innerHTML = "";
        
        Object.entries(stocks).forEach(([ticker, price]) => {
            const card = document.createElement("div");
            card.className = "stock-card";
            card.innerHTML = `
                <div class="stock-card-left">
                    <span class="stock-ticker">${ticker}</span>
                    <span class="stock-label">Stock Asset</span>
                </div>
                <span class="stock-price">${price.toFixed(2)}</span>
            `;
            
            // Auto fill inputs on click
            card.addEventListener("click", () => {
                stockSymbolInput.value = ticker;
                stockQtyInput.focus();
                
                // Add click effect
                card.style.transform = "scale(0.96)";
                setTimeout(() => {
                    card.style.transform = "";
                }, 100);
            });
            
            stocksList.appendChild(card);
        });
        
        // Re-bind Lucide icons if any were in stock-cards (currently none, but good practice)
        lucide.createIcons();
    }

    /**
     * Fetches calculations history from the backend
     */
    function fetchHistory() {
        return fetch("/api/history")
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    renderHistory(data.history);
                }
            })
            .catch(err => {
                console.error("Error fetching history:", err);
            });
    }

    /**
     * Renders calculations history table
     */
    function renderHistory(history) {
        if (!history || history.length === 0) {
            historyRows.innerHTML = `
                <tr>
                    <td colspan="5" class="table-empty">
                        No calculations logged yet. Make your first estimation!
                    </td>
                </tr>
            `;
            return;
        }

        historyRows.innerHTML = history.map(item => `
            <tr>
                <td class="td-time">${item.time}</td>
                <td class="td-ticker">${item.symbol}</td>
                <td class="td-val">${item.price.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>
                <td class="td-val">${item.quantity.toLocaleString()}</td>
                <td class="td-total">${item.total_value.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>
            </tr>
        `).join("");
    }

    /**
     * Displays calculation details in result panel
     */
    function renderCalculationResult(data) {
        resultPlaceholder.classList.remove("active");
        resultDisplay.classList.add("active");

        resSymbol.textContent = data.symbol;
        resPrice.textContent = `${data.price.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
        resQty.textContent = data.quantity.toLocaleString();
        
        // Smoothly animate total text reveal
        resTotal.textContent = `${data.total_value.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
    }

    /**
     * Toggles form loading state
     */
    function setLoading(isLoading) {
        if (isLoading) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = `
                <span>Calculating Valuation...</span>
                <i data-lucide="loader-2" class="btn-icon spinning"></i>
            `;
        } else {
            submitBtn.disabled = false;
            submitBtn.innerHTML = `
                <span>Calculate Valuation</span>
                <i data-lucide="sparkles" class="btn-icon"></i>
            `;
        }
        lucide.createIcons();
    }

    /**
     * Spawns a floating notification toast
     */
    function showToast(message, type = "success") {
        const toast = document.createElement("div");
        toast.className = `toast ${type}`;
        
        const icon = type === "success" ? "check-circle" : "alert-circle";
        
        toast.innerHTML = `
            <i data-lucide="${icon}" class="toast-icon"></i>
            <span>${message}</span>
        `;
        
        toastContainer.appendChild(toast);
        lucide.createIcons();

        // Slide away and destroy after 4 seconds
        setTimeout(() => {
            toast.style.animation = "toast-slide-in 0.3s cubic-bezier(0.16, 1, 0.3, 1) reverse forwards";
            setTimeout(() => {
                toast.remove();
            }, 300);
        }, 4000);
    }
});

// Extra CSS styles for loading spinner
const style = document.createElement('style');
style.textContent = `
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    .spinning {
        animation: spin 1s linear infinite !important;
    }
`;
document.head.appendChild(style);
