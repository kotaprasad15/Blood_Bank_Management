import psycopg2

conn = psycopg2.connect(
    host="localhost",
    database="BloodBankMS",
    user="postgres",
    password="postgres"
)
cur = conn.cursor()
cur.execute("SELECT * FROM Person;")
rows = cur.fetchall()
print(rows)
conn.close()
