import streamlit as st
import mysql.connector
from datetime import datetime, timedelta
import random

# Database Connection
def create_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="newpassword",  # Replace with your password  c99@chapra
        database="courier_management"  # Replace with your database name
    )

# Authentication Function for Admin Login
def authenticate_admin(username, password):
    conn = create_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Admins WHERE username = %s AND password = %s", (username, password))
    user = cursor.fetchone()
    conn.close()
    return user

# Customer Courier Registration with Customer ID Generation
def customer_registration():
    st.title("Courier Management - Customer Courier Registration")
    name = st.text_input("Your Name")
    email = st.text_input("Email")
    phone = st.text_input("Phone Number")
    pickup_address = st.text_area("Pickup Address")
    delivery_address = st.text_area("Delivery Address")
    package_description = st.text_area("Package Description")
    
    if st.button("Register Courier"):
        conn = create_connection()
        cursor = conn.cursor()

        # Insert customer details into the Customers table
        try:
            cursor.execute("""
                INSERT INTO Customers (name, email, phone) 
                VALUES (%s, %s, %s)
            """, (name, email, phone))
            conn.commit()

            # Get the generated customer_id (assuming it's an auto-increment field)
            customer_id = cursor.lastrowid

            # Now insert the courier request with the customer_id
            cursor.execute("""
                INSERT INTO CourierRequests (customer_id, pickup_address, delivery_address, package_description, status)
                VALUES (%s, %s, %s, %s, 'Pending')
            """, (customer_id, pickup_address, delivery_address, package_description))
            conn.commit()

            st.success(f"Courier registered successfully! Customer ID: {customer_id}")
        except Exception as e:
            st.error(f"An error occurred: {e}")
        finally:
            conn.close()

# Admin Portal - Manage Courier Requests
def admin_dashboard():
    if 'admin' not in st.session_state or st.session_state['admin'] is None:
        st.warning("You must log in as an admin first.")
        return
    
    st.sidebar.title("Admin Dashboard")
    st.sidebar.write(f"Welcome, {st.session_state['admin']['username']}")

    choice = st.sidebar.selectbox("Select Option", ["Manage Courier Requests", "Manage Scheduled Couriers", "Customer Info", "Logout"])

    if choice == "Manage Courier Requests":
        st.title("Manage Courier Requests")

        # Connect to the database
        conn = create_connection()
        cursor = conn.cursor(dictionary=True)

        # SQL Query to fetch pending requests
        cursor.execute("""
            SELECT r.id, c.name, r.pickup_address, r.delivery_address, r.package_description, r.status
            FROM CourierRequests r
            JOIN Customers c ON r.customer_id = c.id
            WHERE r.status = 'Pending'
        """)
        pending_requests = cursor.fetchall()
        conn.close()

        if pending_requests:
            for request in pending_requests:
                st.write("Request ID:", request['id'])
                st.write("Customer:", request['name'])
                st.write("Pickup Address:", request['pickup_address'])
                st.write("Delivery Address:", request['delivery_address'])
                st.write("Package Description:", request['package_description'])
                st.write("Status:", request['status'])

                # Button to mark as "Scheduled"
                if st.button(f"Mark as Scheduled - {request['id']}"):
                    conn = create_connection()
                    cursor = conn.cursor()

                    scheduled_date = datetime.now().strftime('%Y-%m-%d')
                    estimated_delivery_date = (datetime.now() + timedelta(days=random.randint(1, 7))).strftime('%Y-%m-%d')

                    # Update CourierRequests table
                    cursor.execute("""
                        UPDATE CourierRequests
                        SET status = 'Scheduled', scheduled_date = %s, estimated_delivery_date = %s
                        WHERE id = %s
                    """, (scheduled_date, estimated_delivery_date, request['id']))

                    # Insert into CourierUpdatesLog table
                    update_description = f"Courier scheduled. Estimated delivery date: {estimated_delivery_date}"
                    cursor.execute("""
                        INSERT INTO CourierUpdatesLog (update_description)
                        VALUES (%s)
                    """, (update_description,))

                    conn.commit()
                    conn.close()

                    st.success(f"Courier ID {request['id']} scheduled with estimated delivery date: {estimated_delivery_date}")
                    st.rerun()  # Refresh the page to show updated data
        else:
            st.write("No pending courier requests.")

    elif choice == "Manage Scheduled Couriers":
        st.title("Manage Scheduled Couriers")

        # Connect to the database
        conn = create_connection()
        cursor = conn.cursor(dictionary=True)

        # SQL Query to fetch scheduled couriers
        cursor.execute("""
            SELECT r.id, c.name, r.pickup_address, r.delivery_address, r.package_description, r.scheduled_date, r.estimated_delivery_date
            FROM CourierRequests r
            JOIN Customers c ON r.customer_id = c.id
            WHERE r.status = 'Scheduled'
        """)
        scheduled_requests = cursor.fetchall()
        conn.close()

        if scheduled_requests:
            for request in scheduled_requests:
                st.write("Request ID:", request['id'])
                st.write("Customer:", request['name'])
                st.write("Pickup Address:", request['pickup_address'])
                st.write("Delivery Address:", request['delivery_address'])
                st.write("Package Description:", request['package_description'])
                st.write("Scheduled Date:", request['scheduled_date'])
                st.write("Estimated Delivery Date:", request['estimated_delivery_date'])

                # Button to mark as "Rescheduled"
                if st.button(f"Reschedule - {request['id']}"):
                    conn = create_connection()
                    cursor = conn.cursor()

                    # Update the scheduled date and estimated delivery date
                    new_scheduled_date = datetime.now().strftime('%Y-%m-%d')
                    new_estimated_delivery_date = (datetime.now() + timedelta(days=random.randint(1, 7))).strftime('%Y-%m-%d')

                    # Update CourierRequests table
                    cursor.execute("""
                        UPDATE CourierRequests
                        SET scheduled_date = %s, estimated_delivery_date = %s
                        WHERE id = %s
                    """, (new_scheduled_date, new_estimated_delivery_date, request['id']))

                    # Insert into CourierUpdatesLog table
                    update_description = f"Courier rescheduled. New estimated delivery date: {new_estimated_delivery_date}"
                    cursor.execute("""
                        INSERT INTO CourierUpdatesLog (update_description)
                        VALUES (%s)
                    """, (update_description,))

                    conn.commit()
                    conn.close()

                    st.success(f"Courier ID {request['id']} rescheduled with new estimated delivery date: {new_estimated_delivery_date}")
                    st.rerun()  # Refresh the page to show updated data
        else:
            st.write("No scheduled couriers available.")

    elif choice == "Customer Info":
        st.title("Customer Info - Pending Requests")
        customer_name = st.text_input("Customer Name")

        if st.button("Get Pending Requests for Customer"):
            if customer_name.strip() == "":
                st.warning("Please enter a valid customer name.")
            else:
                conn = create_connection()
                cursor = conn.cursor(dictionary=True)

                # SQL Query to fetch pending requests for the specified customer
                cursor.execute("""
                    SELECT c.name, COUNT(r.id) AS pending_requests
                    FROM Customers c
                    LEFT JOIN CourierRequests r ON c.id = r.customer_id
                    WHERE c.name = %s AND r.status = 'Pending'
                    GROUP BY c.name
                """, (customer_name,))
                result = cursor.fetchone()
                conn.close()

                if result and result['pending_requests'] > 0:
                    st.write(f"Customer: {result['name']}")
                    st.write(f"Pending Courier Requests: {result['pending_requests']}")
                else:
                    st.write(f"No pending courier requests for {customer_name}.")

    elif choice == "Logout":
        logout()


# Function to handle logout
def logout():
    st.session_state['admin'] = None  # Clear the admin session
    st.success("Logged out successfully!")
    st.rerun()  # Refresh the page to redirect to login

# Admin Login Page
def login_page():
    st.title("Courier Management System - Admin Login")
    username = st.text_input("Admin Username")
    password = st.text_input("Password", type="password")
    
    if st.button("Login"):
        user = authenticate_admin(username, password)
        if user:
            st.session_state['admin'] = user
            st.success("Logged in successfully!")
            st.rerun()  # Refresh the page to redirect to the dashboard
        else:
            st.error("Invalid credentials")

# Main Function to control the app flow
def main():
    if 'admin' in st.session_state and st.session_state['admin'] is not None:
        admin_dashboard()  # Show the admin dashboard
    else:
        st.sidebar.title("Welcome to Courier Management")
        role = st.sidebar.selectbox("Select Role", ["Customer", "Admin"])
        
        if role == "Customer":
            customer_registration()  # Show the customer registration form
    
        elif role == "Admin":
            login_page()  # Show the admin login page

if __name__ == "__main__":
    main()
