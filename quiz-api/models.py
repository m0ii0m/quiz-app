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
            id          = None,  # attribué par SQLite à l'insertion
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

    def to_dict(self, include_correct=True):
        pairs = [(self.text_1, self.is_correct_1), (self.text_2, self.is_correct_2)]
        if self.text_3 is not None:
            pairs.append((self.text_3, self.is_correct_3))
        if self.text_4 is not None:
            pairs.append((self.text_4, self.is_correct_4))

        possible_answers = [
            {"text": text, "isCorrect": is_correct} if include_correct else {"text": text}
            for text, is_correct in pairs
        ]

        return {
            "question_id": self.question_id,
            "possibleAnswers": possible_answers
        }

    def get_correct_answer_index(self):
        if self.is_correct_1:
            return 1
        elif self.is_correct_2:
            return 2
        elif self.is_correct_3:
            return 3
        elif self.is_correct_4:
            return 4
        else:
            return None

class Participation:
    MAX_PLAYER_NAME_LENGTH = 30

    def __init__(self, player_name: str, score: int):
        self.player_name = player_name
        self.score = score

    @classmethod
    def from_payload(cls, payload: dict, total_questions: int, correct_answers: list):
        if not isinstance(payload, dict):
            raise ValueError("Invalid payload.")

        player_name = payload.get("playerName")
        if not isinstance(player_name, str):
            raise ValueError("playerName is required.")
        player_name = player_name.strip()
        if not 1 <= len(player_name) <= cls.MAX_PLAYER_NAME_LENGTH:
            raise ValueError(f"playerName must be between 1 and {cls.MAX_PLAYER_NAME_LENGTH} characters.")
        if not player_name.isprintable():
            raise ValueError("playerName contains invalid characters.")

        answers = payload.get("answers")
        if not isinstance(answers, list) or len(answers) != total_questions:
            raise ValueError("The number of answers does not match the total number of questions.")
        if any(type(answer) is not int or not 1 <= answer <= 4 for answer in answers):
            raise ValueError("Each answer must be an integer between 1 and 4.")

        score = sum(1 for i, answer in enumerate(answers) if i < len(correct_answers) and answer == correct_answers[i])

        return cls(
            player_name=player_name,
            score=score
        )

    @classmethod
    def from_row(cls, raw: tuple):
        return cls(
            player_name=raw[0],
            score=raw[1]
        )

    def to_dict(self):
        return {
            "playerName": self.player_name,
            "score": self.score
        }
