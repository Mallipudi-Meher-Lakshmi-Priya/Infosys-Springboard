import streamlit as st
import mysql.connector
from mysql.connector import Error
import bcrypt 
DB_CONFIG = {
    'host': 'localhost',      
    'database': 'toonify_db', 
    'user': 'root',   
    'password': ''    
}
def create_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        st.error(f"Error connecting to MySQL Server. Please check credentials: {e}")
        return None

def setup_database_and_table():
    try:
        temp_config = {k: v for k, v in DB_CONFIG.items() if k != 'database'}
        conn = mysql.connector.connect(**temp_config)
        cursor = conn.cursor()
    except Error as e:
        st.error(f"FATAL: Cannot connect to MySQL Server to initialize the DB. Error: {e}")
        return
    try:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        conn.database = DB_CONFIG['database']
    except Error as e:
        conn.close()
        return
    try:
        users_table_query = """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(255) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL
        )
        """
        cursor.execute(users_table_query)
    except Error as e:
        st.error(f"Error creating 'users' table: {e}")
    finally:
        cursor.close()
        conn.close()
def initialize_database():
    setup_database_and_table()
def register_user(username, password):
    if not username or not password or len(password) < 6:
        st.error("Username or Password too short (min 6 characters).")
        return False       
    conn = create_db_connection()
    if conn is None: return False
    cursor = conn.cursor()
    try:
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(password_bytes, salt).decode('utf-8')
        insert_query = "INSERT INTO users (username, password_hash) VALUES (%s, %s)"
        cursor.execute(insert_query, (username, hashed_password))
        conn.commit()
        return True
    except mysql.connector.errors.IntegrityError:
        st.error("Username already exists. Please choose another.")
        return False
    except Error as e:
        st.error(f"Database error during registration.")
        return False
    finally:
        cursor.close()
        conn.close()

def authenticate_user(username, password):
    conn = create_db_connection()
    if conn is None: return False
    cursor = conn.cursor()
    try:
        select_query = "SELECT password_hash FROM users WHERE username = %s"
        cursor.execute(select_query, (username,))
        result = cursor.fetchone() 
        if result:
            password_hash = result[0].encode('utf-8')
            password_bytes = password.encode('utf-8')  
            if bcrypt.checkpw(password_bytes, password_hash):
                return True
        return False 
    except Error as e:
        st.error(f"Database error during authentication.")
        return False
    finally:
        cursor.close()
        conn.close()