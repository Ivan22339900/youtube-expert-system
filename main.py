import argparse
import sys

from gui import App, Texts, run_console
from inference import Dialog, KnowledgeBase


def main():
    parser = argparse.ArgumentParser(description="Co obejrzeć na YouTube?")
    parser.add_argument("--lang", choices=("pl", "en"), default="pl")
    parser.add_argument("--console", action="store_true")
    args = parser.parse_args()

    try:
        dialog = Dialog(KnowledgeBase())
    except ImportError as error:
        if error.name != "clips":
            raise
        print("Brakuje clipspy. Zainstaluj zależności: pip install -r requirements.txt")
        return 1

    if args.console:
        run_console(dialog, Texts(args.lang))
    else:
        App(dialog, args.lang).mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
