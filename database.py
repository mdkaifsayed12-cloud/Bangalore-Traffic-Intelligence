import streamlit as st
import mysql.connector
from mysql.connector import Error

def get_mysql_config():
    if "mysql" not in st.secrets:
        return None
    cfg = st.secrets["mysql"]
    required = ["host", "user", "password", "database"]
    if any(not cfg.get(k) for k in required):
        raise ValueError("MySQL secrets must include host, user, password and database.")
    return {
        "host": cfg["host"], "port": int(cfg.get("port", 3306)),
        "user": cfg["user"], "password": cfg["password"],
        "database": cfg["database"],
    }

def get_connection():
    config = get_mysql_config()
    if config is None:
        raise RuntimeError("MySQL is not configured. Add credentials to .streamlit/secrets.toml.")
    return mysql.connector.connect(**config)

def fetch_query(sql, params=None):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params or ())
        rows = cursor.fetchall()
        return rows
    finally:
        try:
            cursor.close()
        except Exception:
            pass
        conn.close()

def get_table_name():
    if "mysql" not in st.secrets:
        return "traffic_dataset"
    table = str(st.secrets["mysql"].get("table", "traffic_dataset"))
    if not table.replace("_", "").isalnum():
        raise ValueError("Invalid MySQL table name in secrets.")
    return f"`{table}`"
