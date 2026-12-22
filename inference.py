import re
from pathlib import Path

CLP_FILE = Path(__file__).resolve().parent / "youtube.clp"
SYMBOL = re.compile(r"^[a-z0-9][a-z0-9-]*$")


class KnowledgeBase:
    def __init__(self):
        import clips

        self.environment = clips.Environment()
        self.environment.load(str(CLP_FILE))

    def infer(self, answers):
        self.environment.reset()
        for question, value in answers:
            if not SYMBOL.fullmatch(question) or not SYMBOL.fullmatch(value):
                raise ValueError(f"Niepoprawna odpowiedź: {question!r}/{value!r}")
            self.environment.assert_string(
                f"(answer (question {question}) (value {value}))"
            )
        self.environment.run()

        questions = []
        recommendations = []
        for fact in self.environment.facts():
            if fact.template.name == "question":
                questions.append((
                    str(fact["id"]), str(fact["section"]), str(fact["choice"]),
                    str(fact["after"]), str(fact["via"]),
                ))
            elif fact.template.name == "recommendation":
                recommendations.append((
                    str(fact["channel"]), str(fact["section"]),
                ))
        return questions, recommendations


class Dialog:
    def __init__(self, knowledge_base):
        self.knowledge_base = knowledge_base
        self.history = []
        self.questions, self.results = self._infer()

    def _infer(self):
        answers = [
            (question, value)
            for question, values in self.history
            for value in values
        ]
        return self.knowledge_base.infer(answers)

    def current(self):
        answered = {question: i for i, (question, _) in enumerate(self.history)}
        pending = [q for q in self.questions if q[0] not in answered]
        if not pending:
            return None

        def order(question):
            position = answered.get(question[3], -1)
            values = self.history[position][1] if position >= 0 else ()
            return -position, values.index(question[4]) if question[4] in values else 0

        return min(pending, key=order)

    @property
    def question_number(self):
        return len(self.history) + 1

    def answer(self, values):
        question = self.current()
        if question is None:
            raise RuntimeError("Dialog jest zakonczony")
        values = tuple(dict.fromkeys(values))
        if not values or (question[2] == "single" and len(values) != 1):
            raise ValueError("Wybierz poprawną odpowiedź")
        self.history.append((question[0], values))
        self.questions, self.results = self._infer()

    def back(self):
        if self.history:
            self.history.pop()
            self.questions, self.results = self._infer()

    def restart(self):
        self.history.clear()
        self.questions, self.results = self._infer()

    def recommendations(self):
        order = list(self.history[0][1]) if self.history else []
        groups = {}
        for channel, section in self.results:
            groups.setdefault(section, []).append(channel)
        sections = [section for section in order if section in groups]
        sections.extend(section for section in groups if section not in sections)
        return [(section, groups[section]) for section in sections]
