class Question:
    def __init__(self, id: int, title: str, image: str, text: str, position: int):
        self.id = id
        self.title = title
        self.image = image
        self.text = text
        self.position = position

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "image": self.image,
            "text": self.text,
            "position": self.position
        }

class Answer:
    def __init__(self, question_id, text_1, is_correct_1, text_2, is_correct_2, text_3, is_correct_3, text_4, is_correct_4):
        self.question_id    = question_id
        self.text_1         = text_1
        self.is_correct_1   = is_correct_1
        self.text_2         = text_2
        self.is_correct_2   = is_correct_2
        self.text_3         = text_3
        self.is_correct_3   = is_correct_3
        self.text_4         = text_4
        self.is_correct_4   = is_correct_4

    def to_dict(self):
        return {
            "question_id": self.question_id,
            "possibleAnswers": [
                {"text": self.text_1, "isCorrect": self.is_correct_1},
                {"text": self.text_2, "isCorrect": self.is_correct_2},
                {"text": self.text_3, "isCorrect": self.is_correct_3},
                {"text": self.text_4, "isCorrect": self.is_correct_4}
            ]
        }
