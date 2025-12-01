import os
from dotenv import load_dotenv
from FiinQuantX import FiinSession
import pandas as pd
import yfinance as yf
from datetime import date

load_dotenv()


FIINQUANT_USER_NAME = os.getenv("FIINQUANT_USER_NAME")
FIINQUANT_PASSWORD = os.getenv("FIINQUANT_PASSWORD")

class FiinQuantStock:
    def __init__(self, username=FIINQUANT_USER_NAME, password=FIINQUANT_PASSWORD):
        self.client = FiinSession(
            username=username,
            password=password,
        ).login()
    
    def get_list_stocks(self, industry_code: str):
        return self.client.TickerList(ticker=industry_code)

    def get_stock_data(self, tickers: list, start_date: str):
        return self.client.Fetch_Trading_Data(
            realtime=False,
            tickers=tickers,
            fields=["open","high","low","close","volume","bu","sd" ,"fb", "fs", "fn"],
            adjusted=True,
            by="1d",
            from_date=start_date
        ).get_data()
    
    def get_basic_info(self, tickers: list):
        return self.client.BasicInfor(
            tickers=tickers
        ).get()
        
    def get_market_capitalization_data(self, tickers: list, from_date: str, time_filter="Daily"):
        return self.client.PriceStatistics().get_overview(
                tickers=tickers,
                time_filter=time_filter,
                from_date=from_date
            )
                    
    
if __name__ == "__main__":
    
    fiinquant = FiinQuantStock(FIINQUANT_USER_NAME, FIINQUANT_PASSWORD)
    list_stocks = fiinquant.get_list_stocks("BANKS_L2")
    
    # print(get_list_stocks(client, "BANKS_L2"))
    # data = fiinquant.get_stock_data(list_stocks, "2023-01-01")
    # df = pd.DataFrame(data)
    # # print(df)
    # df.to_csv("bank_stocks_data.csv", index=False)
    
    # basic_info = fiinquant.get_basic_info(list_stocks)
    # # print(basic_info)
    # basic_info.to_csv("bank_stocks_basic_info.csv", index=False)
    
    # market_cap_data = fiinquant.get_market_capitalization_data(list_stocks, "2023-01-01")
    # # print(market_cap_data)
    # market_cap_data.to_csv("bank_stocks_market_cap_data.csv", index=False)
    
    
    