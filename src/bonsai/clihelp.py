"""`--help` for every command, in the style of `bonsai --help`, what an incomplete command shows
instead of an error, and the commands that a page suggests at its end."""
from __future__ import annotations

import argparse

from . import ui


ARGV: list[str] = []   # the command line being parsed


def incomplete_lines(parser) -> list[str]:
    """The command's help. Where bonsai knows what it can be given (problems, suites): only that,
    because every option in between would push the names off the screen."""
    choices = parser.choices_help(parser) if hasattr(parser, "choices_help") else []
    if not choices:
        return help_lines(parser)
    return ["", f"  {ui.style(usage_line(parser), 'leaf', 'bold')}", *choices, "",
            f"  {ui.muted('Details:')} {ui.accent(parser.prog + ' --help')}", ""]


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


def command_rows(rows: list) -> list[str]:
    """What to type next, one command a line, with what it does beside it."""
    return name_rows([(ui.accent(cmd), what) for cmd, what in rows],
                     col=min(40, 3 + max(len(cmd) for cmd, _ in rows)))


def example_lines(examples: list) -> list[str]:
    """Examples as (command, what it does). The note has a line of its own, so that copying
    the command never takes it along."""
    out = [f"  {ui.style('Examples', 'bold')}"]
    for cmd, note in examples:
        out += ui.wrap(f"    {ui.muted(note)}") + [f"      {ui.accent(cmd)}"]
    return out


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
    for group in parser._action_groups:         # argparse's own is called "options"
        opts = [a for a in group._group_actions if a.option_strings and a in acts]
        if opts:
            out += ["", f"  {ui.style(group.title.capitalize(), 'bold')}"]
            out += name_rows([(ui.accent(", ".join(a.option_strings))
                               + (" " + ui.muted(_metavar(a)) if a.nargs != 0 else ""), a.help or "") for a in opts])
    if parser.epilog:
        # argparse keeps the epilog as it is given: a sentence, or a list of examples
        out += [""] + (example_lines(parser.epilog) if isinstance(parser.epilog, list)
                       else ui.wrap("  " + ui.marked(parser.epilog, ui.muted)))
    tail = "  " + ui.muted("Details:") + " " + ui.accent(f"{parser.prog} <command> --help") \
        if any(isinstance(a, argparse._SubParsersAction) for a in acts) else ""
    out += ["", tail] if tail else []
    return out + [""]
