import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

np.random.seed(42)

# --- Parametreler ---
N = 5000
START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2023, 12, 31)

# --- Kategoriler ---
categories = ["Giyim", "Elektronik"]
products = {
    "Giyim": ["T-Shirt", "Jean", "Elbise", "Ceket", "Ayakkabı"],
    "Elektronik": ["Kulaklık", "Klavye", "Mouse", "Şarj Aleti", "Kablo"]
}
price_range = {
    "Giyim": (99, 899),
    "Elektronik": (149, 2499)
}
cities = ["İstanbul", "Ankara", "İzmir", "Bursa", "Antalya"]
cities_dirty = [
    "İstanbul", "istanbul", "İSTANBUL", "istanbul ",
    "Ankara", "ANKARA", "ankara",
    "İzmir", "izmir", "İZMİR",
    "Bursa", "bursa",
    "Antalya", "antalya", "ANTALYA"
]
genders = ["Erkek", "Kadın"]
devices = ["Mobil", "Masaüstü", "Tablet"]

# --- Temiz veri üretimi ---
records = []
for i in range(N):
    category = np.random.choice(categories, p=[0.55, 0.45])
    product = np.random.choice(products[category])
    price = round(np.random.uniform(*price_range[category]), 2)
    quantity = np.random.choice([1, 2, 3], p=[0.7, 0.2, 0.1])
    discount = np.random.choice([0, 10, 20, 30], p=[0.5, 0.25, 0.15, 0.10])
    final_price = round(price * quantity * (1 - discount / 100), 2)
    order_date = START_DATE + timedelta(
        days=np.random.randint(0, (END_DATE - START_DATE).days)
    )
    records.append({
        "order_id": f"ORD-{10000 + i}",
        "order_date": order_date.strftime("%Y-%m-%d"),
        "customer_id": f"CUS-{np.random.randint(1000, 4000)}",
        "gender": np.random.choice(genders),
        "city": np.random.choice(cities),
        "device": np.random.choice(devices),
        "category": category,
        "product": product,
        "unit_price": price,
        "quantity": quantity,
        "discount_pct": discount,
        "total_price": final_price,
        "ab_group": np.random.choice(["A", "B"]),
    })

df = pd.DataFrame(records)

# --- Kirlilik Ekleme ---

# 1. Eksik değerler — city ve gender rastgele boşaltılıyor
missing_city_idx = np.random.choice(df.index, size=150, replace=False)
df.loc[missing_city_idx, "city"] = np.nan

missing_gender_idx = np.random.choice(df.index, size=100, replace=False)
df.loc[missing_gender_idx, "gender"] = np.nan

# 2. Tutarsız şehir yazımları
inconsistent_idx = np.random.choice(df[df["city"].notna()].index, size=300, replace=False)
df.loc[inconsistent_idx, "city"] = np.random.choice(cities_dirty, size=300)

# 3. Bozuk tarih formatları
bad_date_idx = np.random.choice(df.index, size=80, replace=False)
bad_dates = ["15/03/2023", "2023.07.22", "Jan 5 2023",
             "20230901", "12-11-2023", "31/02/2023"]
df.loc[bad_date_idx, "order_date"] = np.random.choice(bad_dates, size=80)

# 4. Duplicate satırlar
duplicate_idx = np.random.choice(df.index, size=60, replace=False)
duplicates = df.loc[duplicate_idx].copy()
df = pd.concat([df, duplicates], ignore_index=True)

# 5. Aykırı değerler — negatif fiyat ve aşırı yüksek fiyat
outlier_idx = np.random.choice(df.index, size=40, replace=False)
df.loc[outlier_idx[:20], "unit_price"] = np.random.uniform(-500, -10, size=20).round(2)
df.loc[outlier_idx[20:], "unit_price"] = np.random.uniform(50000, 99999, size=20).round(2)

# 6. Negatif miktar
neg_qty_idx = np.random.choice(df.index, size=30, replace=False)
df.loc[neg_qty_idx, "quantity"] = np.random.choice([-1, -2, -3], size=30)

# --- Karıştır ve kaydet ---
df = df.sample(frac=1, random_state=42).reset_index(drop=True)
os.makedirs("data/raw", exist_ok=True)
df.to_csv("data/raw/cartiq_orders.csv", index=False)

print(f"Toplam satır (duplicate dahil): {len(df)}")
print(f"Eksik city: {df['city'].isna().sum()}")
print(f"Eksik gender: {df['gender'].isna().sum()}")
print(f"Negatif fiyat: {(df['unit_price'] < 0).sum()}")
print(f"Negatif miktar: {(df['quantity'] < 0).sum()}")
print(f"Duplicate satır: {duplicates.shape[0]}")
print("\nİlk 5 satır:")
print(df.head())