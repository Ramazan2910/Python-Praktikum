from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("data/raw")
SEED = 2910


def generate_sales():
    rng = np.random.default_rng(SEED)
    size = 6000
    prices = {"Çay": 550, "Bal": 1800, "Düyü": 420, "Alma": 210, "Fındıq": 1450}
    products = rng.choice(list(prices), size)
    dates = pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(365, size=size), unit="D")
    cents = np.array([prices[p] for p in products]) + rng.integers(-50, 51, size)
    return pd.DataFrame({
        "sale_id": [f"S{i:05d}" for i in range(1, size + 1)],
        "sale_date": dates.strftime("%Y-%m-%d"),
        "product": products,
        "region": rng.choice(["Bakı", "Gəncə", "Şəki", "Quba", "Lənkəran"], size),
        "quantity": rng.integers(1, 11, size).astype(float),
        "unit_price": cents / 100,
    })


def add_errors(frame):
    for i, column in enumerate(frame.columns):
        frame.loc[i, column] = None
    frame.loc[6, "sale_date"] = "2025-02-30"
    frame.loc[7:9, "quantity"] = [0, -1, 1.5]
    frame.loc[10:11, "unit_price"] = [0, -2]
    frame.iloc[-5:] = frame.iloc[20:25].to_numpy()


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    sales = generate_sales()
    parts = [sales.iloc[i:i + 2000].reset_index(drop=True) for i in range(0, 6000, 2000)]
    for part in parts:
        add_errors(part)
    csv, excel, json = parts
    excel.iloc[30] = csv.iloc[30]
    csv.to_csv(RAW / "sales.csv", index=False)
    excel.to_excel(RAW / "sales.xlsx", index=False)
    json.to_json(RAW / "sales.json", orient="records", force_ascii=False, indent=2)


if __name__ == "__main__":
    main()
