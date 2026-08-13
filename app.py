from flask import Flask, render_template, request, jsonify
import psycopg2
from psycopg2 import Error
import logging
from datetime import datetime
from database import (get_all_persons, get_all_contacts, get_all_addresses, 
                     get_all_donors, get_all_recipients, get_all_branches, 
                     get_all_transactions, update_person_details)

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from flask import send_from_directory
import os

@app.route('/favicon.ico')
def favicon():
    return send_from_directory(
        os.path.join(app.root_path, 'static'),
        'favicon.ico',
        mimetype='image/vnd.microsoft.icon'
    )


# Database connection with error handling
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

@app.route('/')
def index():
    """Home page route"""
    return render_template('index.html')

@app.route('/old')
def old_user():
    """Existing user page route"""
    return render_template('old.html')

@app.route('/details')
def details():
    """Dashboard page route"""
    return render_template('details.html')

@app.route('/new', methods=['GET', 'POST'])
def new_user():
    """New user registration route"""
    if request.method == 'GET':
        return render_template('new.html')

    elif request.method == 'POST':
        conn = get_db_connection()
        if not conn:
            return jsonify({"error": "Database connection failed"}), 500

        try:
            data = request.json
            cursor = conn.cursor()

            # Validate required fields
            required_fields = ['aadharNo', 'fullName', 'dob', 'gender', 'bloodGroup', 'phone']
            for field in required_fields:
                if not data.get(field):
                    return jsonify({"error": f"Missing required field: {field}"}), 400

            # Check if user already exists
            cursor.execute("SELECT Aadhar_number FROM Person WHERE Aadhar_number = %s", 
                         (data['aadharNo'],))
            if cursor.fetchone():
                return jsonify({"error": "User with this Aadhar number already exists"}), 400

            # Insert into Person table
            cursor.execute("""
                INSERT INTO Person (Aadhar_number, Name, Date_of_birth, Gender, Blood_Type)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                data['aadharNo'], 
                data['fullName'], 
                data['dob'], 
                data['gender'],
                data['bloodGroup']
            ))

            # Insert into Contact table
            cursor.execute("""
                INSERT INTO Contact (Aadhar_number, Contact_Number)
                VALUES (%s, %s)
            """, (
                data['aadharNo'], 
                data['phone']
            ))

            # Insert into Address table (optional fields)
            cursor.execute("""
                INSERT INTO Address (Aadhar_number, D_no, Street_Name, City, State)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                data['aadharNo'], 
                data.get('D_no', ''), 
                data.get('Street_Name', ''), 
                data.get('City', ''), 
                data.get('State', '')
            ))

            conn.commit()
            logger.info(f"New user registered: {data['aadharNo']}")
            return jsonify({"message": "User registered successfully"}), 201

        except Error as e:
            conn.rollback()
            logger.error(f"Registration error: {e}")
            return jsonify({"error": f"Registration failed: {str(e)}"}), 400
        finally:
            if conn:
                conn.close()

@app.route('/donor', methods=['GET', 'POST'])
def donate():
    """Blood donation route"""
    if request.method == 'GET':
        return render_template('donor.html')

    elif request.method == 'POST':
        conn = get_db_connection()
        if not conn:
            return jsonify({"error": "Database connection failed"}), 500

        try:
            data = request.json
            cursor = conn.cursor()

            # Validate required fields
            required_fields = ['aadhar', 'bloodType', 'donationDate']
            for field in required_fields:
                if not data.get(field):
                    return jsonify({"error": f"Missing required field: {field}"}), 400

            # Check if person exists
            cursor.execute("SELECT Aadhar_number FROM Person WHERE Aadhar_number = %s", 
                         (data['aadhar'],))
            if not cursor.fetchone():
                return jsonify({"error": "Person not found. Please register first."}), 404

            # Check if already donated recently (3 months gap)
            cursor.execute("""
                SELECT Last_Donation_Date FROM Donor 
                WHERE Aadhar_number = %s 
                ORDER BY Last_Donation_Date DESC LIMIT 1
            """, (data['aadhar'],))

            last_donation = cursor.fetchone()
            if last_donation:
                last_date = last_donation[0]
                donation_date = datetime.strptime(data['donationDate'], '%Y-%m-%d').date()
                if last_date:
                    days_diff = (donation_date - last_date).days
                    if days_diff < 90:  # 3 months = ~90 days
                        return jsonify({
                            "error": f"Must wait {90 - days_diff} more days since last donation"
                        }), 400

            # Get units value first
            units = int(data.get('units', 1))

            # Check if donor already exists
            cursor.execute("SELECT Donor_ID FROM Donor WHERE Aadhar_number = %s", (data['aadhar'],))
            existing_donor = cursor.fetchone()

            if existing_donor:
                # Update existing donor's last donation date and increment total units
                cursor.execute("""
                    UPDATE Donor 
                    SET Last_Donation_Date = %s,
                        Total_Units = COALESCE(Total_Units, 0) + %s
                    WHERE Donor_ID = %s
                    RETURNING Donor_ID
                """, (data['donationDate'], units, existing_donor[0]))
                donor_id = cursor.fetchone()[0]
            else:
                # Insert new donor
                cursor.execute("""
                    INSERT INTO Donor (Aadhar_number, Last_Donation_Date, Total_Units, Blood_Type)
                    VALUES (%s, %s, %s, %s)
                    RETURNING Donor_ID
                """, (data['aadhar'], data['donationDate'], units, data['bloodType']))
                donor_id = cursor.fetchone()[0]

            # Insert into Transactions table
            for _ in range(units):
                # Insert new blood unit
                cursor.execute("""
                    INSERT INTO Blood_Management (Blood_Type, Collection_Date, Expiry_Date, Donor_ID, Branch_ID)
                    VALUES (%s, %s, %s::DATE + INTERVAL '42 days', %s, 1)
                    RETURNING Blood_ID
                """, (data['bloodType'], data['donationDate'], data['donationDate'], donor_id))
                
                blood_id = cursor.fetchone()[0]

                # Record transaction for this unit
                cursor.execute("""
                    INSERT INTO Transactions (Donor_ID, Donation_Date, Blood_ID)
                    VALUES (%s, %s, %s)
                """, (
                    donor_id, 
                    data['donationDate'], 
                    blood_id
                ))

            conn.commit()
            logger.info(f"Blood donation recorded for: {data['aadhar']}, units: {units}")
            return jsonify({"message": f"Donation of {units} unit(s) recorded successfully"}), 201

        except Error as e:
            conn.rollback()
            logger.error(f"Donation error: {e}")
            return jsonify({"error": f"Donation scheduling failed: {str(e)}"}), 400
        finally:
            if conn:
                conn.close()

@app.route('/receive', methods=['GET', 'POST'])
def receive():
    """Blood recipient route"""
    if request.method == 'GET':
        return render_template('recipient.html')

    elif request.method == 'POST':
        conn = get_db_connection()
        if not conn:
            return jsonify({"error": "Database connection failed"}), 500

        try:
            data = request.json
            cursor = conn.cursor()

            # Validate required fields
            required_fields = ['aadhar', 'bloodType', 'donationDate', 'units']
            for field in required_fields:
                if not data.get(field):
                    return jsonify({"error": f"Missing required field: {field}"}), 400

            units = int(data['units'])
            if units < 1:
                return jsonify({"error": "Units must be at least 1"}), 400

            # Check if person exists
            cursor.execute("SELECT Aadhar_number FROM Person WHERE Aadhar_number = %s",
                         (data['aadhar'],))
            if not cursor.fetchone():
                return jsonify({"error": "Person not found. Please register first."}), 404

            # Check blood availability (count rows instead of using Quantity column)
            cursor.execute("""
                SELECT COUNT(*) FROM Blood_Management
                WHERE Blood_Type = %s
            """, (data['bloodType'],))

            available_units = cursor.fetchone()[0]
            # Allow request even if insufficient stock
            # if available_units < units:
            #     return jsonify({"error": f"Sorry, only {available_units} units of {data['bloodType']} blood are available"}), 404

            # Calculate amount
            blood_prices = {
                'O-': 5000,
                'O+': 4000,
                'A-': 3500,
                'A+': 3000,
                'B-': 3500,
                'B+': 3000,
                'AB-': 2500,
                'AB+': 2000
            }
            amount_per_unit = blood_prices.get(data['bloodType'], 0)
            total_amount = amount_per_unit * units

            # Generate random Payment_ID
            import random
            payment_id = random.randint(100000, 999999)

            # Insert into Recipient table
            cursor.execute("""
                INSERT INTO Recipient (Aadhar_number, Quantity_Required, blood_type)
                VALUES (%s, %s, %s)
                RETURNING Recipient_ID
            """, (data['aadhar'], units, data['bloodType']))

            recipient_id = cursor.fetchone()[0]

            # Insert into Transactions table
            cursor.execute("""
                INSERT INTO Transactions (Recipient_ID, Donation_Date, Blood_ID, Amount, Payment_ID)
                VALUES (%s, %s,
                    (SELECT Blood_ID FROM Blood_Management WHERE Blood_Type = %s LIMIT 1),
                    %s, %s)
            """, (
                recipient_id,
                data['donationDate'],
                data['bloodType'],
                total_amount,
                payment_id
            ))

            # Delete blood units (reduce by units)
            cursor.execute("""
                DELETE FROM Blood_Management
                WHERE Blood_ID IN (
                    SELECT Blood_ID FROM Blood_Management
                    WHERE Blood_Type = %s
                    ORDER BY Expiry_Date ASC
                    LIMIT %s
                )
            """, (data['bloodType'], units))

            conn.commit()
            logger.info(f"Blood request recorded for: {data['aadhar']}, units: {units}, amount: {total_amount}, payment_id: {payment_id}")
            return jsonify({"message": f"Blood request submitted successfully. Total amount: ₹{total_amount}, Payment ID: {payment_id}"}), 201

        except Error as e:
            conn.rollback()
            logger.error(f"Blood request error: {e}")
            return jsonify({"error": f"Blood request failed: {str(e)}"}), 400
        finally:
            if conn:
                conn.close()

# API endpoints for dashboard data
@app.route('/total_persons')
def total_persons():
    """Get all persons data"""
    try:
        persons = get_all_persons()
        return jsonify(persons)
    except Exception as e:
        logger.error(f"Error fetching persons: {e}")
        return jsonify({"error": "Failed to fetch persons data"}), 500

@app.route('/contacts')
def contacts():
    """Get all contacts data"""
    try:
        contacts = get_all_contacts()
        return jsonify(contacts)
    except Exception as e:
        logger.error(f"Error fetching contacts: {e}")
        return jsonify({"error": "Failed to fetch contacts data"}), 500

@app.route('/addresses')
def addresses():
    """Get all addresses data"""
    try:
        addresses = get_all_addresses()
        return jsonify(addresses)
    except Exception as e:
        logger.error(f"Error fetching addresses: {e}")
        return jsonify({"error": "Failed to fetch addresses data"}), 500

@app.route('/donors')
def donors():
    """Get all donors data"""
    try:
        donors = get_all_donors()
        return jsonify(donors)
    except Exception as e:
        logger.error(f"Error fetching donors: {e}")
        return jsonify({"error": "Failed to fetch donors data"}), 500

@app.route('/recipients')
def recipients():
    """Get all recipients data"""
    try:
        recipients = get_all_recipients()
        return jsonify(recipients)
    except Exception as e:
        logger.error(f"Error fetching recipients: {e}")
        return jsonify({"error": "Failed to fetch recipients data"}), 500

@app.route('/branches')
def branches():
    """Get all branches data"""
    try:
        branches = get_all_branches()
        return jsonify(branches)
    except Exception as e:
        logger.error(f"Error fetching branches: {e}")
        return jsonify({"error": "Failed to fetch branches data"}), 500

@app.route('/transactions')
def transactions():
    """Get all transactions data"""
    try:
        transactions = get_all_transactions()
        return jsonify(transactions)
    except Exception as e:
        logger.error(f"Error fetching transactions: {e}")
        return jsonify({"error": "Failed to fetch transactions data"}), 500

@app.route('/blood_details')
def blood_details():
    """Get all blood stock details"""
    try:
        from database import get_all_blood_details
        blood_data = get_all_blood_details()
        return jsonify(blood_data)
    except Exception as e:
        logger.error(f"Error fetching blood details: {e}")
        return jsonify({"error": "Failed to fetch blood details"}), 500

@app.route('/delete_person/<aadhar>', methods=['DELETE'])
def delete_person(aadhar):
    """Delete a person and all related data with cascading deletes"""
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = conn.cursor()

        # Check if person exists
        cursor.execute("SELECT Aadhar_number FROM Person WHERE Aadhar_number = %s", (aadhar,))
        if not cursor.fetchone():
            return jsonify({"error": "Person not found"}), 404

        # Delete Transactions linked to Donor
        cursor.execute("""
            DELETE FROM Transactions
            WHERE Donor_ID IN (
                SELECT Donor_ID FROM Donor WHERE Aadhar_number = %s
            )
        """, (aadhar,))

        # Delete Transactions linked to Recipient
        cursor.execute("""
            DELETE FROM Transactions
            WHERE Recipient_ID IN (
                SELECT Recipient_ID FROM Recipient WHERE Aadhar_number = %s
            )
        """, (aadhar,))

        # Delete Donor
        cursor.execute("DELETE FROM Donor WHERE Aadhar_number = %s", (aadhar,))

        # Delete Recipient
        cursor.execute("DELETE FROM Recipient WHERE Aadhar_number = %s", (aadhar,))

        # Delete Contact
        cursor.execute("DELETE FROM Contact WHERE Aadhar_number = %s", (aadhar,))

        # Delete Address
        cursor.execute("DELETE FROM Address WHERE Aadhar_number = %s", (aadhar,))

        # Finally, delete Person
        cursor.execute("DELETE FROM Person WHERE Aadhar_number = %s", (aadhar,))

        conn.commit()
        logger.info(f"Person and related data deleted: {aadhar}")
        return jsonify({"message": "Person deleted successfully"}), 200

    except Error as e:
        conn.rollback()
        logger.error(f"Deletion error: {e}")
        return jsonify({"error": f"Deletion failed: {str(e)}"}), 400
    finally:
        if conn:
            conn.close()

@app.route('/update_person/<aadhar>', methods=['PUT'])
def update_person(aadhar):
    """Update person details"""
    try:
        data = request.json
        required_fields = ['name', 'dob', 'gender', 'bloodType']
        for field in required_fields:
            if not data.get(field):
                return jsonify({"error": f"Missing required field: {field}"}), 400

        if update_person_details(aadhar, data):
            return jsonify({"message": "Person details updated successfully"}), 200
        else:
            return jsonify({"error": "Failed to update person details"}), 500
    except Exception as e:
        logger.error(f"Update error: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
