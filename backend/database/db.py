import pymysql
from pymysql.cursors import DictCursor
from backend.config import Config
import logging

logger = logging.getLogger(__name__)

class DatabaseConnection:
    def __init__(self):
        self.config = {
            'host': Config.DB_HOST,
            'user': Config.DB_USER,
            'password': Config.DB_PASSWORD,
            'database': Config.DB_NAME,
            'port': Config.DB_PORT,
            'charset': 'utf8mb4',
            'cursorclass': DictCursor,
            'autocommit': False
        }
        self.connection = None

    def get_connection(self):
        """Get database connection with connection pooling"""
        try:
            if not self.connection or not self.connection.open:
                self.connection = pymysql.connect(**self.config)
            return self.connection
        except pymysql.Error as e:
            logger.error(f"Database connection error: {e}")
            raise

    def execute_query(self, query, params=None, fetch=False, many=False):
        """
        Execute a query with optional parameters

        Args:
            query (str): SQL query
            params (tuple or dict): Query parameters
            fetch (bool): Whether to fetch results
            many (bool): Whether to fetch many results

        Returns:
            dict: Result with success status and data/error
        """
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            cursor = connection.cursor()

            cursor.execute(query, params or ())

            if fetch:
                if many:
                    result = cursor.fetchall()
                else:
                    result = cursor.fetchone()
            else:
                connection.commit()
                result = {'affected_rows': cursor.rowcount, 'last_insert_id': cursor.lastrowid}

            return {'success': True, 'data': result}

        except pymysql.Error as e:
            if connection:
                connection.rollback()
            logger.error(f"Query execution error: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            if cursor:
                cursor.close()

    def execute_many(self, query, params_list):
        """
        Execute multiple queries with different parameters

        Args:
            query (str): SQL query
            params_list (list): List of parameter tuples/dicts

        Returns:
            dict: Result with success status and affected rows
        """
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            cursor = connection.cursor()

            cursor.executemany(query, params_list)
            connection.commit()

            return {'success': True, 'data': {'affected_rows': cursor.rowcount}}

        except pymysql.Error as e:
            if connection:
                connection.rollback()
            logger.error(f"Batch query execution error: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            if cursor:
                cursor.close()

    def close_connection(self):
        """Close database connection"""
        if self.connection and self.connection.open:
            self.connection.close()

# Global database instance
db = DatabaseConnection()

def get_db():
    """Get database instance"""
    return db

def execute_query(query, params=None, fetch=False, many=False):
    """Convenience function to execute queries"""
    return db.execute_query(query, params, fetch, many)

def execute_many(query, params_list):
    """Convenience function to execute multiple queries"""
    return db.execute_many(query, params_list)
