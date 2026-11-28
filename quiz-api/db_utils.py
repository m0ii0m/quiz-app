import  os, shutil, sqlite3
from models import Answers, Question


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


def get_question_and_answers(db_connection, identifier, by_position=False):
    try:
        cursor = db_connection.cursor()
        query = (
            "SELECT q.id, q.text, q.title, q.image, q.position, "
            "a.text_1, a.is_correct_1, a.text_2, a.is_correct_2, "
            "a.text_3, a.is_correct_3, a.text_4, a.is_correct_4 "
            "FROM Question q JOIN Answers a ON q.id = a.question_id "
            f"WHERE q.{'position' if by_position else 'id'} = ?"
        )
        cursor.execute(query, (identifier,))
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
            "INSERT INTO Question (text, title, image, position) VALUES (?, ?, ?, ?)",
            (question.text, question.title, question.image, question.position)
        )
        question.id = cursor.lastrowid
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


def delete_question_and_answers(db_connection, identifier):
    try:
        cursor = db_connection.cursor()
        query = "DELETE FROM Question WHERE id = ?"

        cursor.execute("SELECT id, position FROM Question WHERE id = ?", (identifier,))
        row = cursor.fetchone()
        if not row:
            print("Error: Question not found.")
            return False

        question_id, position = row

        cursor.execute("UPDATE Question SET position = position - 1 WHERE position > ?", (position,))

        cursor.execute("DELETE FROM Answers WHERE question_id = ?", (question_id,))

        cursor.execute(query, (identifier,))

        db_connection.commit()
        return True

    except sqlite3.Error as e:
        print(f"Error deleting question and answers: {e}")
        db_connection.rollback()
        return False


def update_question_and_answers(db_connection, question_id, question, answers):
    try:
        cursor = db_connection.cursor()

        total_questions = count_questions(db_connection)
        if not (1 <= question.position <= total_questions):
            print(f"Error: Invalid position {question.position}. Must be between 1 and {total_questions}.")
            return False

        cursor.execute("SELECT position FROM Question WHERE id = ?", (question_id,))
        current_position = cursor.fetchone()
        if not current_position:
            print(f"Error: Question with id {question_id} does not exist.")
            return False

        current_position = current_position[0]

        if question.position < current_position:
            cursor.execute(
                "UPDATE Question SET position = position + 1 WHERE position >= ? AND position < ?",
                (question.position, current_position),
            )
        elif question.position > current_position:
            cursor.execute(
                "UPDATE Question SET position = position - 1 WHERE position > ? AND position <= ?",
                (current_position, question.position),
            )

        cursor.execute(
            "UPDATE Question SET text = ?, title = ?, image = ?, position = ? WHERE id = ?",
            (
                question.text,
                question.title,
                question.image,
                question.position,
                question_id,
            ),
        )
        cursor.execute(
            "UPDATE Answers SET text_1 = ?, is_correct_1 = ?, text_2 = ?, is_correct_2 = ?, "
            "text_3 = ?, is_correct_3 = ?, text_4 = ?, is_correct_4 = ? WHERE question_id = ?",
            (
                answers.text_1,
                answers.is_correct_1,
                answers.text_2,
                answers.is_correct_2,
                answers.text_3,
                answers.is_correct_3,
                answers.text_4,
                answers.is_correct_4,
                question_id,
            ),
        )

        db_connection.commit()
        return True

    except sqlite3.Error as e:
        print(f"Error updating question and answers: {e}")
        db_connection.rollback()
        return False
  

def insert_participation(db_connection, participation):
    try:
        cursor = db_connection.cursor()
        cursor.execute("SELECT player_name FROM Participation WHERE player_name = ?", (participation.player_name,))
        existing = cursor.fetchone()
        if existing:
            cursor.execute(
                "UPDATE Participation SET score = ? WHERE player_name = ?",
                (participation.score, existing[0])
            )
            db_connection.commit()
            return existing[0]
        else:
            cursor.execute(
                "INSERT INTO Participation (player_name, score) VALUES (?, ?)",
                (participation.player_name, participation.score)
            )
            db_connection.commit()
            return cursor.lastrowid
    except sqlite3.Error as e:
        print(f"Error inserting/updating participation: {e}")
        db_connection.rollback()
        return None


def get_all_correct_answers(db_connection):
    try:
        cursor = db_connection.cursor()
        cursor.execute("SELECT id FROM Question ORDER BY position;")
        question_ids = cursor.fetchall()

        all_correct_answers = []
        for question_id in question_ids:
            question, answers = get_question_and_answers(db_connection, question_id[0])
            if question and answers:
                correct_answer_index = answers.get_correct_answer_index()
                all_correct_answers.append(correct_answer_index)
            else:
                print(f"No answers found for question ID {question_id[0]}")
                raise sqlite3.Error

        return all_correct_answers
    except sqlite3.Error as e:
        print(f"Error fetching all correct answers by position: {e}")
        return []


def rebuild_db_from_template(db_file, template_path="db_empty.db.save"):
    try:
        if os.path.exists(db_file):
            os.remove(db_file)
        if not os.path.exists(template_path):
            print(f"Error: template '{template_path}' not found.")
            return False
        shutil.copy(template_path, db_file)
        return True
    except Exception as e:
        print(f"Error rebuilding DB from template: {e}")
        return False