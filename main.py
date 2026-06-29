import sys
import os

# إضافة مسار المشروع
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.data_cleaning import load_data, clean_data
from src.analysis import calculate_kpis
from src.visualization import (
    create_output_folder,
    sales_by_category,
    profit_by_category,
    top_10_products,
    monthly_sales
)
from src.report_generator import generate_report


def run_pipeline():

    print("Loading data...")
    df = load_data("data/superstore.csv")

    print("Cleaning data...")
    df = clean_data(df)

    print("Calculating KPIs...")
    kpis = calculate_kpis(df)

    print("Creating charts...")
    create_output_folder()
    sales_by_category(df)
    profit_by_category(df)
    top_10_products(df)
    monthly_sales(df)

    print("Generating report...")
    generate_report(kpis)

    print("DONE: Project executed successfully!")


if __name__ == "__main__":
    run_pipeline()