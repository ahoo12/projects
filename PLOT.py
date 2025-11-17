
import numpy as np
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
  AND o.time >=' 90000'
ORDER BY o.time ASC;
"""
df = pd.read_sql(query, conn)
#----------------------------------
def hhmmss_to_sec(hhmmss):
    h = hhmmss // 10000
    m = (hhmmss % 10000) // 100
    s = hhmmss % 100
    return h*3600 + m*60 + s


# -----------------------------
# پارامترهای Stoikov
# -----------------------------
gamma = 0.1
k = 1.5
T_total_minutes = 210  # 9:00 تا 12:30
q_inventory = 5        # q inventory
#----------------------------------------------------------
df['time'] = df['time'].astype(int)
df=df.sort_values('time')
# ابتدا به ثانیه
df['time_sec'] = df['time'].apply(hhmmss_to_sec)
#ر دقیقه یک گروه باش

market_start_sec = hhmmss_to_sec(90000)  # 09:00:00
df['time_sec_from_start'] = df['time_sec'] - market_start_sec
df['time_min_group'] = (df['time_sec_from_start'] // 60).astype(int)
minutes=df.groupby('time_min_group')


# فرض کنیم df دیتافریم اصلی شماست و ستون time_min_group قبلاً ساخته شده است
# df['time_sec'] = df['time'].apply(hhmmss_to_sec)
# df['time_min_group'] = (df['time_sec'] // 60).astype(int)

# گروه‌بندی بر اساس دقیقه
minute_tables = {}
minute_weights = {} # ← تعریف قبل از حلقه
mid_means_so_far = [] #برای ذخیره کردن میانکین هااا

# گروه‌بندی بر اساس دقیقه
ob = {}  # ذخیره آخرین وضعیت هر row_id
for minute, df_min in df.groupby('time_min_group'):
    df_min = df_min.copy()  # جلوگیری از هشدار SettingWithCopy
    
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
             'mid_price': (row['sale_price'] + row['buy_price']) / 2 if rid == 1 else np.nan,
            'time':row['time']
        }
    
    # جدول نهایی همان دقیقه
    result = pd.DataFrame(ob.values())
    minute_tables[minute] = result
    
    # محاسبه ask_weight و bid_weight همان دقیقه
    ask_weight = (result['sale_capacity'] * result['sale_price']).sum() / result['sale_capacity'].sum()
    bid_weight = (result['buy_capacity'] * result['buy_price']).sum() / result['buy_capacity'].sum()
    mid_mean = (ask_weight + bid_weight) / 2
    mid_means_so_far.append(mid_mean)
    minute_weights[minute] = {'ask_weight': ask_weight, 'bid_weight': bid_weight,'mid_mean':mid_mean}
    
    
    
    # σ تجمعی از اول بازار تا این دقیقه
    sigma_cumulative = np.std(mid_means_so_far)

    
     # محاسبه δ* و bid*/ask* Stoikov
    t_minutes = minute
    T_remaining = max(T_total_minutes - t_minutes, 0.1)
    
    
    delta_star = (gamma * sigma_cumulative**2 * T_remaining / 2.0) + (1.0 / gamma) * np.log(1 + gamma / k)
    bid_star = mid_mean - delta_star
    ask_star = mid_mean + delta_star
    spread_star = 2 * delta_star


#Reservation Price q = 5
    reservation_price = mid_mean - q_inventory * gamma * (sigma_cumulative**2) * T_remaining


    minute_weights[minute] = {
        'ask_weight': ask_weight,
        'bid_weight': bid_weight,
        'mid_mean': mid_mean,
        'sigma': sigma_cumulative,
        'delta_star': delta_star,
        'spread_star': spread_star,
        'bid_star': bid_star,
        'ask_star': ask_star,
         'reservation_price': reservation_price
    }

# -----------------------------
# نمایش نتایج
# -----------------------------
import matplotlib.pyplot as plt
import matplotlib.pyplot as plt

# -----------------------------
# استخراج داده‌ها
# -----------------------------
minutes = sorted(minute_weights.keys())

# Mid Price و Bid*/Ask* و واقعی row_id=1
mid_prices_row1 = []
bid_star_row1 = []
ask_star_row1 = []
bid_real_row1 = []
ask_real_row1 = []

sigma_cumulative = []
spread_star = []

for minute in minutes:
    table = minute_tables[minute]
    row1 = table[table['row_id'] == 1]
    if len(row1) > 0:
        mid_prices_row1.append(row1['mid_price'].values[0])
        bid_real_row1.append(row1['buy_price'].values[0])
        ask_real_row1.append(row1['sale_price'].values[0])
    else:
        mid_prices_row1.append(None)
        bid_real_row1.append(None)
        ask_real_row1.append(None)
    
    bid_star_row1.append(minute_weights[minute]['bid_star'])
    ask_star_row1.append(minute_weights[minute]['ask_star'])
    sigma_cumulative.append(minute_weights[minute]['sigma'])
    spread_star.append(minute_weights[minute]['spread_star'])

# -----------------------------
# نمودار 1: Mid Price / Stoikov / Real
# -----------------------------
plt.figure(figsize=(14,6))
plt.plot(minutes, mid_prices_row1, label='Mid Price (row_id = 1)', color='blue', linewidth=2)
plt.plot(minutes, bid_star_row1, label='Bid* (Stoikov)', color='red', linestyle='--', linewidth=2)
plt.plot(minutes, ask_star_row1, label='Ask* (Stoikov)', color='green', linestyle='--', linewidth=2)
plt.plot(minutes, bid_real_row1, label='Bid (real)', color='purple', linestyle=':', linewidth=2)
plt.plot(minutes, ask_real_row1, label='Ask (real)', color='orange', linestyle=':', linewidth=2)
plt.xlabel('Minutes since market open')
plt.ylabel('Price')
plt.title('Mid Price, Bid/Ask real and Stoikov per Minute (row_id = 1)')
plt.grid(True)
plt.legend()
plt.show()

# -----------------------------
# نمودار 2: σ تجمعی
# -----------------------------
plt.figure(figsize=(14,6))
plt.plot(minutes, sigma_cumulative, label='Cumulative σ', color='magenta', linewidth=2)
plt.xlabel('Minutes since market open')
plt.ylabel('Sigma')
plt.title('Cumulative Sigma per Minute')
plt.grid(True)
plt.legend()
plt.show()

# -----------------------------
# نمودار 3: Spread* (Stoikov)
# -----------------------------
plt.figure(figsize=(14,6))
plt.plot(minutes, spread_star, label='Spread* (Stoikov)', color='brown', linewidth=2)
plt.xlabel('Minutes since market open')
plt.ylabel('Spread*')
plt.title('Stoikov Spread* per Minute')
plt.grid(True)
plt.legend()
plt.show()
#-----------------------------------
