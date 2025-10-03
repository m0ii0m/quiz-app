from datetime import datetime


class Question:
    def __init__(self, id: int, title: str, image: str, text: str, position: int):
        self.id       = id
        self.title    = title
        self.image    = image
        self.text     = text
        self.position = position

    @classmethod
    def from_payload(cls, payload: dict):
        return cls(
            id          = int(datetime.now().strftime("%Y%m%d%H%M%S")),
            title       = payload.get("title"),
            image       = payload.get("image"),
            text        = payload.get("text"),
            position    = payload.get("position")
        )

    @classmethod
    def from_row(cls, raw: tuple):
        return cls(
            id       = raw[0],
            text     = raw[1],
            title    = raw[2],
            image    = raw[3],
            position = raw[4]
        )

    def to_dict(self):
        return {
            "id"      : self.id,
            "title"   : self.title,
            "image"   : self.image,
            "text"    : self.text,
            "position": self.position
        }

class Answers:
    def __init__(self, question_id: int, text_1: str, is_correct_1: bool, text_2: str, is_correct_2: bool, text_3: str = None, is_correct_3: bool = None, text_4: str = None, is_correct_4: bool = None):
        self.question_id    = question_id
        self.text_1         = text_1
        self.is_correct_1   = is_correct_1
        self.text_2         = text_2
        self.is_correct_2   = is_correct_2
        self.text_3         = text_3
        self.is_correct_3   = is_correct_3
        self.text_4         = text_4
        self.is_correct_4   = is_correct_4

    @classmethod
    def from_payload(cls, question_id: int, payload: dict):
        possible_answers = payload.get("possibleAnswers", [])
        return cls(
            question_id     = question_id,
            text_1          = possible_answers[0].get("text"),
            is_correct_1    = possible_answers[0].get("isCorrect"),
            text_2          = possible_answers[1].get("text"),
            is_correct_2    = possible_answers[1].get("isCorrect"),
            text_3          = possible_answers[2].get("text") if len(possible_answers) > 2 else None,
            is_correct_3    = possible_answers[2].get("isCorrect") if len(possible_answers) > 2 else None,
            text_4          = possible_answers[3].get("text") if len(possible_answers) > 3 else None,
            is_correct_4    = possible_answers[3].get("isCorrect") if len(possible_answers) > 3 else None
        )

    @classmethod
    def from_row(cls, raw: tuple):
        return cls(
            question_id = raw[0],
            text_1      = raw[5],  is_correct_1=bool(raw[6]),
            text_2      = raw[7],  is_correct_2=bool(raw[8]),
            text_3      = raw[9] if len(raw) > 9 else None,  is_correct_3=bool(raw[10]) if len(raw) > 10 else None,
            text_4      = raw[11] if len(raw) > 11 else None, is_correct_4=bool(raw[12]) if len(raw) > 12 else None
        )

    def to_dict(self):
        possible_answers = [
            {"text": self.text_1, "isCorrect": self.is_correct_1},
            {"text": self.text_2, "isCorrect": self.is_correct_2}
        ]
        if self.text_3 is not None:
            possible_answers.append({"text": self.text_3, "isCorrect": self.is_correct_3})
        if self.text_4 is not None:
            possible_answers.append({"text": self.text_4, "isCorrect": self.is_correct_4})

        return {
            "question_id": self.question_id,
            "possibleAnswers": possible_answers
        }