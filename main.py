"""Punkt wejscia: python main.py [--lang pl|en] [--console]"""
import argparse
import sys
from pathlib import Path

BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
CLP_FILE = BASE_DIR / "knowledge" / "youtube.clp"
RESOURCES = BASE_DIR / "resources"


def main() -> int:
    parser = argparse.ArgumentParser(description="System ekspertowy: co obejrzec na YouTube")
    parser.add_argument("--lang", choices=("pl", "en"), default="pl")
    parser.add_argument("--console", action="store_true", help="tryb tekstowy zamiast okna")
    args = parser.parse_args()

    try:
        from app.knowledge_base import KnowledgeBase
        knowledge_base = KnowledgeBase(CLP_FILE)
    except ImportError:
        print("Brak pakietu clipspy. Zainstaluj zaleznosci: pip install -r requirements.txt")
        return 1

    from app.dialog import Dialog
    from app.texts import Texts

    dialog = Dialog(knowledge_base)
    load_texts = lambda lang: Texts.load(RESOURCES, lang)

    if args.console:
        from app.console import run_console
        run_console(dialog, load_texts(args.lang))
    else:
        from app.gui import App
        App(dialog, load_texts, args.lang).mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
