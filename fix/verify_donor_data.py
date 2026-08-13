import psycopg2
from psycopg2 import Error

def verify_data():
    try:
        conn = psycopg2.connect(
            dbname="BloodBankMS",
            user="postgres",
            password="postgres",
            host="localhost",
            port="5432"
        )
        cursor = conn.cursor()

        print("Verifying Donor table data:")
        cursor.execute("SELECT Donor_ID, Aadhar_number, Blood_Type FROM Donor LIMIT 5")
        rows = cursor.fetchall()
        for row in rows:
            print(row)

    except Error as e:
        print(f"Error verifying data: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    verify_data()
