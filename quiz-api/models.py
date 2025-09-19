from datetime import datetime


class Question:
    def __init__(self, payload: dict):
        self.id         = int(datetime.now().strftime("%Y%m%d%H%M%S"))
        self.title      = payload.get("title")
        self.image      = payload.get("image")
        self.text       = payload.get("text")
        self.position   = payload.get("position")

    def to_dict(self):
        return {
            "id"      : self.id,
            "title"   : self.title,
            "image"   : self.image,
            "text"    : self.text,
            "position": self.position
        }

class Answers:
    def __init__(self, question_id: int, payload: dict):
        self.question_id    = question_id
        self.text_1         = payload.get("possibleAnswers")[0].get("text")
        self.is_correct_1   = payload.get("possibleAnswers")[0].get("isCorrect")
        self.text_2         = payload.get("possibleAnswers")[1].get("text")
        self.is_correct_2   = payload.get("possibleAnswers")[1].get("isCorrect")
        self.text_3         = payload.get("possibleAnswers")[2].get("text")
        self.is_correct_3   = payload.get("possibleAnswers")[2].get("isCorrect")
        self.text_4         = payload.get("possibleAnswers")[3].get("text")
        self.is_correct_4   = payload.get("possibleAnswers")[3].get("isCorrect")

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
