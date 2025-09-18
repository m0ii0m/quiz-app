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

def insert_question_and_answers(db_connection, question, answers):
    try:
        cursor = db_connection.cursor()
        cursor.execute("BEGIN TRANSACTION;")
        cursor.execute(
            "INSERT INTO Question (id, text, title, image, position) VALUES (?, ?, ?, ?, ?)",
            (question.id, question.text, question.title, question.image, question.position)
        )
        cursor.execute(
            "INSERT INTO Answer (question_id, text_1, is_correct_1, text_2, is_correct_2, text_3, is_correct_3, text_4, is_correct_4) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",

            (question.id, answers.text_1, answers.is_correct_1, answers.text_2, answers.is_correct_2, answers.text_3, answers.is_correct_3, answers.text_4, answers.is_correct_4)
        )
        db_connection.commit()
        return question.id

    except sqlite3.Error as e:
        print(f"Error during transaction: {e}")
        db_connection.rollback()
        return None