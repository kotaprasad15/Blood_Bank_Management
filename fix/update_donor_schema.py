import psycopg2
from psycopg2 import Error

def update_schema():
    try:
        conn = psycopg2.connect(
            dbname="BloodBankMS",
            user="postgres",
            password="postgres",
            host="localhost",
            port="5432"
        )
        cursor = conn.cursor()

        # Add Blood_Type column to Donor table if it doesn't exist
        print("Adding Blood_Type column to Donor table...")
        cursor.execute("""
            ALTER TABLE Donor 
            ADD COLUMN IF NOT EXISTS Blood_Type VARCHAR(5);
        """)

        # Backfill Blood_Type from Person table
        print("Backfilling Blood_Type from Person table...")
        cursor.execute("""
            UPDATE Donor d
            SET Blood_Type = p.Blood_Type
            FROM Person p
            WHERE d.Aadhar_number = p.Aadhar_number
            AND d.Blood_Type IS NULL;
        """)

        conn.commit()
        print("Schema updated and data backfilled successfully.")

    except Error as e:
        print(f"Error updating schema: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    update_schema()
