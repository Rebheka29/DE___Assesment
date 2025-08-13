import sqlite3
import pandas as pd

conn = sqlite3.connect('Data Engineer - Assignment Database.db')
cursor = conn.cursor()

sql_query = """
SELECT c.customer_id, c.age, i.item_name, SUM(o.quantity) AS total_quantity
FROM orders o
JOIN sales s ON o.sales_id = s.sales_id
JOIN customers c ON s.customer_id = c.customer_id
JOIN items i ON o.item_id = i.item_id
WHERE c.age BETWEEN 18 AND 35 AND o.quantity IS NOT NULL
GROUP BY c.customer_id, c.age, i.item_name
HAVING total_quantity > 0
ORDER BY c.customer_id, i.item_name;
"""

cursor.execute(sql_query)
results = cursor.fetchall()
with open('output_sql.csv', 'w') as file:
    file.write("Customer;Age;Item;Quantity\n")
    for row in results:
        file.write(f"{row[0]};{row[1]};{row[2]};{row[3]}\n")

df_orders = pd.read_sql_query("SELECT * FROM orders", conn)
df_sales = pd.read_sql_query("SELECT * FROM sales", conn)
df_customer = pd.read_sql_query("SELECT * FROM customers", conn)
df_items = pd.read_sql_query("SELECT * FROM items", conn)
df_merged = df_orders.merge(df_sales, on='sales_id') \
                     .merge(df_customer, on='customer_id') \
                     .merge(df_items, on='item_id')

df_filtered = df_merged[(df_merged['age'].between(18, 35)) & (df_merged['quantity'].notnull())]
df_grouped = df_filtered.groupby(['customer_id', 'age', 'item_name'], as_index=False)['quantity'].sum()
df_final = df_grouped[df_grouped['quantity'] > 0]
df_final.to_csv('output_pandas.csv', sep=';', index=False, header=["customer", "Age", "Item", "Quantity"])
conn.close()
