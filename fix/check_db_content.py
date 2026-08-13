import psycopg2

def check_db_content():
    try:
        conn = psycopg2.connect(
            dbname="BloodBankMS",
            user="postgres",
            password="postgres",
            host="localhost",
            port="5432"
        )
        cursor = conn.cursor()

        print("Checking Donors...")
        cursor.execute("SELECT COUNT(*) FROM Donor")
        count = cursor.fetchone()[0]
        print(f"  Total Donors: {count}")
        if count > 0:
            cursor.execute("SELECT * FROM Donor LIMIT 5")
            print(f"  Sample: {cursor.fetchall()}")

        print("\nChecking Recipients...")
        cursor.execute("SELECT COUNT(*) FROM Recipient")
        count = cursor.fetchone()[0]
        print(f"  Total Recipients: {count}")
        if count > 0:
            cursor.execute("SELECT * FROM Recipient LIMIT 5")
            print(f"  Sample: {cursor.fetchall()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    check_db_content()
