import os
import matplotlib.pyplot as plt


def clear_screen():
    """Clear the terminal window."""
    os.system('cls' if os.name == 'nt' else 'clear')
# Function to sort the stock list (alphabetical)
def sortStocks(stock_list):
    """Sort the list of Stock objects alphabetically by symbol."""
    stock_list.sort(key=lambda s: s.symbol.upper())


# Function to sort the daily stock data (oldest to newest) for all stocks
def sortDailyData(stock_list):
    """Sort DataList for each stock by date (oldest first)."""
    for stock in stock_list:
        stock.DataList.sort(key=lambda d: d.date)


# Function to create stock chart
def display_stock_chart(stock_list, symbol):
    """
    Display a line chart of closing price vs. date for the given symbol.
    """
    # Find the requested stock
    target_stock = None
    for stock in stock_list:
        if stock.symbol.upper() == symbol.upper():
            target_stock = stock
            break

    if target_stock is None:
        print(f" Stock {symbol} not found.")
        input("Press Enter to Continue")
        return

    if not target_stock.DataList:
        print(f" No daily history for {target_stock.symbol}.")
        input("Press Enter to Continue")
        return

    # Make sure data is in date order
    target_stock.DataList.sort(key=lambda d: d.date)

    dates = [d.date for d in target_stock.DataList]
    prices = [d.close for d in target_stock.DataList]

    plt.figure()
    plt.plot(dates, prices, marker='o')
    plt.title(target_stock.name if target_stock.name else target_stock.symbol)
    plt.xlabel("Date")
    plt.ylabel("Price")
    plt.gcf().autofmt_xdate()
    plt.tight_layout()
    plt.show()