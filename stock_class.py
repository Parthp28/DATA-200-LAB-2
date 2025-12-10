"""
Stock Analysis Module - defines Stock and DailyData classes for portfolio tracking.
Enforces business rules through properties to prevent unauthorized modifications.
"""

from datetime import datetime


class Stock:
    """
    Represents a stock holding with symbol, name, shares, and historical data.
    Symbol and shares can't be modified directly - only through proper methods.
    """
    
    def __init__(self, symbol, name, shares):
        """Initialize stock with symbol, company name, and share count."""
        self._symbol = symbol
        self._name = name
        self._shares = shares
        self.DataList = []  # holds DailyData objects

    @property
    def symbol(self):
        return self._symbol
    
    @symbol.setter
    def symbol(self, symbol):
        # Stock symbols shouldn't change - that would be a different security
        raise RuntimeWarning("Can't Change Stock Symbol")
    
    @property
    def name(self):
        return self._name
    
    @name.setter
    def name(self, name):
        # Company names can change (rebranding, mergers, etc.)
        self._name = name
    
    @property
    def shares(self):
        return self._shares
    
    @shares.setter
    def shares(self, shares):
        # Force use of buy/sell methods for proper transaction tracking
        raise RuntimeWarning("Use buy() or sell() to change shares.")

    def buy(self, shares):
        """Add shares to holdings."""
        self._shares = self._shares + shares

    def sell(self, shares):
        """Remove shares from holdings."""
        self._shares = self._shares - shares
       
    def add_data(self, stock_data):
        """Append daily trading data to DataList."""
        self.DataList.append(stock_data)
    

class DailyData:
    """
    Stores one day's trading data: date, closing price, and volume.
    All fields can be modified if corrections are needed.
    """
    
    def __init__(self, date, close, volume):
        """Create daily record with date, closing price, and volume."""
        self._date = date
        self._close = close
        self._volume = volume

    @property
    def date(self):
        return self._date
    
    @date.setter
    def date(self, date):
        self._date = date

    @property
    def close(self):
        return self._close
    
    @close.setter
    def close(self, close):
        self._close = close
    
    @property
    def volume(self):
        return self._volume
    
    @volume.setter
    def volume(self, volume):
        self._volume = volume


# Unit Testing


def main():
    """
    Test all Stock and DailyData functionality.
    Checks object creation, property restrictions, and transactions.
    """
    error_count = 0
    error_list = []
    print("Unit Testing Starting")
    
    # Test Stock creation
    print("Testing Add Stock", end="")
    try:
        testStock = Stock("TEST", "Test Company", 100)
        print("Successful!")
    except:
        print("Adding Stock Failed!")
        error_count = error_count + 1
        error_list.append("Stock Constructor Error")
    
    # Symbol should be immutable
    print("Testing Change Symbol...", end="") 
    try:
        testStock.symbol = "NEWTEST"
        print("ERROR! Changing stock symbol should not be allowed.")
        error_count = error_count + 1
        error_list.append("Stock symbol change allowed. Stock symbol changes should not be allowed.")
    except:
        print("Successful! - Stock symbol change blocked")
    
    # Name should be mutable
    print("Test Change Name...", end="")
    try:
        testStock.name = "New Test Company"
        if testStock.name == "New Test Company":
            print("Successful!")
        else:
            print("ERROR! Name change unsuccessful.")
            error_count = error_count + 1
            error_list.append("Name Change Error")
    except:
        print("ERROR! Name change failed.")
        error_count = error_count + 1
        error_list.append("Name Change Failure")
    
    # Shares should only change via buy/sell
    print("Test Change Shares...", end="")
    try:
        testStock.shares = 200
        print("ERROR! Changing stock shares directly should not be allowed.")
        error_count = error_count + 1
        error_list.append("Stock shares change allowed. Change in shares should be done through buy() or sell().")
    except:
        print("Successful! - Stock shares change blocked")
    
    # Test buy increases shares
    print("Test Buy shares", end="")
    try:
        testStock.buy(50)
        if testStock.shares == 150:  # was 100, added 50
            print("Successful!")
        else:
            print("ERROR! Buy shares unsuccessful.")
            error_count = error_count + 1
            error_list.append("Buy Shares Failure!")
    except:
        print("ERROR! Buy shares failed.")
        error_count = error_count + 1
        error_list.append("Buy Shares Failure!")
    
    # Test sell decreases shares
    print("Test Sell shares", end="")
    try:
        testStock.sell(25)
        if testStock.shares == 125:  # was 150, removed 25
            print("Successful!")
        else:
            print("ERROR! Sell shares unsuccessful.")
            error_count = error_count + 1
            error_list.append("Sell Shares Failure!")
    except:
        print("ERROR! Sell shares failed.")
        error_count = error_count + 1
        error_list.append("Sell Shares Failure!")

    # Test daily data storage
    print("Creating daily stock data...", end="")
    daily_data_error = False
    try:
        dayData = DailyData(datetime.strptime("1/1/20", "%m/%d/%y"), float(14.50), float(100000))
        testStock.add_data(dayData)
        
        # Verify date, close, and volume stored correctly
        if testStock.DataList[0].date != datetime.strptime("1/1/20", "%m/%d/%y"):
            error_count = error_count + 1
            daily_data_error = True
            error_list.append("Add Daily Data - Problem with Date")
        if testStock.DataList[0].close != 14.50:
            error_count = error_count + 1
            daily_data_error = True
            error_list.append("Add Daily Data - Problem with Closing Price")
        if testStock.DataList[0].volume != 100000:
            error_count = error_count + 1
            daily_data_error = True
            error_list.append("Add Daily Data - Problem with Volume")  
    except:
        print("***ERROR! Add daily data failed.")
        error_count = error_count + 1
        error_list.append("Add daily data Failure!")
        daily_data_error = True
    
    if daily_data_error == True:
        print("ERROR! Creating daily data failed.")
    else:
        print("Successful!")
    
    # Print results
    if (error_count) == 0:
        print("Congratulations - All Tests Passed")
    else:
        print("Problem List - Please Fix ")
        for em in error_list:
            print(em)
    print("Goodbye")


# Run tests when executed directly
if __name__ == "__main__":
    main()