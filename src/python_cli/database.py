"""
Database Connection (`database.py`)

This file contains the `DATABASE` class, which manages the PostgreSQL database connection and query execution.

**Key functionalities:**
- Establishes a connection to the PostgreSQL database using `psycopg2`.
- Creates a database cursor to execute SQL queries.
- `fetch()`: Executes SELECT queries and retrieves all returned records.
- `execute()`: Executes SQL commands and commits changes to the database.
- `close()`: Closes the database cursor and connection.

This module centralizes database operations, making database interactions reusable and keeping the application modular.
"""

import psycopg2 as pg;

class DATABASE:
    def __init__( self, database, user, password):
        self.conn = pg.connect(
            database=database,
            user=user,
            password=password
        )
        self.cur = self.conn.cursor()
    
    def fetch(self, query):
        self.cur.execute(query)
        return self.cur.fetchall()
    
    def execute(self, query):
        self.cur.execute(query)
        self.conn.commit()
        
    def close(self):
        self.cur.close()
        self.conn.close()
    
    
        
        
        
        
