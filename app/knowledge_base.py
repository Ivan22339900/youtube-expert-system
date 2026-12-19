"""Most miedzy aplikacja a baza wiedzy CLIPS.

Ten modul nie zawiera zadnej wiedzy dziedzinowej. Przekazuje do CLIPS-a
odpowiedzi uzytkownika (fakty ``answer``), uruchamia wnioskowanie i odczytuje
fakty ``question`` (co zapytac) oraz ``recommendation`` (rozwiazania).
"""
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, List, Optional, Tuple

_SYMBOL = re.compile(r"^[a-z0-9][a-z0-9-]*$")


@dataclass(frozen=True)
class PendingQuestion:
    """Pytanie, o ktore prosi baza wiedzy."""
    id: str
    section: str
    choice: str   # "single" albo "multiple"
    after: str    # pytanie-kontekst, z ktorego wynika to pytanie
    via: str      # odpowiedz-kontekst


@dataclass(frozen=True)
class Recommendation:
    """Rozwiazanie koncowe zbudowane przez regule produkcji."""
    channel: str
    section: str


@dataclass(frozen=True)
class Inference:
    questions: Tuple[PendingQuestion, ...]
    recommendations: Tuple[Recommendation, ...]


class KnowledgeBase:
    """Opakowanie srodowiska CLIPS (pakiet ``clipspy``)."""

    def __init__(self, clp_path, environment_factory: Optional[Callable] = None):
        if environment_factory is None:
            import clips  # pakiet clipspy
            environment_factory = clips.Environment
        self._env = environment_factory()
        self._env.load(str(Path(clp_path)))

    def infer(self, answers: Iterable[Tuple[str, str]]) -> Inference:
        """Wnioskowanie od zera na podstawie listy odpowiedzi (pytanie, wartosc)."""
        env = self._env
        env.reset()
        for question, value in answers:
            if not (_SYMBOL.match(question) and _SYMBOL.match(value)):
                raise ValueError(f"Niepoprawny symbol: {question!r}/{value!r}")
            env.assert_string(f"(answer (question {question}) (value {value}))")
        env.run()

        questions: List[Tuple[int, PendingQuestion]] = []
        recommendations: List[Tuple[int, Recommendation]] = []
        for fact in env.facts():
            name = fact.template.name
            index = getattr(fact, "index", 0)
            if name == "question":
                questions.append((index, PendingQuestion(
                    id=str(fact["id"]), section=str(fact["section"]),
                    choice="multiple" if str(fact["choice"]) == "multiple" else "single",
                    after=str(fact["after"]), via=str(fact["via"]))))
            elif name == "recommendation":
                recommendations.append((index, Recommendation(
                    channel=str(fact["channel"]), section=str(fact["section"]))))
        questions.sort(key=lambda item: item[0])
        recommendations.sort(key=lambda item: item[0])
        return Inference(tuple(q for _, q in questions), tuple(r for _, r in recommendations))
