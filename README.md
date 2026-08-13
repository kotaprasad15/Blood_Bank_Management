# Blood Bank Management System

A Flask web application for registering people, recording blood donations and requests, and viewing blood-bank records such as donors, recipients, inventory, branches, and transactions.

## Features

- Register people with contact and address details
- Record blood donations and add collected units to inventory
- Request blood and calculate the amount by blood type
- Enforce a 90-day gap between donations for an existing donor
- View and manage people, contacts, donors, recipients, branches, blood stock, and transactions from the dashboard
- Update or delete registered people and their related records

## Tech stack

- Python and Flask
- PostgreSQL
- psycopg2
- HTML, CSS, JavaScript, and Jinja templates

## Prerequisites

- Python 3.10 or later
- PostgreSQL running locally
- A PostgreSQL user with permission to create and use the `BloodBankMS` database

## Setup

1. Create a PostgreSQL database named `BloodBankMS`.

   ```sql
   CREATE DATABASE "BloodBankMS";
   ```

2. Load the schema from the project root.

   ```powershell
   psql -U postgres -d BloodBankMS -f .\BloodBankMS.sql
   ```

3. Add an initial branch. Donations are assigned to branch ID `1`, so at least one branch must exist before recording a donation.

   ```sql
   INSERT INTO Branch (Location, Inauguration_Date, Storage_Capacity)
   VALUES ('Main Branch', CURRENT_DATE, 1000);
   ```

4. Create and activate a virtual environment, then install the dependencies.

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install Flask psycopg2-binary
   ```

5. Update the PostgreSQL connection settings in `app.py` and `database.py` if your local credentials differ from the defaults:

   ```python
   dbname="BloodBankMS"
   user="postgres"
   password="postgres"
   host="localhost"
   port="5432"
   ```

6. Start the application.

   ```powershell
   python app.py
   ```

   Open <http://localhost:5000> in your browser.

## Application routes

| Route | Methods | Purpose |
| --- | --- | --- |
| `/` | GET | Home page |
| `/new` | GET, POST | Register a person |
| `/donor` | GET, POST | Record a blood donation |
| `/receive` | GET, POST | Submit a blood request |
| `/details` | GET | Dashboard |
| `/total_persons`, `/contacts`, `/addresses` | GET | Person, contact, and address data |
| `/donors`, `/recipients`, `/branches` | GET | Donor, recipient, and branch data |
| `/transactions`, `/blood_details` | GET | Transaction and inventory data |
| `/update_person/<aadhar>` | PUT | Update a person's details |
| `/delete_person/<aadhar>` | DELETE | Delete a person and related records |

## Project structure

```text
app.py             Flask application and routes
database.py        Database query and update helpers
BloodBankMS.sql    PostgreSQL schema
templates/         Jinja HTML templates
static/            CSS and JavaScript assets
fix/               Utility and maintenance scripts
```

## Notes

- This project is configured for local PostgreSQL development; do not use the hard-coded development password in production.
- The application runs Flask with `debug=True` by default. Disable debug mode before deployment.
