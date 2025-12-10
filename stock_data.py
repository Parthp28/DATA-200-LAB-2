"""
Module for managing stock data - handles database operations and web scraping.
This was the trickiest part of the project honestly. The web scraping took forever to debug.
"""

import sqlite3
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import re
import pandas as pd
import os
import csv
import time
from datetime import datetime
from utilities import clear_screen
from utilities import sortDailyData
from stock_class import Stock, DailyData
import time


def create_database():
    """Create SQLite database with stocks and dailyData tables."""
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    cur = conn.cursor()
    
    # stocks table - one row per stock
    createStockTableCmd = """CREATE TABLE IF NOT EXISTS stocks (
                            symbol TEXT NOT NULL PRIMARY KEY,
                            name TEXT,
                            shares REAL
                        );"""
    
    # dailyData table - multiple rows per stock (one per day)
    createDailyDataTableCmd = """CREATE TABLE IF NOT EXISTS dailyData (
                                symbol TEXT NOT NULL,
                                date TEXT NOT NULL,
                                price REAL NOT NULL,
                                volume REAL NOT NULL,
                                PRIMARY KEY (symbol, date)
                        );"""   
    
    cur.execute(createStockTableCmd)
    cur.execute(createDailyDataTableCmd)


def save_stock_data(stock_list):
    """Save all stocks and their daily data to database."""
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    cur = conn.cursor()
    
    insertStockCmd = """INSERT INTO stocks
                            (symbol, name, shares)
                            VALUES
                            (?, ?, ?); """
    
    insertDailyDataCmd = """INSERT INTO dailyData
                                    (symbol, date, price, volume)
                                    VALUES
                                    (?, ?, ?, ?);"""
    
    # save each stock
    for stock in stock_list:
        insertValues = (stock.symbol, stock.name, stock.shares)
        try:
            cur.execute(insertStockCmd, insertValues)
            cur.execute("COMMIT;")
        except:
            pass  # stock already exists probably
        
        # save all daily data for this stock
        for daily_data in stock.DataList: 
            insertValues = (stock.symbol, daily_data.date.strftime("%m/%d/%y"), 
                          daily_data.close, daily_data.volume)
            try:
                cur.execute(insertDailyDataCmd, insertValues)
                cur.execute("COMMIT;")
            except:
                pass  # duplicate date maybe

    
def load_stock_data(stock_list):
    """Load stocks and daily data from database into stock_list."""
    stock_list.clear()
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    stockCur = conn.cursor()
    
    # get all stocks first
    stockSelectCmd = """SELECT symbol, name, shares
                    FROM stocks; """
    stockCur.execute(stockSelectCmd)
    stockRows = stockCur.fetchall()
    
    for row in stockRows:
        new_stock = Stock(row[0], row[1], row[2])
        
        # then get daily data for each stock
        dailyDataCur = conn.cursor()
        dailyDataCmd = """SELECT date, price, volume
                        FROM dailyData
                        WHERE symbol=?; """
        selectValue = (new_stock.symbol)
        dailyDataCur.execute(dailyDataCmd, (selectValue,))
        dailyDataRows = dailyDataCur.fetchall()
        
        for dailyRow in dailyDataRows:
            daily_data = DailyData(datetime.strptime(dailyRow[0], "%m/%d/%y"),
                                  float(dailyRow[1]), 
                                  float(dailyRow[2]))
            new_stock.add_data(daily_data)
        
        stock_list.append(new_stock)
    
    sortDailyData(stock_list)


def retrieve_stock_web(dateStart, dateEnd, stock_list):
    """
    Scrape Yahoo Finance for historical stock data.
    
    Args:
        dateStart: start date as string (m/d/yy format)
        dateEnd: end date as string (m/d/yy format) 
        stock_list: list of Stock objects to fetch data for
        
    Returns:
        Total number of daily records retrieved
    """
    # Yahoo uses Unix timestamps in their URLs
    dateFrom = str(int(time.mktime(time.strptime(dateStart, "%m/%d/%y"))))
    dateTo = str(int(time.mktime(time.strptime(dateEnd, "%m/%d/%y"))))

    recordCount = 0

    for stock in stock_list:
        stockSymbol = stock.symbol

        # build the Yahoo Finance history URL
        url = (
            "https://finance.yahoo.com/quote/"
            + stockSymbol
            + "/history?period1="
            + dateFrom
            + "&period2="
            + dateTo
            + "&interval=1d&filter=history&frequency=1d"
        )

        # Chrome setup - had to disable JS because Yahoo loads data dynamically
        options = webdriver.ChromeOptions()
        options.add_experimental_option('excludeSwitches', ['enable-logging'])
        options.add_experimental_option(
            "prefs",
            {'profile.managed_default_content_settings.javascript': 2}
        )

        try:
            driver = webdriver.Chrome(options=options)
            driver.implicitly_wait(60)
            driver.get(url)
        except Exception as e:
            raise RuntimeWarning("Chrome Driver Not Found") from e

        # parse with BeautifulSoup
        soup = BeautifulSoup(driver.page_source, "html.parser")
        # keep the browser open for 8 seconds 
        time.sleep(8)   
        driver.quit()

        # find the data table
        table = soup.find("table")
        if table is None:
            continue  # no data for this stock

        dataRows = table.find_all("tr")

        for row in dataRows:
            cells = row.find_all("td")
            rowList = [c.get_text() for c in cells]

            # price rows have 7 columns, dividend/split rows have different amounts
            if len(rowList) == 7:
                try:
                    # date format like "Jan 05, 2025"
                    date_val = datetime.strptime(rowList[0], "%b %d, %Y")
                    close_val = float(rowList[5].replace(",", ""))
                    volume_val = float(rowList[6].replace(",", ""))
                except ValueError:
                    continue  # bad data, skip it

                daily_data = DailyData(date_val, close_val, volume_val)
                stock.add_data(daily_data)
                recordCount += 1

    # sort everything by date
    sortDailyData(stock_list)

    return recordCount


def import_stock_web_csv(stock_list, symbol, filename):
    """
    Import stock data from a simplified CSV that contains:
    Date, Close, Volume
    Example:
    02/28/2020, $273.36, 106721200
    """

    import csv
    from datetime import datetime

    # Find the Stock object
    target_stock = None
    for s in stock_list:
        if s.symbol.upper() == symbol.upper():
            target_stock = s
            break

    if target_stock is None:
        print("*** Symbol not found in stock list ***")
        return

    try:
        with open(filename, newline='') as csvfile:
            reader = csv.reader(csvfile)

            # Skip header
            next(reader, None)

            for row in reader:
                # Skip empty or short lines
                if not row or len(row) < 3:
                    continue

                raw_date = row[0].strip()
                raw_close = row[1].strip()
                raw_volume = row[2].strip()

                # Parse date: MM/DD/YYYY
                try:
                    dt = datetime.strptime(raw_date, "%m/%d/%Y")
                except ValueError:
                    # Ignore badly formatted dates
                    continue

                # This project uses MM/DD/YY format
                date_str = dt.strftime("%m/%d/%y")

                # Remove $ from close value
                try:
                    clean_close = raw_close.replace("$", "")
                    close_price = float(clean_close)
                except ValueError:
                    continue

                # Parse volume
                try:
                    volume = float(raw_volume)
                except ValueError:
                    volume = 0.0

                # Create DailyData object
                daily = DailyData(date_str, close_price, volume)

                # Add to Stock object using correct method
                target_stock.add_data(daily)

        print("\nImport Complete.")
    
    except FileNotFoundError:
        print("\nFile not found.")
    except Exception as e:
        print(f"\nError importing CSV: {e}")


def main():
    clear_screen()
    print("This module will handle data storage and retrieval.")


if __name__ == "__main__":
    main()