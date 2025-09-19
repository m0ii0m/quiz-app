import sqlite3
from models import Question, Answers


def close_connection(db_connection):
    if db_connection:
        db_connection.close()

def count_questions(db_connection):
    try:
        cursor = db_connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM Question;")
        result = cursor.fetchone()
        return result[0] if result else 0
    except sqlite3.Error as e:
        print(f"Error counting questions: {e}")
        return None

def create_connection(db_file):
    db_connection = None
    try:
        db_connection = sqlite3.connect(db_file)
        db_connection.isolation_level = None
        return db_connection
    except sqlite3.Error as e:
        print(e)
        return None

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
    
def get_question_and_answers_by_id(db_connection, question_id):
    try:
        cursor = db_connection.cursor()
        cursor.execute(
            "SELECT q.id, q.text, q.title, q.image, q.position, "
            "a.text_1, a.is_correct_1, a.text_2, a.is_correct_2, "
            "a.text_3, a.is_correct_3, a.text_4, a.is_correct_4 "
            "FROM Question q JOIN Answers a ON q.id = a.question_id "
            "WHERE q.id = ?",
            (question_id,)
        )
        row = cursor.fetchone()
        if row:
            return Question.from_row(row), Answers.from_row(row)
        return None, None
    except sqlite3.Error as e:
        print(f"Error fetching question and answers: {e}")
        return None, None
    
def get_questions_and_answers_by_position(db_connection, position):
    try:
        cursor = db_connection.cursor()
        cursor.execute(
            "SELECT q.id, q.text, q.title, q.image, q.position, "
            "a.text_1, a.is_correct_1, a.text_2, a.is_correct_2, "
            "a.text_3, a.is_correct_3, a.text_4, a.is_correct_4 "
            "FROM Question q JOIN Answers a ON q.id = a.question_id "
            "WHERE q.position = ?",
            (position,)
        )
        row = cursor.fetchone()
        if row:
            return Question.from_row(row), Answers.from_row(row)
        return None, None
    except sqlite3.Error as e:
        print(f"Error fetching question and answers: {e}")
        return None, None

def insert_question_and_answers(db_connection, question, answers):
    try:
        cursor = db_connection.cursor()
        cursor.execute("BEGIN TRANSACTION;")
        cursor.execute(
            "INSERT INTO Question (id, text, title, image, position) VALUES (?, ?, ?, ?, ?)",
            (question.id, question.text, question.title, question.image, question.position)
        )
        cursor.execute(
            "INSERT INTO Answers (question_id, text_1, is_correct_1, text_2, is_correct_2, text_3, is_correct_3, text_4, is_correct_4) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (question.id, answers.text_1, answers.is_correct_1, answers.text_2, answers.is_correct_2, answers.text_3, answers.is_correct_3, answers.text_4, answers.is_correct_4)
        )
        db_connection.commit()
        return question.id

    except sqlite3.Error as e:
        print(f"Error during transaction: {e}")
        db_connection.rollback()
        return None

def shift_positions(db_connection, start_position):
    try:
        cursor = db_connection.cursor()
        cursor.execute(
            "UPDATE Question SET position = position + 1 WHERE position >= ?",
            (start_position,)
        )
        db_connection.commit()
        return True
    except sqlite3.Error as e:
        print(f"Error shifting positions: {e}")
        db_connection.rollback()
        return False