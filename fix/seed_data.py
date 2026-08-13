import psycopg2
from psycopg2 import Error
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_db_connection():
    try:
        conn = psycopg2.connect(
            dbname="BloodBankMS",
            user="postgres", 
            password="postgres",
            host="localhost",
            port="5432"
        )
        return conn
    except Error as e:
        logger.error(f"Database connection error: {e}")
        return None

def seed_data():
    persons = [
        {
            "aadharNo": 123456789012,
            "fullName": "Aarav Sharma",
            "dob": "1990-05-15",
            "gender": "M",
            "bloodGroup": "A+",
            "phone": "9876543210",
            "d_no": "101",
            "street": "MG Road",
            "city": "Bangalore",
            "state": "Karnataka"
        },
        {
            "aadharNo": 234567890123,
            "fullName": "Vivaan Patel",
            "dob": "1985-08-22",
            "gender": "M",
            "bloodGroup": "O+",
            "phone": "8765432109",
            "d_no": "202",
            "street": "Nehru Nagar",
            "city": "Ahmedabad",
            "state": "Gujarat"
        },
        {
            "aadharNo": 345678901234,
            "fullName": "Diya Gupta",
            "dob": "1995-12-10",
            "gender": "F",
            "bloodGroup": "B-",
            "phone": "7654321098",
            "d_no": "303",
            "street": "Civil Lines",
            "city": "Delhi",
            "state": "Delhi"
        },
        {
            "aadharNo": 456789012345,
            "fullName": "Ananya Singh",
            "dob": "1992-03-28",
            "gender": "F",
            "bloodGroup": "AB+",
            "phone": "6543210987",
            "d_no": "404",
            "street": "Park Street",
            "city": "Kolkata",
            "state": "West Bengal"
        },
        {
            "aadharNo": 567890123456,
            "fullName": "Rohan Kumar",
            "dob": "1988-07-07",
            "gender": "M",
            "bloodGroup": "A-",
            "phone": "5432109876",
            "d_no": "505",
            "street": "Anna Salai",
            "city": "Chennai",
            "state": "Tamil Nadu"
        }
    ]

    conn = get_db_connection()
    if not conn:
        return

    try:
        cursor = conn.cursor()
        
        for person in persons:
            # Check if user already exists
            cursor.execute("SELECT Aadhar_number FROM Person WHERE Aadhar_number = %s", 
                         (person['aadharNo'],))
            if cursor.fetchone():
                logger.info(f"Person with Aadhar {person['aadharNo']} already exists. Skipping.")
                continue

            # Insert into Person table
            cursor.execute("""
                INSERT INTO Person (Aadhar_number, Name, Date_of_birth, Gender, Blood_Type)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                person['aadharNo'], 
                person['fullName'], 
                person['dob'], 
                person['gender'],
                person['bloodGroup']
            ))

            # Insert into Contact table
            cursor.execute("""
                INSERT INTO Contact (Aadhar_number, Contact_Number)
                VALUES (%s, %s)
            """, (
                person['aadharNo'], 
                person['phone']
            ))

            # Insert into Address table
            cursor.execute("""
                INSERT INTO Address (Aadhar_number, D_no, Street_Name, City, State)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                person['aadharNo'], 
                person['d_no'], 
                person['street'], 
                person['city'], 
                person['state']
            ))
            
            logger.info(f"Inserted person: {person['fullName']}")

    except Error as e:
        conn.rollback()
        logger.error(f"Error seeding person data: {e}")

    # Seed Branches
    branches = [
        {
            "location": "MG Road, Bangalore",
            "inauguration_date": "2010-01-15",
            "storage_capacity": 1000
        },
        {
            "location": "Connaught Place, Delhi",
            "inauguration_date": "2012-05-20",
            "storage_capacity": 1500
        },
        {
            "location": "Bandra West, Mumbai",
            "inauguration_date": "2015-08-10",
            "storage_capacity": 2000
        },
        {
            "location": "Salt Lake, Kolkata",
            "inauguration_date": "2018-03-25",
            "storage_capacity": 1200
        },
        {
            "location": "T. Nagar, Chennai",
            "inauguration_date": "2020-11-05",
            "storage_capacity": 1800
        }
    ]

    try:
        cursor = conn.cursor()
        for branch in branches:
            # Check if branch already exists (by location)
            cursor.execute("SELECT Branch_ID FROM Branch WHERE Location = %s", (branch['location'],))
            if cursor.fetchone():
                logger.info(f"Branch at {branch['location']} already exists. Skipping.")
                continue

            cursor.execute("""
                INSERT INTO Branch (Location, Inauguration_Date, Storage_Capacity)
                VALUES (%s, %s, %s)
            """, (
                branch['location'],
                branch['inauguration_date'],
                branch['storage_capacity']
            ))
            logger.info(f"Inserted branch at: {branch['location']}")
        
        conn.commit()
        logger.info("Branch seeding completed successfully.")

    except Error as e:
        conn.rollback()
        logger.error(f"Error seeding branch data: {e}")

    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    seed_data()
