import psycopg2
from psycopg2 import Error
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def seed_branch():
    conn = None
    try:
        conn = psycopg2.connect(
            dbname="BloodBankMS",
            user="postgres", 
            password="postgres",
            host="localhost",
            port="5432"
        )
        cursor = conn.cursor()

        # Check if Branch with ID 1 exists
        cursor.execute("SELECT Branch_ID FROM Branch WHERE Branch_ID = 1")
        if cursor.fetchone():
            logger.info("Branch with ID 1 already exists.")
        else:
            # Insert default branch with ID 1
            # We explicitly set Branch_ID to 1 because app.py hardcodes it
            cursor.execute("""
                INSERT INTO Branch (Branch_ID, Location, Inauguration_Date, Storage_Capacity)
                VALUES (1, 'Main Branch', '2023-01-01', 1000)
            """)
            conn.commit()
            logger.info("Successfully inserted default Branch with ID 1.")

    except Error as e:
        logger.error(f"Error seeding branch: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    seed_branch()
