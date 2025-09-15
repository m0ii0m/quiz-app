import sqlite3

def create_connection(db_file):
    db_connection = None
    try:
        db_connection = sqlite3.connect(db_file)
        db_connection.isolation_level = None
        return db_connection
    except sqlite3.Error as e:
        print(e)
        return None

def close_connection(db_connection):
    if db_connection:
        db_connection.close()


def execute_query(db_connection, query, params=()):
    cur = db_connection.cursor()
    try:
        cur.execute('begin')
        cur.execute(query, params)
        cur.execute('commit')
        return cur.lastrowid
    except sqlite3.Error as e:
        print(f"Error executing query: {e}")
        cur.execute('rollback')
        return None