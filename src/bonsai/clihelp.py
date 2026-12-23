"""`--help` for every command, in the style of `bonsai --help`, and what an incomplete
command shows instead of an error: its help, with the problems it can be given."""
from __future__ import annotations

import argparse

from . import ui


ARGV: list[str] = []   # the command line being parsed


def incomplete_lines(parser) -> list[str]:
    """The command's help, with the things it can be given (problems) right after its description."""
    lines = help_lines(parser)
    extra = parser.choices_help(parser) if hasattr(parser, "choices_help") else []
    if extra:
        at = next(i for i, line in enumerate(lines) if ui.strip_ansi(line).strip() == "Usage") - 1
        lines[at:at] = extra
    return lines


HELP_COL = 24   # width of the name column, as in the top-level help
# Placeholders for option values where the option's own name would just repeat itself
PLACEHOLDERS = {"model_dir": "dir", "variant": "level", "task": "id", "next": "text", "done": "items",
                "remaining": "items", "command": "cmd", "result": "text", "read_ranges": "ranges",
                "sizes": "list", "repo": "url", "commit": "sha", "description": "text"}


def _metavar(a: argparse.Action) -> str:
    if a.metavar and not isinstance(a, argparse._SubParsersAction):
        return str(a.metavar).lower()
    if a.choices and not isinstance(a, argparse._SubParsersAction):
        names = "|".join(map(str, a.choices))
        return names if len(names) <= 12 else a.dest.replace("_", "-")     # its help lists them
    if a.type in (int, float):
        return "N"
    if a.option_strings and a.dest in PLACEHOLDERS:
        return PLACEHOLDERS[a.dest]
    return a.dest.replace("_", "-")


def _positional(a: argparse.Action) -> str:
    if isinstance(a, argparse._SubParsersAction):
        return "<command>"
    name = _metavar(a)
    return {"?": f"[{name}]", "*": f"[{name} …]", "+": f"{name} …"}.get(a.nargs, name)


def _visible(parser: argparse.ArgumentParser) -> list:
    return [a for a in parser._actions
            if a.help != argparse.SUPPRESS and not isinstance(a, argparse._HelpAction)]


def usage_line(parser: argparse.ArgumentParser) -> str:
    acts = _visible(parser)
    parts = [parser.prog] + (["[options]"] if any(a.option_strings for a in acts) else [])
    return " ".join(parts + [_positional(a) for a in acts if not a.option_strings])


def name_rows(rows: list, indent: int = 4, col: int = HELP_COL) -> list[str]:
    """Name/description rows like the top-level help, descriptions wrapped in their column.
    A long name gets its description on the next line; in a terminal too narrow for the
    column, every description goes under its name."""
    narrow = ui.width() - indent - col < 28
    out = []
    for name, desc in rows:
        desc = ui.marked(desc)
        pad = col - ui.visible_len(name)
        if narrow or pad < 2:
            out.append(" " * indent + name)
            out += ui.wrap(" " * (indent + (4 if narrow else col)) + desc) if desc else []
        else:
            out += ui.wrap(" " * indent + name + " " * pad + desc, indent=indent + col)
    return out


def _epilog(text: str) -> list[str]:
    """`examples:` followed by commands with `# comments`, or a plain note."""
    lines = text.strip("\n").splitlines()
    head = lines[0].strip()
    if head.endswith(":") and len(lines) > 1:
        out = ["", f"  {ui.style(head[:-1].capitalize(), 'bold')}"]
        body = [l.strip() for l in lines[1:] if l.strip()]
        cmds = [l.split("#", 1)[0].rstrip() for l in body]
        # align the comments, but not behind an outlier: long commands without one don't count
        pad = max([len(c) for c, l in zip(cmds, body) if "#" in l and len(c) <= 44] or [0])
        for cmd, line in zip(cmds, body):
            note = line[len(cmd):].strip()
            if note:     # a long comment goes on under itself
                out += ui.wrap(f"    {ui.accent(cmd.ljust(pad))}  {ui.muted(note)}", indent=4 + max(pad, len(cmd)) + 2)
            else:
                out += ui.wrap(f"    {ui.accent(cmd)}")
        return out
    return [""] + ui.wrap("  " + ui.marked(" ".join(lines), ui.muted))


def help_lines(parser: argparse.ArgumentParser) -> list[str]:
    acts = _visible(parser)
    out = ["", f"  {ui.style(parser.prog, 'leaf', 'bold')}"]
    if parser.description:
        desc = parser.description[:1].upper() + parser.description[1:]
        out += ui.wrap("    " + ui.marked(desc))
    out += ["", f"  {ui.style('Usage', 'bold')}", f"    {ui.accent(usage_line(parser))}"]
    for a in acts:
        if isinstance(a, argparse._SubParsersAction):
            out += ["", f"  {ui.style('Commands', 'bold')}"]
            out += name_rows([(ui.accent(c.dest), c.help or "") for c in a._choices_actions])
    args = [a for a in acts if not a.option_strings and not isinstance(a, argparse._SubParsersAction)]
    if args:
        out += ["", f"  {ui.style('Arguments', 'bold')}"]
        out += name_rows([(ui.accent(_positional(a)), a.help or "") for a in args])
    opts = [a for a in acts if a.option_strings]
    if opts:
        out += ["", f"  {ui.style('Options', 'bold')}"]
        out += name_rows([(ui.accent(", ".join(a.option_strings))
                       + (" " + ui.muted(_metavar(a)) if a.nargs != 0 else ""), a.help or "") for a in opts])
    if parser.epilog:
        out += _epilog(parser.epilog)
    tail = "  " + ui.muted("Details:") + " " + ui.accent(f"{parser.prog} <command> --help") \
        if any(isinstance(a, argparse._SubParsersAction) for a in acts) else ""
    out += ["", tail] if tail else []
    return out + [""]
