import pandas as pd
import pandas_ta as ta
from sqlalchemy import create_engine, text
import warnings

warnings.simplefilter(action='ignore', category=FutureWarning)

DB_USER = 'postgres.llthiavkzkvklakkapgz'
DB_PASSWORD = 'bao19012004.'
DB_HOST = 'aws-1-ap-south-1.pooler.supabase.com'
DB_PORT = '5432'
DB_NAME = 'postgres'

# Tạo chuỗi kết nối
connection_str = f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
engine = create_engine(connection_str)

print("--- STARTING: Loading data from Data Warehouse ---")

query = """
SELECT date_key, ticker_key, close_price, high_price, low_price, volume
FROM data_warehouse.fact_daily_trading
ORDER BY ticker_key, date_key
"""
df = pd.read_sql(query, engine)


cols_to_convert = ['close_price', 'high_price', 'low_price', 'volume']
for col in cols_to_convert:
    df[col] = df[col].astype(float)

print(f"Loaded {len(df)} rows. Calculating indicators...")

# 3. TÍNH TOÁN CHỈ SỐ
def compute_indicators(x):
    x['ma_10'] = ta.sma(x['close_price'], length=10)
    x['ma_30'] = ta.sma(x['close_price'], length=30)
    x['ma_200'] = ta.sma(x['close_price'], length=200)
    
    x['ema_12'] = ta.ema(x['close_price'], length=12)
    x['ema_26'] = ta.ema(x['close_price'], length=26)
    
    x['rsi'] = ta.rsi(x['close_price'], length=14)
    
    macd = ta.macd(x['close_price'])
    if macd is not None and not macd.empty:
        x['macd'] = macd.iloc[:, 0] 
    else:
        x['macd'] = None
    
    bbands = ta.bbands(x['close_price'], length=20, std=2)
    if bbands is not None and not bbands.empty:
        x['bollinger_lower'] = bbands.iloc[:, 0]
        x['bollinger_middle'] = bbands.iloc[:, 1]
        x['bollinger_upper'] = bbands.iloc[:, 2]
    else:
        x['bollinger_lower'] = None
        x['bollinger_middle'] = None
        x['bollinger_upper'] = None
    
    stoch = ta.stoch(x['high_price'], x['low_price'], x['close_price'])
    if stoch is not None and not stoch.empty:
        x['stochastic_k'] = stoch.iloc[:, 0] 
    else:
        x['stochastic_k'] = None
    

    x['atr'] = ta.atr(x['high_price'], x['low_price'], x['close_price'], length=14)
    
    x['obv'] = ta.obv(x['close_price'], x['volume'])
    
    return x

try:
    df_result = df.groupby('ticker_key', group_keys=False).apply(compute_indicators)
except TypeError:
    # Fallback cho pandas đời cũ
    df_result = df.groupby('ticker_key', group_keys=False).apply(compute_indicators)

target_cols = [
    'date_key', 'ticker_key', 
    'ma_10', 'ma_30', 'ma_200', 
    'ema_12', 'ema_26', 
    'rsi', 'macd', 
    'bollinger_upper', 'bollinger_middle', 'bollinger_lower',
    'stochastic_k', 'atr', 'obv'
]
df_final = df_result[target_cols].copy()

df_final = df_final.dropna(subset=['ma_10'])


print("Cleaning old data (Truncate table)...")

try:
    with engine.connect() as con:
        con.execute(text("TRUNCATE TABLE data_warehouse.fact_technical_indicators"))
        con.commit() 
    
    print("Inserting new data...")
    
    df_final.to_sql(
        name='fact_technical_indicators',
        con=engine,
        schema='data_warehouse',
        if_exists='append',
        index=False,
        method='multi',
        chunksize=2000 
    )
    print("SUCCESS: Data loaded successfully!")
    
except Exception as e:
    print("ERROR:", e)