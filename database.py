import psycopg2

def get_all_persons():
    conn = psycopg2.connect(
        dbname="BloodBankMS",
        user="postgres",
        password="postgres",
        host="localhost",
        port="5432"
    )
    
    cursor = conn.cursor()
    
    # Fetch all persons
    cursor.execute("SELECT Aadhar_number, Name, Date_of_birth, Gender, Blood_Type FROM Person")
    persons = cursor.fetchall()

    conn.close()

    # Convert to desired format


    
    return [
        {
            'aadhar': row[0],
            'name': row[1],
            'dob': row[2].strftime('%Y-%m-%d') if row[2] else '',  # Format date without time
            'gender': row[3],
            'age': calculate_age(row[2]),  # Convert date of birth to age
            'bloodType': row[4]
        }
        for row in persons
    ]

def update_person_details(aadhar, data):
    conn = psycopg2.connect(
        dbname="BloodBankMS",
        user="postgres",
        password="postgres",
        host="localhost",
        port="5432"
    )
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Person 
            SET Name = %s, Date_of_birth = %s, Gender = %s, Blood_Type = %s
            WHERE Aadhar_number = %s
        """, (data['name'], data['dob'], data['gender'], data['bloodType'], aadhar))
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error updating person: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def get_all_contacts():

    conn = psycopg2.connect(
        dbname="BloodBankMS",
        user="postgres",
        password="postgres",
        host="localhost",
        port="5432"
    )

    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.Name, c.Aadhar_number, c.Contact_Number 
        FROM Contact c
        JOIN Person p ON c.Aadhar_number = p.Aadhar_number
    """)
    contacts = cursor.fetchall()
    conn.close()
    return [{'name': row[0], 'aadhar': row[1], 'contactNumber': row[2]} for row in contacts]
def get_all_addresses():

    conn = psycopg2.connect(
        dbname="BloodBankMS",
        user="postgres",
        password="postgres",
        host="localhost",
        port="5432"
    )

    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            a.Aadhar_number, 
            a.D_no, 
            a.Street_Name, 
            a.City, 
            a.State, 
            p.Name
        FROM Address a
        JOIN Person p ON a.Aadhar_number = p.Aadhar_number
    """)
    addresses = cursor.fetchall()
    cursor.close()
    
    print(addresses)  # Debug print to verify data
    
    return [
        {
            'aadhar': row[0],
            'd_no': row[1],
            'streetName': row[2],
            'city': row[3],
            'state': row[4],
            'name': row[5]
        }
        for row in addresses
    ]

def get_all_donors():
    conn = psycopg2.connect(
        dbname="BloodBankMS",
        user="postgres",
        password="postgres",
        host="localhost",
        port="5432"
    )
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT d.Aadhar_number, p.Name, d.Last_Donation_Date, d.Total_Units, p.Blood_Type
        FROM Donor d
        JOIN Person p ON d.Aadhar_number = p.Aadhar_number
    """)
    donors = cursor.fetchall()
    conn.close()
    
    return [
        {
            'aadhar': row[0],
            'name': row[1],
            'lastDonationDate': row[2],
            'totalUnits': row[3] if row[3] is not None else 0,
            'bloodType': row[4]
        }
        for row in donors
    ]

def get_all_recipients():
    conn = psycopg2.connect(
        dbname="BloodBankMS",
        user="postgres",
        password="postgres",
        host="localhost",
        port="5432"
    )
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT r.Aadhar_number, p.Name, r.Quantity_Required, r.blood_type 
        FROM Recipient r
        JOIN Person p ON r.Aadhar_number = p.Aadhar_number
    """)
    recipients = cursor.fetchall()
    conn.close()
    
    return [
        {
            'aadhar': row[0],
            'name': row[1],
            'quantityRequired': row[2],
            'bloodType': row[3]
        }
        for row in recipients
    ]

def get_all_branches():
    conn = psycopg2.connect(
        dbname="BloodBankMS",
        user="postgres",
        password="postgres",
        host="localhost",
        port="5432"
    )
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT Branch_ID, Location, Inauguration_Date, Storage_Capacity FROM Branch
    """)
    branches = cursor.fetchall()
    conn.close()
    
    return [
        {
            'branchId': row[0],
            'location': row[1],
            'inaugurationDate': row[2],
            'storageCapacity': row[3]
        }
        for row in branches
    ]

def get_all_transactions():
    conn = psycopg2.connect(
        dbname="BloodBankMS",
        user="postgres",
        password="postgres",
        host="localhost",
        port="5432"
    )
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            t.Donation_ID,
            pd.Name as donor_name,
            pr.Name as recipient_name,
            t.Donation_Date,
            t.Payment_ID,
            t.Amount,
            t.Blood_ID
        FROM Transactions t
        LEFT JOIN Donor d ON t.Donor_ID = d.Donor_ID
        LEFT JOIN Person pd ON d.Aadhar_number = pd.Aadhar_number
        LEFT JOIN Recipient r ON t.Recipient_ID = r.Recipient_ID
        LEFT JOIN Person pr ON r.Aadhar_number = pr.Aadhar_number
        ORDER BY t.Donation_ID DESC
    """)
    transactions = cursor.fetchall()
    conn.close()
    
    return [
        {
            'donationId': row[0],
            'donorName': row[1] if row[1] else 'N/A',
            'recipientName': row[2] if row[2] else 'N/A',
            'donationDate': row[3].strftime('%Y-%m-%d') if row[3] else '',
            'paymentId': row[4] if row[4] else 'N/A',
            'amount': float(row[5]) if row[5] else 0.0,
            'bloodId': row[6] if row[6] else 'N/A'
        }
        for row in transactions
    ]

def calculate_age(dob):
    from datetime import date
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

def get_all_blood_details():
    conn = psycopg2.connect(
        dbname="BloodBankMS",
        user="postgres",
        password="postgres",
        host="localhost",
        port="5432"
    )
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT Blood_ID, Blood_Type, Collection_Date, Expiry_Date 
        FROM Blood_Management
        ORDER BY Expiry_Date ASC
    """)
    blood_details = cursor.fetchall()
    conn.close()
    
    return [
        {
            'bloodId': row[0],
            'bloodType': row[1],
            'collectionDate': row[2].strftime('%Y-%m-%d') if row[2] else '',
            'expiryDate': row[3].strftime('%Y-%m-%d') if row[3] else ''
        }
        for row in blood_details
    ]
