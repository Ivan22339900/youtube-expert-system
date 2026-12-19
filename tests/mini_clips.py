"""Minimalny interpreter podzbioru CLIPS - tylko do testow bez zainstalowanego clipspy.

Obsluguje dokladnie te konstrukcje, ktorych uzywa baza wiedzy: deftemplate
(sloty z domyslnymi wartosciami), defrule z wzorcami (template (slot stala)...),
wzorcem (not ...) i akcja (assert ...). To NIE jest pelny CLIPS; testy z
prawdziwym srodowiskiem uruchamiaja sie, gdy clipspy jest dostepny.
"""
import re


def _read(text):
    text = re.sub(r";[^\n]*", "", text)
    tokens = re.findall(r"\(|\)|[^\s()]+", text)
    stack, current = [], []
    for token in tokens:
        if token == "(":
            stack.append(current)
            current = []
        elif token == ")":
            done = current
            current = stack.pop()
            current.append(done)
        else:
            current.append(token)
    assert not stack, "niezbalansowane nawiasy"
    return current


class _Template:
    def __init__(self, name):
        self.name = name


class MiniFact:
    def __init__(self, index, template, slots):
        self.index = index
        self.template = _Template(template)
        self._slots = slots

    def __getitem__(self, slot):
        return self._slots[slot]


class MiniEnvironment:
    def __init__(self):
        self.templates = {}
        self.rules = []
        self._facts = []

    def load(self, path):
        with open(path, encoding="utf-8") as handle:
            for form in _read(handle.read()):
                if form[0] == "deftemplate":
                    slots = {}
                    for slot in form[2:]:
                        default = "nil"
                        for part in slot[2:]:
                            if isinstance(part, list) and part[0] == "default":
                                default = part[1]
                        slots[slot[1]] = default
                    self.templates[form[1]] = slots
                elif form[0] == "defrule":
                    arrow = form.index("=>")
                    self.rules.append((form[1], form[2:arrow], form[arrow + 1:]))
                else:
                    raise ValueError(f"nieobslugiwana konstrukcja: {form[0]}")

    def reset(self):
        self._facts = []

    def _fact_from(self, form):
        template = form[0]
        slots = dict(self.templates[template])
        for slot in form[1:]:
            slots[slot[0]] = slot[1]
        return template, slots

    def _add(self, template, slots):
        for fact in self._facts:
            if fact.template.name == template and fact._slots == slots:
                return False
        self._facts.append(MiniFact(len(self._facts) + 1, template, slots))
        return True

    def assert_string(self, text):
        self._add(*self._fact_from(_read(text)[0]))

    def _matches(self, pattern):
        template = pattern[0]
        for fact in self._facts:
            if fact.template.name == template and all(fact._slots[s[0]] == s[1] for s in pattern[1:]):
                return True
        return False

    def run(self):
        fired, changed = 0, True
        while changed:
            changed = False
            for _, lhs, rhs in self.rules:
                ok = True
                for pattern in lhs:
                    if pattern[0] == "not":
                        ok = ok and not self._matches(pattern[1])
                    else:
                        ok = ok and self._matches(pattern)
                if not ok:
                    continue
                for action in rhs:
                    assert action[0] == "assert", action
                    if self._add(*self._fact_from(action[1])):
                        changed = True
                        fired += 1
        return fired

    def facts(self):
        return list(self._facts)
