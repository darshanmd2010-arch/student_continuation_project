import os
import pymysql
from pymysql.cursors import DictCursor
import logging
from config import Config

logger = logging.getLogger(__name__)

def get_db_connection():
    """Establish and return a MySQL connection using configured credentials."""
    try:
        connection = pymysql.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            charset='utf8mb4',
            cursorclass=DictCursor,
            autocommit=False
        )
        return connection
    except pymysql.err.OperationalError as e:
        if e.args[0] == 1049:  # Unknown database -> create and reconnect
            init_db()
            return pymysql.connect(
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                database=Config.DB_NAME,
                charset='utf8mb4',
                cursorclass=DictCursor,
                autocommit=False
            )
        raise

def init_db():
    """Initialize database and create tables using schema.sql."""
    schema_path = Config.BASE_DIR / 'database' / 'schema.sql'
    if not schema_path.exists():
        logger.error(f"Schema file not found at {schema_path}")
        return False
        
    with open(schema_path, 'r', encoding='utf-8') as f:
        sql_content = f.read()

    # Connect to MySQL server without database first
    conn = pymysql.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        charset='utf8mb4',
        autocommit=True
    )
    try:
        with conn.cursor() as cur:
            statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
            for stmt in statements:
                cur.execute(stmt)
        logger.info("Database and tables initialized successfully.")
        return True
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        return False
    finally:
        conn.close()

def execute_query(sql, params=None):
    """Execute INSERT/UPDATE/DELETE query and commit transaction."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            affected = cur.execute(sql, params or ())
            last_id = cur.lastrowid
        conn.commit()
        return {'affected_rows': affected, 'last_insert_id': last_id}
    except Exception as e:
        conn.rollback()
        logger.error(f"Error executing query: {e}\nSQL: {sql}\nParams: {params}")
        raise
    finally:
        conn.close()

def execute_many(sql, seq_of_params):
    """Execute batch queries with parameter tuples."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            affected = cur.executemany(sql, seq_of_params)
        conn.commit()
        return affected
    except Exception as e:
        conn.rollback()
        logger.error(f"Error executing batch query: {e}")
        raise
    finally:
        conn.close()

def fetch_all(sql, params=None):
    """Execute SELECT query and return list of dictionaries."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchall()
    finally:
        conn.close()

def fetch_one(sql, params=None):
    """Execute SELECT query and return single dictionary or None."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchone()
    finally:
        conn.close()
