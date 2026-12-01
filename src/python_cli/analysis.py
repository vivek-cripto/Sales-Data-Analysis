""" 
Analytics Module (`Analytics.py`)

This module contains the core analytical functions of the Retail Database Analytics application. It uses SQL queries to extract insights from the PostgreSQL data warehouse and Pandas to process and export reports.

**Key functionalities:**

- **Data Overview:** Displays total sales records, customers, products, and dataset date range.
- **Sales Analytics:** Analyzes monthly revenue trends, top-selling products, country-wise revenue, daily running revenue, and average order value.
- **Customer Analytics:** Identifies top customers, analyzes customer orders, calculates customer lifetime value (CLV), and examines customer distribution by country.
- **Product Analytics:** Identifies best-performing and low-demand products and analyzes monthly product sales and revenue trends.
- **Data Export:** Exports monthly revenue, top product performance, and detailed sales reports into CSV files.
- **Interactive Interface:** Provides menu-driven navigation for accessing different analytical functions.

**Technologies Used:** Python, PostgreSQL, SQL, Psycopg2, Pandas, Tkinter.

The module separates analytical operations into reusable functions, making the application easier to maintain and extend.
"""

from tkinter import Tk
from tkinter import filedialog
import pandas as pd

def data_overview(db):
    while True:
        print("\n==== Data Overview ====")
        print("1. Total Sales Records")
        print("2. Total Customers")
        print("3. Total Products")
        print("4. Dataset Date Range")
        print("5.Close Database Connection")
        print("6. Back to Main Menu")
        
        ch = input("Select an option: ")
        
        if ch == '1':
            rows = db.fetch("SELECT COUNT(*) FROM gold.fact_sales;")
            print(f"\nTotal Sales Records: {rows[0][0]}")
        elif ch == '2':
            rows = db.fetch("SELECT COUNT(*) FROM gold.dim_customer;")
            print(f"\nTotal Customers: {rows[0][0]}")
        elif ch == '3':
            rows = db.fetch("SELECT COUNT(*) FROM gold.dim_product;")
            print(f"\nTotal Products: {rows[0][0]}")
        elif ch == '4':
            rows =db.fetch("SELECT MIN(d.full_date),MAX(d.full_date) FROM gold.fact_sales f JOIN gold.dim_date d ON f.date_key = d.date_key;")
            print(f"Dataset Date Range: {rows[0][0]} to {rows[0][1]}")
        elif ch == '5':
            db.close()
            print("Database connection closed.")
        elif ch == '6':
            break
        else:
            print("Invalid option. Please try again.")
            
def sales_analytics(db):
    while True:
        print("\n==== Sales Analytics ====")
        print("1. Monthly Revenue Trends")
        print("2. Top 10 Selling Product")
        print("3. Country Wise Revenue")
        print("4. Daily Running Revenue")
        print("5. Average Order Value")
        print("6. Back to Main Menu")
        
        ch = input("Select an option: ")
        
        if ch == '1':
            rows =db.fetch("SELECT TO_CHAR(DATE_TRUNC('month',d.full_date), 'Mon YYYY') AS month, SUM(f.total_amount) FROM gold.fact_sales f JOIN gold.dim_date d ON f.date_key = d.date_key GROUP BY DATE_TRUNC('month', d.full_date) ORDER BY DATE_TRUNC('month', d.full_date);")
            print("\nMonthly Revenue Trends: ")
            for row in rows:
                print(f"{row[0]}: {row[1]}")
        elif ch == '2':
            rows =db.fetch("SELECT p.product_description, SUM(s.quantity) FROM gold.fact_sales s JOIN gold.dim_product p ON s.product_key = p.product_key GROUP BY p.product_description ORDER BY SUM(s.quantity) DESC LIMIT 10;")
            print("\nTop 10 Selling Product: ")
            for row in rows:
                print(f"{row[0]} : {row[1]}")
        elif ch == '3':
            rows =db.fetch("SELECT c.country,SUM(s.total_amount) FROM gold.fact_sales s LEFT JOIN gold.dim_country_code c ON s.country_key = c.country_key GROUP BY c.country;")
            print("\nCountry Wise Revenue")
            for row in rows:
                print(f"{row[0]}:{row[1]}")
        elif ch == '4':  
            sm = input("\n Enter Start Date (YYYY-MM-DD):")
            em = input("\n Enter End Date (YYYY-MM-DD):")
            rows =db.fetch(f"SELECT TO_CHAR(DATE_TRUNC('day', d.full_date), 'DD Mon') AS day, SUM(f.total_amount) FROM gold.fact_sales f JOIN gold.dim_date d ON f.date_key = d.date_key WHERE d.full_date BETWEEN '{sm}' AND '{em}' GROUP BY DATE_TRUNC('day', d.full_date) ORDER BY DATE_TRUNC('day', d.full_date);")
            for row in rows:
                print(f"{row[0]}: {row[1]}")
        elif ch == '5':
            rows =db.fetch("SELECT AVG(order_total) AS avg_order_total FROM (SELECT invoice_no, AVG(total_amount) AS order_total FROM gold.fact_sales GROUP BY invoice_no);")
            print(f"\nAverage Order Value: {rows[0][0]}")
        elif ch == '6':
            break
        else:
            print("Invalid option. Please try again.")

def customer_analytics(db):
    while True:
        print("\n==== Customer Analytics ====")
        print("1. Top Customer by Revenue")
        print("2. Repeat vs New Customers")
        print("3. Customer Lifetime Value")
        print("4. Country Wise Customer Distribution")
        print("5. Back to Main Menu")
        
        ch = input("Select an option: ")
        
        if ch == '1':
            dt = int(input("\n Enter the number of top customers to display: "))
            rows =db.fetch(f"SELECT c.customer_id, c.country, SUM(s.quantity) AS total FROM gold.fact_sales s JOIN gold.dim_customer c ON s.customer_key = c.customer_key GROUP BY c.customer_id, c.country ORDER BY total DESC LIMIT {dt};")
            for row in rows:
                print(f"Customer ID: {row[0]}, Country: {row[1]}, Total Revenue: {row[2]}")
        elif ch == '2':
            lt = input("\n Enter the start date (YYYYMMDD): ")
            et = input("\n Enter the end date (YYYYMMDD): ")
            rows =db.fetch(f"""SELECT customer_key, COUNT(invoice_no) AS ORDERS 
                           FROM gold.fact_sales WHERE date_key 
                           BETWEEN '{lt}' AND '{et}' 
                           GROUP BY customer_key 
                           ORDER BY ORDERS;""") 
            for row in rows:
                print(f"Customer Key: {row[0]}, Orders: {row[1]}") 
        elif ch == '3':
            rows =db.fetch(""" SELECT
                                    customer_key,
                                    SUM(total_amount) AS customer_lifetime_value
                                FROM gold.fact_sales
                                WHERE customer_key IS NOT NULL
                                GROUP BY customer_key
                                ORDER BY customer_lifetime_value DESC;
                            """)
            for row in rows:
                print(f"Customer Key: {row[0]}, Customer Lifetime Value: {row[1]}")
        elif ch == '4':  
            rows =db.fetch("SELECT c.country,COUNT(DISTINCT(c.customer_id)) AS customers FROM gold.fact_sales s JOIN gold.dim_customer c ON s.customer_key = c.customer_key GROUP BY c.country ORDER BY customers;")
            for row in rows:
                print(f"country: {row[0]} , Customers: {row[1]}")
        elif ch == '5':
            break
        else:
            print("Invalid option. Please try again.")

def product_analytics(db):
    while True:
        print("\n==== Product Analytics ====")
        print("1. Best Performing Products")
        print("2. Low Demanding Products")
        print("3. Product Sales Trends")
        print("4. Product Revenue Trend")
        print("5. Back to Main Menu")
        
        ch = input("Select an option: ")
        
        if ch == '1':
            dt = int(input("\n Enter the number of top products to display: "))
            rows =db.fetch(f"""SELECT s.product_key, p.product_description,SUM(quantity) AS total FROM gold.fact_sales s JOIN gold.dim_product p ON s.product_key = p.product_key GROUP BY s.product_key, p.product_description ORDER BY total DESC LIMIT {dt};""")
            for row in rows:
                print(f"Product ID: {row[0]}, Description: {row[1]}, Total Sales: {row[2]}")
        elif ch == '2':
            dt = int(input("\n Enter the number of low demanding products to display: "))
            rows =db.fetch(f"""SELECT s.product_key, p.product_description,SUM(quantity) AS total FROM gold.fact_sales s JOIN gold.dim_product p ON s.product_key = p.product_key GROUP BY s.product_key, p.product_description ORDER BY total ASC LIMIT {dt};""")  
            for row in rows:
                print(f"Product ID: {row[0]}, Description: {row[1]}")
        elif ch == '3':
            dt = int(input("\n Enter the product ID to analyze sales trends: "))
            rows =db.fetch(f"""SELECT TO_CHAR(DATE_TRUNC('month', d.full_date), 'Mon YYYY'),SUM(quantity) AS S FROM gold.fact_sales f JOIN gold.dim_date d ON f.date_key = d.date_key WHERE f.product_key = '{dt}' GROUP BY DATE_TRUNC('month', d.full_date);""")
            for row in rows:
                print(f"Month: {row[0]}, Total Sales: {row[1]}")
        elif ch == '4':
            dt = int(input("\n Enter the product ID to analyze sales trends: "))
            rows =db.fetch(f"""SELECT TO_CHAR(DATE_TRUNC('month', d.full_date), 'Mon YYYY'),SUM(f.total_amount) AS S FROM gold.fact_sales f JOIN gold.dim_date d ON f.date_key = d.date_key WHERE f.product_key = '{dt}' GROUP BY DATE_TRUNC('month', d.full_date);""")
            for row in rows:
                print(f"Month: {row[0]}, Total Revenue: {row[1]}")
        elif ch == '5':
            break
        else:
            print("Invalid option. Please try again.")

def export(db):
    while True:
        print("\n==== Export Data ====")
        print("1. Export Monthly Revenue CSV")
        print("2. Export Top Product CSV")
        print("3. Export Sales Report CSV")
        print("4. Back to Main Menu")
        
        ch = input("Select an option: ")
        
        if ch == '1':
            export_monthly_revenue(db)
        elif ch == '2':
            export_top_product(db)  
        elif ch == '3':
            export_sales_report(db) 
        elif ch == '4':
            break
        else:
            print("Invalid option. Please try again.")
            
def export_monthly_revenue(db):
    query = """
        SELECT 
        TO_CHAR(DATE_TRUNC('month', d.full_date),'MON YYYY') AS month,
        SUM(f.total_amount) AS revenue
        FROM gold.fact_sales f
        JOIN gold.dim_date d 
		ON f.date_key = d.date_key
        GROUP BY  DATE_TRUNC('month', d.full_date)
		ORDER BY  DATE_TRUNC('month', d.full_date)
    """
    rows = db.fetch(query)
    df = pd.DataFrame(rows, columns=["Month", "Revenue"])
    df["Month"] = pd.to_datetime(df["Month"]).dt.strftime("%b %Y")
    
    path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV file", "*.csv")],
        title="Save Report"
    )

    if path:
        df.to_csv(path, index=False)
        print("Exported successfully")
    else:
        print("Export cancelled")
    
def export_top_product(db):
    query = """
        SELECT p.product_description,SUM(f.quantity) AS quantities from gold.fact_sales f
        JOIN gold.dim_product p ON f.product_key = p.product_key
        GROUP BY p.product_description 
        ORDER BY quantities DESC;
    """
    rows = db.fetch(query)
    df = pd.DataFrame(rows, columns=["Product Description", "Quantities"])
    
    path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV file", "*.csv")],
        title="Save Report"
    )

    if path:
        df.to_csv(path, index=False)
        print("Exported successfully")
    else:
        print("Export cancelled")


def export_sales_report(db):

    query = """
        SELECT 
            f.invoice_no,
            d.full_date AS invoicedate,
            f.product_key AS product_id,
            f.customer_key AS customerid,
            f.quantity,
            f.unit_price,
            f.total_amount AS revenue
        FROM gold.fact_sales f
        JOIN gold.dim_date d ON f.date_key = d.date_key
        ORDER BY invoicedate;
    """

    rows = db.fetch(query)

    df = pd.DataFrame(
        rows,
        columns=[
            "Invoice No",
            "Invoice Date",
            "Product ID",
            "Customer ID",
            "Quantity",
            "Unit Price",
            "Revenue"
        ]
    )
    
    path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV file", "*.csv")],
        title="Save Sales Report"
    )

    if path:
        df.to_csv(path, index=False)
        print("Sales report exported successfully")
    else:
        print("Export cancelled")
