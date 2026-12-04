"""A small S-expression reader and writer for KiCad files (netlists, boards, rules).

KiCad's file formats are S-expressions: ``(name item item ...)`` with quoted strings. The
reader returns nested Python lists of str (atoms keep their text; quoted strings are
unquoted). It is enough to read back what this tool writes and to scan a user's
``.kicad_pcb`` for tracks; it is not a full KiCad parser.
"""
from __future__ import annotations

import re

_TOK = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))')


def parse(text: str) -> list:
    stack: list[list] = [[]]
    pos = 0
    n = len(text)
    while pos < n:
        m = _TOK.match(text, pos)
        if not m or m.end() == pos:
            if text[pos:].strip() == "":
                break
            raise ValueError(f"S-expression syntax error near {text[pos:pos+40]!r}")
        pos = m.end()
        if m.group(1):
            stack.append([])
        elif m.group(2):
            if len(stack) < 2:
                raise ValueError("unbalanced ')'")
            done = stack.pop()
            stack[-1].append(done)
        elif m.group(3) is not None:
            stack[-1].append(m.group(3).replace('\\"', '"').replace("\\\\", "\\"))
        else:
            stack[-1].append(m.group(4))
    if len(stack) != 1:
        raise ValueError("unbalanced '('")
    return stack[0][0] if len(stack[0]) == 1 else stack[0]


def find(node: list, name: str) -> list | None:
    """First direct child list whose head is ``name``."""
    for x in node[1:] if isinstance(node, list) else []:
        if isinstance(x, list) and x and x[0] == name:
            return x
    return None


def find_all(node: list, name: str) -> list[list]:
    return [x for x in node[1:] if isinstance(x, list) and x and x[0] == name]


def walk(node, name: str):
    """Every list anywhere below ``node`` whose head is ``name``."""
    if isinstance(node, list):
        if node and node[0] == name:
            yield node
        for x in node:
            if isinstance(x, list):
                yield from walk(x, name)


def q(s: str) -> str:
    """Quote a string for KiCad."""
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'
