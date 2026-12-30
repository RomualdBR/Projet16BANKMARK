import sys

from bankmark import cli
from bankmark.exceptions import BankMarkErreur


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)

    # Compatibilité optionnelle avec `python main.py phase1..phase4`
    if args and args[0] in {"phase1", "phase2", "phase3", "phase4"}:
        args = args[1:]

    try:
        return cli.main(args)
    except BankMarkErreur as exc:
        print(f"Erreur BankMark : {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())