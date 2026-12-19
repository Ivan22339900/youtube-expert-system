"""Sterowanie dialogiem: historia odpowiedzi, cofanie i wybor biezacego pytania.

Kazda zmiana historii powoduje ponowne wnioskowanie w CLIPS od stanu
poczatkowego, wiec cofniecie odpowiedzi jest zawsze spojne z baza wiedzy.
Modul nie zna tresci pytan - decyduje wylacznie na podstawie faktow
``question`` zwroconych przez baze wiedzy.
"""
from typing import Dict, List, Optional, Sequence, Tuple

from .knowledge_base import Inference, KnowledgeBase, PendingQuestion, Recommendation

HistoryEntry = Tuple[str, Tuple[str, ...]]


class Dialog:
    def __init__(self, knowledge_base: KnowledgeBase):
        self._kb = knowledge_base
        self._history: List[HistoryEntry] = []
        self._inference: Inference = self._run()

    # ------------------------------------------------------------ stan
    def _run(self) -> Inference:
        answers = [(question, value) for question, values in self._history for value in values]
        return self._kb.infer(answers)

    @property
    def history(self) -> List[HistoryEntry]:
        return list(self._history)

    @property
    def question_number(self) -> int:
        return len(self._history) + 1

    def current(self) -> Optional[PendingQuestion]:
        """Nastepne pytanie albo None, gdy dialog sie zakonczyl.

        Gdy otwartych jest kilka pytan (uzytkownik wybral kilka galezi),
        najpierw pytamy o te wynikajace z najswiezszej odpowiedzi - dzieki
        temu galaz jest doprowadzana do konca, zanim zaczniemy nastepna.
        """
        answered: Dict[str, int] = {q: i for i, (q, _) in enumerate(self._history)}
        pending = [p for p in self._inference.questions if p.id not in answered]
        if not pending:
            return None

        def key(p: PendingQuestion):
            position = answered.get(p.after, -1)
            values = self._history[position][1] if position >= 0 else ()
            via_index = values.index(p.via) if p.via in values else 0
            return (-position, via_index)

        return min(pending, key=key)

    # ------------------------------------------------------------ akcje
    def answer(self, values: Sequence[str]) -> None:
        question = self.current()
        if question is None:
            raise RuntimeError("Dialog jest zakonczony")
        values = tuple(dict.fromkeys(values))
        if not values:
            raise ValueError("Wybierz przynajmniej jedna odpowiedz")
        if question.choice == "single" and len(values) != 1:
            raise ValueError("To pytanie dopuszcza dokladnie jedna odpowiedz")
        self._history.append((question.id, values))
        self._inference = self._run()

    def back(self) -> None:
        if self._history:
            self._history.pop()
            self._inference = self._run()

    def restart(self) -> None:
        self._history.clear()
        self._inference = self._run()

    # ------------------------------------------------------------ wynik
    def recommendations(self) -> List[Tuple[str, List[Recommendation]]]:
        """Rekomendacje pogrupowane w dzialy (w kolejnosci wyboru uzytkownika)."""
        order: List[str] = []
        if self._history:
            order = list(self._history[0][1])
        groups: Dict[str, List[Recommendation]] = {}
        for rec in self._inference.recommendations:
            groups.setdefault(rec.section, []).append(rec)
        known = [s for s in order if s in groups]
        rest = [s for s in groups if s not in known]
        return [(section, groups[section]) for section in known + rest]
