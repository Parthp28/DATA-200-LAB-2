"""
Console-based Stock Manager 
Handles user interaction through menus for managing stocks and daily price data.
"""

from datetime import datetime
from stock_class import Stock, DailyData
from utilities import clear_screen, display_stock_chart
from os import path
import stock_data


def main_menu(stock_list):
    """Main menu loop - displays options and routes to appropriate functions."""
    option = ""
    while option != "0":
        clear_screen()
        print("Stock Analyzer ")
        print("1 - Manage Stocks (Add, Update, Delete, List)")
        print("2 - Add Daily Stock Data (Date, Price, Volume)")
        print("3 - Show Report")
        print("4 - Show Chart")
        print("5 - Manage Data (Save, Load, Retrieve)")
        print("0 - Exit Program")
        option = input("Enter Menu Option: ")
        
        # Validate input
        while option not in ["1","2","3","4","5","0"]:
            clear_screen()
            print("Invalid Option - Try again ")
            print("Stock Analyzer ")
            print("1 - Manage Stocks (Add, Update, Delete, List)")
            print("2 - Add Daily Stock Data (Date, Price, Volume)")
            print("3 - Show Report")
            print("4 - Show Chart")
            print("5 - Manage Data (Save, Load, Retrieve)")
            print("0 - Exit Program")
            option = input("Enter Menu Option: ")
        
        # Route to appropriate function
        if option == "1":
            manage_stocks(stock_list)
        elif option == "2":
            add_stock_data(stock_list)
        elif option == "3":
            display_report(stock_list)
        elif option == "4":
            display_chart(stock_list)
        elif option == "5":
            manage_data(stock_list)
        else:
            clear_screen()
            print("Goodbye")


def manage_stocks(stock_list):
    """Submenu for stock CRUD operations."""
    option = ""
    while option != "0":
        clear_screen()
        print(" Manage Stocks ")
        print("1 - Add Stock")
        print("2 - Update Shares")
        print("3 - Delete Stock")
        print("4 - List Stocks")
        print("0 - Exit Manage Stocks")
        option = input("Enter Menu Option: ")
        
        while option not in ["1","2","3","4","0"]:
            clear_screen()
            print(" Invalid Option - Try again ")
            print("1 - Add Stock")
            print("2 - Update Shares")
            print("3 - Delete Stock")
            print("4 - List Stocks")
            print("0 - Exit Manage Stocks")
            option = input("Enter Menu Option: ")
        
        if option == "1":
            add_stock(stock_list)
        elif option == "2":
            update_shares(stock_list)
        elif option == "3":
            delete_stock(stock_list)
        elif option == "4":
            list_stocks(stock_list)
        else:
            print("Returning to Main Menu")


def add_stock(stock_list):
    """Create and add new stock to portfolio."""
    option = ""
    while option != "0":
        clear_screen()
        print(" Add Stock ")
        symbol = input("Enter Ticker Symbol: ").upper()
        name = input("Enter Company Name: ")
        
        # Validate shares input
        try:
            shares = float(input("Enter Number of Shares: "))
        except ValueError:
            print("\n Invalid number of shares ")
            input("Press Enter to Continue")
            continue

        # Create and store new stock
        new_stock = Stock(symbol, name, shares)
        stock_list.append(new_stock)

        option = input(
            "Stock Added - Enter to Add Another Stock or 0 to Stop: "
        )


def update_shares(stock_list):
    """Menu for buying or selling shares."""
    option = ""
    while option != "0":
        clear_screen()
        print(" Update Shares ")
        print("1 - Buy Shares")
        print("2 - Sell Shares")
        print("0 - Exit Update Shares")
        option = input("Enter Menu Option: ")

        while option not in ["1", "2", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print(" Update Shares ")
            print("1 - Buy Shares")
            print("2 - Sell Shares")
            print("0 - Exit Update Shares")
            option = input("Enter Menu Option: ")

        if option == "1":
            buy_stock(stock_list)
        elif option == "2":
            sell_stock(stock_list)
        else:
            print("Returning to Manage Stocks...")
            input("Press Enter to Continue")


def buy_stock(stock_list):
    """Add shares to existing stock position."""
    clear_screen()
    print(" Buy Shares ")
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol, end=" ")
    print("]")

    symbol = input("Which stock do you want to buy?: ").upper()

    # Search for the stock
    target = None
    for stock in stock_list:
        if stock.symbol.upper() == symbol:
            target = stock
            break

    if target is None:
        print("\n Stock not found ")
        input("Press Enter to Continue")
        return

    # Get quantity and execute purchase
    try:
        qty = float(input("How many shares do you want to buy?: "))
    except ValueError:
        print("\n Invalid quantity ")
        input("Press Enter to Continue")
        return

    target.buy(qty)
    print("\nShares purchased. New share count:", target.shares)
    input("Press Enter to Continue")


def sell_stock(stock_list):
    """Remove shares from existing stock position."""
    clear_screen()
    print("Sell Shares ---")
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol, end=" ")
    print("]")

    symbol = input("Which stock do you want to sell?: ").upper()

    # Search for the stock
    target = None
    for stock in stock_list:
        if stock.symbol.upper() == symbol:
            target = stock
            break

    if target is None:
        print("\n Stock not found ")
        input("Press Enter to Continue")
        return

    # Get quantity and execute sale
    try:
        qty = float(input("How many shares do you want to sell?: "))
    except ValueError:
        print("\n Invalid quantity ")
        input("Press Enter to Continue")
        return

    try:
        target.sell(qty)
        print("\nShares sold. New share count:", target.shares)
    except Exception as e:
        print( e )
    input("Press Enter to Continue")


def delete_stock(stock_list):
    """Remove stock and all its historical data."""
    clear_screen()
    print(" Delete Stock ")
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol, end=" ")
    print("]")

    symbol = input("Which stock do you want to delete?: ").upper()

    # Find and remove stock
    for i, stock in enumerate(stock_list):
        if stock.symbol.upper() == symbol:
            del stock_list[i]
            print("\nStock deleted.")
            break
    else:
        print("\n Stock not found ")

    input("Press Enter to Continue")


def list_stocks(stock_list):
    """Display all tracked stocks in formatted table."""
    clear_screen()
    print(" Stock List ")
    print("SYMBOL     NAME                       SHARES")
    print("==============================================")
    for stock in stock_list:
        print(f"{stock.symbol:<10}{stock.name:<25}{stock.shares:>8.1f}")
    print()
    input("Press Enter to Continue ")


def add_stock_data(stock_list):
    """Manually add daily price/volume data for a stock."""
    clear_screen()
    print("Add Daily Stock Data ----")
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol, end=" ")
    print("]")

    symbol = input("Which stock do you want to use?: ").upper()

    # Find target stock
    target = None
    for stock in stock_list:
        if stock.symbol.upper() == symbol:
            target = stock
            break

    if target is None:
        print("\n Stock not found ")
        input("Press Enter to Continue")
        return

    # Get data entry instructions
    print(f"Ready to add data for:  {target.symbol}")
    print("Enter Data Separated by Commas - Do Not use Spaces")
    print("Enter a Blank Line to Quit")
    print("Enter Date,Price,Volume")
    print("Example: 8/28/20,47.85,10550")

    # Loop to enter multiple days of data
    while True:
        line = input("Enter Date,Price,Volume: ")
        if line.strip() == "":
            break

        # Parse CSV-style input
        parts = line.split(",")
        if len(parts) != 3:
            print("*** Invalid format. Try again. ***")
            continue

        try:
            date_val = datetime.strptime(parts[0].strip(), "%m/%d/%y")
            price_val = float(parts[1].strip())
            volume_val = float(parts[2].strip())
        except ValueError:
            print(" Invalid data. Try again. ")
            continue

        # Create and store daily data
        daily_data = DailyData(date_val, price_val, volume_val)
        target.add_data(daily_data)

    # Sort by date to maintain chronological order
    target.DataList.sort(key=lambda d: d.date)

    print("\nData entry complete.")
    input("Press Enter to Continue")


def display_report(stock_data):
    """Show complete report of all stocks with their historical data."""
    clear_screen()
    print(" Stock Report ")
    print()

    for stock in stock_data:
        print(f"Report for:  {stock.symbol} {stock.name}")
        print(f"Shares:  {stock.shares}")
        
        if not stock.DataList:
            print("*** No daily history.")
        else:
            print(" Date         Close      Volume")
            print("------        -----      -------")
            # Make sure data is chronological
            stock.DataList.sort(key=lambda d: d.date)
            for d in stock.DataList:
                print(
                    f"{d.date.strftime('%m/%d/%y'):12}"
                    f"{d.close:10.2f}"
                    f"{int(d.volume):10d}"
                )
        print("\n  Report Complete  \n")

    input("Press Enter to Continue")


def display_chart(stock_list):
    """Show price chart for selected stock."""
    clear_screen()
    print(" Show Chart ")
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol, end=" ")
    print("]")

    symbol = input("Which stock do you want to chart?: ").upper()
    display_stock_chart(stock_list, symbol)


def manage_data(stock_list):
    """Menu for data persistence and external data retrieval."""
    option = ""
    while option != "0":
        clear_screen()
        print(" Manage Data ")
        print("1 - Save Data to Database")
        print("2 - Load Data from Database")
        print("3 - Retrieve Data from Web")
        print("4 - Import from CSV File")
        print("0 - Exit Manage Data")
        option = input("Enter Menu Option: ")

        while option not in ["1", "2", "3", "4", "0"]:
            clear_screen()
            print(" Invalid Option - Try again ")
            print("Manage Data ---")
            print("1 - Save Data to Database")
            print("2 - Load Data from Database")
            print("3 - Retrieve Data from Web")
            print("4 - Import from CSV File")
            print("0 - Exit Manage Data")
            option = input("Enter Menu Option: ")

        if option == "1":
            stock_data.save_stock_data(stock_list)
            print("\n Data Saved to Database ")
            input("Press Enter to Continue")
        elif option == "2":
            stock_data.load_stock_data(stock_list)
            print("\n Data Loaded from Database ")
            input("Press Enter to Continue")
        elif option == "3":
            retrieve_from_web(stock_list)
        elif option == "4":
            import_csv(stock_list)
        else:
            print("Returning to Main Menu...")
            input("Press Enter to Continue")


def retrieve_from_web(stock_list):
    """Fetch historical data from Yahoo Finance for all stocks."""
    clear_screen()
    print(" Retrieving Stock Data from Yahoo! Finance ")
    print(" This will retrieve data from all stocks in your stock list. ")
    start = input("Enter starting date: (MM/DD/YY): ")
    end = input("Enter ending date: (MM/DD/YY): ")

    try:
        records = stock_data.retrieve_stock_web(start, end, stock_list)
    except RuntimeWarning as e:
        print("\n***", e, "***")
        input("Press Enter to Continue")
        return
    except Exception:
        print("\n Error retrieving data from web ")
        input("Press Enter to Continue")
        return

    print(f"\nRecords Retrieved: {records}")
    input("Press Enter to Continue")


def import_csv(stock_list):
    """Import Yahoo Finance CSV file for a specific stock."""
    clear_screen()
    print("Import Stock Data from CSV File ")
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol, end=" ")
    print("]")

    symbol = input("Enter the symbol you want to import for: ").upper()
    filename = input("Enter CSV filename (full path): ")

    try:
        stock_data.import_stock_web_csv(stock_list, symbol, filename)
        print("\nImport Complete.")
    except FileNotFoundError:
        print("\n File not found ")
    except Exception as e:
        print("\n Error importing CSV:", e)

    input("Press Enter to Continue")


def main():
    """Initialize program - create database if needed and start main menu."""
    # Check for database file, create if doesn't exist
    if path.exists("stocks.db") == False:
        stock_data.create_database()
    stock_list = []
    main_menu(stock_list)


# Run program when executed directly
if __name__ == "__main__":
    main()