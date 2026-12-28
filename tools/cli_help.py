"""`-h` and `--help` for the tools that read their arguments by hand: print what the tool does, run nothing."""

import sys


def show(doc: str) -> None:
    if {"-h", "--help"} & set(sys.argv[1:]):
        print(doc.strip())
        sys.exit(0)
