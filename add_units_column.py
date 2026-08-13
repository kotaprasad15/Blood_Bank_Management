import psycopg2
from psycopg2 import Error
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def add_units_column():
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

        # Check if column exists
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='donor' AND column_name='total_units';
        """)
        
        if cursor.fetchone():
            logger.info("Column 'Total_Units' already exists in 'Donor' table.")
        else:
            # Add column
            cursor.execute("ALTER TABLE Donor ADD COLUMN Total_Units INT DEFAULT 0;")
            conn.commit()
            logger.info("Successfully added 'Total_Units' column to 'Donor' table.")

    except Error as e:
        logger.error(f"Error adding column: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    add_units_column()
