from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("data/raw")
OUT = Path("data/processed")
REPORTS = Path("reports")


def load_sales():
    sources = {
        "CSV": pd.read_csv(RAW / "sales.csv"),
        "Excel": pd.read_excel(RAW / "sales.xlsx"),
        "JSON": pd.read_json(RAW / "sales.json", convert_dates=False, precise_float=True),
    }
    for name, frame in sources.items():
        print(name, len(frame))
    return pd.concat(sources.values(), ignore_index=True)


def clean_sales(data):
    data = data.replace(r"^\s*$", np.nan, regex=True)
    print("Boş xanalar", data.isna().sum(), sep="\n")
    data["sale_date"] = pd.to_datetime(data.sale_date, format="%Y-%m-%d", errors="coerce")
    for column in ["quantity", "unit_price"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    print("Tam təkrarlar", data.duplicated().sum())
    unique = data.drop_duplicates()
    valid = unique.dropna()
    sales = valid.loc[
        (valid.quantity > 0) & (valid.quantity % 1 == 0)
        & (valid.unit_price > 0) & np.isfinite(valid.unit_price)
    ].copy()
    print("Digər silinən sətirlər", len(unique) - len(sales))
    if not sales.sale_id.is_unique:
        raise ValueError("sale_id unikal deyil")
    sales["quantity"] = sales.quantity.astype(int)
    sales["revenue"] = (sales.quantity * sales.unit_price).round(2)
    print("Satış sayı", len(sales))
    return sales


def write_reports(sales):
    prices = sales.unit_price.to_numpy()
    stats = pd.DataFrame([{
        "mean": np.mean(prices), "median": np.median(prices),
        "std": np.std(prices, ddof=0), "variance": np.var(prices, ddof=0),
    }])
    print(stats.to_string(index=False))
    stats.to_csv(REPORTS / "price_statistics.csv", index=False)
    groups = sales.groupby(["product", "region"], as_index=False).agg(
        sales_count=("sale_id", "size"), quantity=("quantity", "sum"),
        revenue=("revenue", "sum"),
    )
    groups.to_csv(REPORTS / "sales_by_product_region.csv", index=False, float_format="%.2f")
    pivot = sales.pivot_table(index="product", columns="region", values="revenue",
                              aggfunc="sum", fill_value=0)
    pivot.to_csv(REPORTS / "revenue_pivot.csv", float_format="%.2f")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(exist_ok=True)
    sales = clean_sales(load_sales())
    sales.to_csv(OUT / "sales_clean.csv", index=False, float_format="%.2f")
    sales.to_parquet(OUT / "sales_clean.parquet", index=False)
    write_reports(sales)


if __name__ == "__main__":
    main()
