import pandas as pd


def main():
    sales = pd.read_csv("data/processed/sales_clean.csv", parse_dates=["sale_date"])
    parquet = pd.read_parquet("data/processed/sales_clean.parquet")
    pd.testing.assert_frame_equal(sales, parquet, check_exact=True)
    assert len(sales) >= 5000 and sales.sale_id.is_unique
    assert not sales.isna().any().any()
    assert (sales.quantity > 0).all() and (sales.quantity % 1 == 0).all()
    assert (sales.unit_price > 0).all()
    assert sales.revenue.equals((sales.quantity * sales.unit_price).round(2))

    groups = pd.read_csv("reports/sales_by_product_region.csv")
    pivot = pd.read_csv("reports/revenue_pivot.csv", index_col="product")
    total = round(sales.revenue.sum(), 2)
    assert total == round(groups.revenue.sum(), 2) == round(pivot.to_numpy().sum(), 2)
    assert groups.sales_count.sum() == len(sales)
    assert groups.quantity.sum() == sales.quantity.sum()
    print(f"Yoxlama uğurludur. {len(sales)} satış, {total:.2f} AZN")


if __name__ == "__main__":
    main()
