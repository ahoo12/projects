







































import pyodbc
import pandas as pd
import matplotlib.pyplot as plt

# -----------------------------
# اتصال به SQL Server
# -----------------------------
server = "192.168.0.68"
database = "MarketMakingData"
username = "user_read"
password = "wWfmw6jDgmjwXh3rq9qjwSDU"

conn_str = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    f"SERVER={server},1433;"
    f"DATABASE={database};"
    f"UID={username};PWD={password};"
    "Encrypt=yes;TrustServerCertificate=yes;Connection Timeout=10;"
)
try:
    conn = pyodbc.connect(conn_str)
    print("Connection successful!")
except Exception as e:
    print("Connection failed:", e)

conn = pyodbc.connect(conn_str)

# -----------------------------
# تعریف query
# -----------------------------
query = """
SELECT o.*
FROM [MarketMakingData].[dbo].[orderbook] AS o
INNER JOIN [MarketData].[dbo].[instrument_info] AS i
ON o.instrument_id = i.id
WHERE i.isin = 'IRO1JPPC0001'
  AND o.date = '20241112'
  AND o.time<='88000'
  AND o.sale_price != 0
  AND o.buy_price != 0
ORDER BY o.time ASC;

"""
df = pd.read_sql(query, conn)
#----------------------------------
def hhmmss_to_sec(hhmmss):
    h = hhmmss // 10000
    m = (hhmmss % 10000) // 100
    s = hhmmss % 100
    return h*3600 + m*60 + s



#----------------------------------------------------------

df=df.sort_values('time')
# ابتدا به ثانیه
df['time_sec'] = df['time'].apply(hhmmss_to_sec)
#ر دقیقه یک گروه باشد
df['time_min_group'] = (df['time_sec'] // 60).astype(int)
minutes=df.groupby('time_min_group')


# فرض کنیم df دیتافریم اصلی شماست و ستون time_min_group قبلاً ساخته شده است
# df['time_sec'] = df['time'].apply(hhmmss_to_sec)
# df['time_min_group'] = (df['time_sec'] // 60).astype(int)

# گروه‌بندی بر اساس دقیقه
minute_tables = {}
minute_weights = {}  # ← تعریف قبل از حلقه

# گروه‌بندی بر اساس دقیقه
for minute, df_min in df.groupby('time_min_group'):
    df_min = df_min.copy()  # جلوگیری از هشدار SettingWithCopy
    df_min['mid_price'] = (df_min['sale_price'] + df_min['buy_price']) / 2  # محاسبه میانگین قیمت
    
    ob = {}  # ذخیره آخرین وضعیت هر row_id
    for _, row in df_min.iterrows():
        rid = row['row_id']
        ob[rid] = {
            'time':row['time'],
            'minute': minute,
            'row_id': rid,
            'sale_price': row['sale_price'],
            'buy_price': row['buy_price'],
            'sale_capacity': row['sale_capacity'],
            'buy_capacity': row['buy_capacity'],
            'mid_price': row['mid_price']
        }
    
    # جدول نهایی همان دقیقه
    result = pd.DataFrame(ob.values())
    minute_tables[minute] = result
    
    # محاسبه ask_weight و bid_weight همان دقیقه
    ask_weight = (result['sale_capacity'] * result['sale_price']).sum() / result['sale_capacity'].sum()
    bid_weight = (result['buy_capacity'] * result['buy_price']).sum() / result['buy_capacity'].sum()
    minute_weights[minute] = {'ask_weight': ask_weight, 'bid_weight': bid_weight}

# نمایش جدول‌ها و وزن‌ها
for minute, table in minute_tables.items():
    print(f"--- Minute {minute} ---")
    print(table)
    weights = minute_weights[minute]
    print(f"ask_weight: {weights['ask_weight']}, bid_weight: {weights['bid_weight']}")
    print("\n")
