# Table Questions  avec un id, title, image, texte, position
# Table Answers avec un id, question_id, answer_text, is_correct
class Question:
    def __init__(self, id, title, image, text, position):
        self.id = id
        self.title = title
        self.image = image
        self.text = text
        self.position = position

class Answer:
    def __init__(self, id, question_id, answer_text, is_correct):
        self.id = id
        self.question_id = question_id
        self.answer_text = answer_text
        self.is_correct = is_correct