"""Teksty interfejsu (pytania, odpowiedzi, opisy kanalow) wczytywane z plikow JSON.

Pliki JSON sa jedynym miejscem z tresciami widocznymi dla uzytkownika;
klucze w nich to symbole z bazy wiedzy CLIPS.
"""
import json
from pathlib import Path
from typing import Dict, List, Tuple

LANGUAGES = ("pl", "en")


class Texts:
    def __init__(self, data: dict, lang: str):
        self._data = data
        self.lang = lang

    @classmethod
    def load(cls, resources_dir, lang: str) -> "Texts":
        path = Path(resources_dir) / f"texts_{lang}.json"
        with open(path, encoding="utf-8") as handle:
            return cls(json.load(handle), lang)

    def ui(self, key: str, **values) -> str:
        template = self._data["ui"].get(key, key)
        return template.format(**values) if values else template

    def section(self, section_id: str) -> str:
        return self._data["sections"].get(section_id, section_id)

    def question(self, question_id: str) -> Tuple[str, List[Tuple[str, str]]]:
        entry = self._data["questions"].get(question_id)
        if entry is None:
            return question_id, []
        return entry["text"], list(entry["options"].items())

    def option_label(self, question_id: str, value: str) -> str:
        entry = self._data["questions"].get(question_id, {})
        return entry.get("options", {}).get(value, value)

    def channel(self, channel_id: str) -> Dict[str, object]:
        return self._data["channels"].get(
            channel_id, {"name": channel_id, "note": "", "search": True})
