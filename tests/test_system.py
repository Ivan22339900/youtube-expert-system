"""Testy bazy wiedzy, zasobow JSON i dialogu.

Uruchomienie:  python -m unittest discover -s tests -t .
Testy wnioskowania biegna na wbudowanym minimalnym interpreterze oraz - jesli
zainstalowano clipspy - na prawdziwym CLIPS-ie.
"""
import json
import random
import re
import unittest
from pathlib import Path

from app.dialog import Dialog
from app.knowledge_base import KnowledgeBase
from app.texts import Texts
from tests.mini_clips import MiniEnvironment, _read

ROOT = Path(__file__).resolve().parent.parent
CLP = ROOT / "knowledge" / "youtube.clp"
RES = ROOT / "resources"


def backends():
    found = [("mini", MiniEnvironment)]
    try:
        import clips
        found.append(("clips", clips.Environment))
    except ImportError:
        pass
    return found


def parse_rules():
    """-> (pytania_z_opcjami, kanaly): z samego pliku .clp."""
    forms = _read(CLP.read_text(encoding="utf-8"))
    options, channels, asked = {}, set(), set()
    for form in forms:
        if form[0] != "defrule":
            continue
        arrow = form.index("=>")
        lhs, rhs = form[2:arrow], form[arrow + 1:]
        for pattern in lhs:
            if pattern[0] == "answer":
                slots = dict((s[0], s[1]) for s in pattern[1:])
                options.setdefault(slots["question"], set()).add(slots["value"])
        for action in rhs:
            fact = action[1]
            slots = dict((s[0], s[1]) for s in fact[1:])
            if fact[0] == "question":
                asked.add(slots["id"])
            elif fact[0] == "recommendation":
                channels.add(slots["channel"])
    return options, channels, asked


class StaticChecks(unittest.TestCase):
    def test_no_control_constructs_in_rules(self):
        text = re.sub(r";[^\n]*", "", CLP.read_text(encoding="utf-8"))
        for forbidden in ("(if ", "(while ", "(loop-for-count", "(salience", "(test ", "(retract", "(bind "):
            self.assertNotIn(forbidden, text, forbidden)

    def test_rhs_only_asserts(self):
        for form in _read(CLP.read_text(encoding="utf-8")):
            if form[0] == "defrule":
                rhs = form[form.index("=>") + 1:]
                self.assertTrue(rhs and all(a[0] == "assert" for a in rhs), form[1])

    def test_no_static_recommendation_facts(self):
        for form in _read(CLP.read_text(encoding="utf-8")):
            self.assertNotIn(form[0], ("deffacts", "assert"))

    def test_resources_match_knowledge_base(self):
        options, channels, asked = parse_rules()
        self.assertEqual(asked | {"content-type"}, set(options))
        data = {lang: json.loads((RES / f"texts_{lang}.json").read_text(encoding="utf-8")) for lang in ("pl", "en")}
        for lang, d in data.items():
            self.assertEqual(set(d["questions"]), set(options), lang)
            for question, values in options.items():
                self.assertEqual(set(d["questions"][question]["options"]), values, (lang, question))
                self.assertTrue(d["questions"][question]["text"].strip())
            self.assertEqual(set(d["channels"]), channels, lang)
            self.assertTrue({"start", "vlogger", "someone-else", "musician"} <= set(d["sections"]))
        self.assertEqual(list(data["pl"]["ui"]), list(data["en"]["ui"]))
        for q in options:
            self.assertEqual(list(data["pl"]["questions"][q]["options"]), list(data["en"]["questions"][q]["options"]))


class Inference(unittest.TestCase):
    def dialogs(self):
        for name, factory in backends():
            yield name, Dialog(KnowledgeBase(CLP, factory))

    def explore(self, dialog, rng=None, seen=None, depth=0):
        """Przechodzi wszystkie sciezki (lub losowo, gdy podano rng). Zwraca zbior polecanych kanalow."""
        seen = set() if seen is None else seen
        question = dialog.current()
        self.assertLess(depth, 80, "zbyt gleboka sciezka - mozliwa petla")
        if question is None:
            recs = {r.channel for _, group in dialog.recommendations() for r in group}
            self.assertTrue(recs, f"brak rekomendacji dla {dialog.history}")
            seen |= recs
            return seen
        options = [v for v, _ in Texts.load(RES, "en").question(question.id)[1]]
        self.assertTrue(options, question.id)
        if question.choice == "multiple":
            choices = [[o] for o in options]
            if rng is not None:
                choices = [rng.sample(options, rng.randint(1, len(options)))]
        else:
            choices = [[o] for o in options]
            if rng is not None:
                choices = [[rng.choice(options)]]
        for values in choices:
            dialog.answer(values)
            self.explore(dialog, rng, seen, depth + 1)
            dialog.back()
        return seen

    def walk(self, dialog, rng):
        """Losowe przejscie do konca (bez cofania) - dialog zostaje zakonczony."""
        steps = 0
        while dialog.current() is not None:
            question = dialog.current()
            options = [v for v, _ in Texts.load(RES, "en").question(question.id)[1]]
            if question.choice == "multiple":
                dialog.answer(rng.sample(options, rng.randint(1, len(options))))
            else:
                dialog.answer([rng.choice(options)])
            steps += 1
            self.assertLess(steps, 80, "mozliwa petla")

    def test_every_path_ends_with_recommendation_and_every_channel_reachable(self):
        _, channels, _ = parse_rules()
        for name, dialog in self.dialogs():
            # korzen: osobno kazda galaz (pelne przejscie), potem losowe kombinacje wielu galezi
            seen = set()
            for branch in ("vlogger", "someone-else", "musician"):
                dialog.restart()
                dialog.answer([branch])
                self.explore(dialog, None, seen)
            self.assertEqual(seen, channels, name)

    def test_random_multi_branch_sessions(self):
        rng = random.Random(7)
        for name, dialog in self.dialogs():
            for _ in range(60):
                dialog.restart()
                values = rng.sample(["vlogger", "someone-else", "musician"], rng.randint(2, 3))
                dialog.answer(values)
                self.walk(dialog, rng)
                sections = {s for s, _ in dialog.recommendations()}
                self.assertTrue(sections <= set(values), (name, sections, values))
                self.assertGreaterEqual(len(sections), 1)

    def test_all_three_branches_give_three_sections(self):
        for name, dialog in self.dialogs():
            dialog.answer(["vlogger", "someone-else", "musician"])
            self.walk(dialog, random.Random(1))
            self.assertEqual({s for s, _ in dialog.recommendations()},
                             {"vlogger", "someone-else", "musician"}, name)

    def test_branch_is_finished_before_next_one(self):
        for name, dialog in self.dialogs():
            self.assertEqual(dialog.current().id, "content-type")
            self.assertEqual(dialog.current().choice, "multiple")
            dialog.answer(["vlogger", "musician"])
            self.assertEqual(dialog.current().id, "collab-or-single", name)
            dialog.answer(["collab"])
            self.assertEqual(dialog.current().id, "video-age", name)   # nadal vlogger
            dialog.answer(["old"])
            self.assertEqual(dialog.current().id, "wizard-or-muggle", name)  # dopiero teraz muzyk

    def test_known_paths(self):
        cases = [
            (["vlogger", "single", "british", "no", "yes", "no"], {"get-out-of-my-flowchart"}),
            (["vlogger", "collab", "new", "sick", "whats-that", "two", "tall", "girls"], {"sistersalad"}),
            (["musician", "muggle", "yes", "not-at-all", "blech", "yes", "not-really", "rock", "strange", "miley"], {"davedays"}),
            (["someone-else", "something-else", "disagree", "not-really", "no-thanks", "no", "no", "no", "no", "no"], {"fred"}),
        ]
        for name, dialog in self.dialogs():
            for answers, expected in cases:
                dialog.restart()
                for a in answers:
                    q = dialog.current()
                    dialog.answer([a])
                recs = {r.channel for _, g in dialog.recommendations() for r in g}
                self.assertEqual(recs, expected, (name, answers))

    def test_multiple_choice_gives_multiple_recommendations(self):
        for name, dialog in self.dialogs():
            for a in (["vlogger"], ["single"], ["american"], ["never"]) :
                dialog.answer(a)
            # never -> daily-videos: no -> need-advice: no -> different-versions: no -> subscribers: more -> watch-someone
            for a in (["no"], ["no"], ["no"], ["more"]):
                dialog.answer(a)
            self.assertEqual(dialog.current().id, "watch-someone")
            self.assertEqual(dialog.current().choice, "multiple")
            dialog.answer(["world-issues", "make-up"])
            recs = {r.channel for _, g in dialog.recommendations() for r in g}
            self.assertEqual(recs, {"pogobat", "michellephan"}, name)

    def test_back_and_restart_and_validation(self):
        for name, dialog in self.dialogs():
            dialog.answer(["musician"])
            dialog.answer(["wizard"])
            self.assertEqual(dialog.current().id, "wizard-rock-is")
            dialog.back()
            self.assertEqual(dialog.current().id, "wizard-or-muggle")
            dialog.back()
            self.assertEqual(dialog.current().id, "content-type")
            dialog.back()  # nic do cofniecia
            with self.assertRaises(ValueError):
                dialog.answer([])
            dialog.answer(["vlogger"])
            with self.assertRaises(ValueError):
                dialog.answer(["collab", "single"])   # pytanie jednokrotnego wyboru
            dialog.restart()
            self.assertEqual(dialog.history, [])

    def test_bad_symbols_rejected(self):
        kb = KnowledgeBase(CLP, MiniEnvironment)
        with self.assertRaises(ValueError):
            kb.infer([("content-type", "vlogger) (assert")])


if __name__ == "__main__":
    unittest.main()
