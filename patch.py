#!/usr/bin/env python3
"""Make the power panel's bar button draw its label after the icon.

Usage: patch.py <packaged BarIconButton.qml> <power panel folder>

Writes PercentAfterIconButton.qml into the panel folder: Omarchy's bar button
with the label and the icon swapped. Then points the panel's bar button at it.
Every edit must match exactly once; if Omarchy changed the code, exit 1 and
change nothing rather than guess. Prints a line only when a file changed.
"""
import pathlib
import sys

button_src = pathlib.Path(sys.argv[1])
dest = pathlib.Path(sys.argv[2])
NAME = "PercentAfterIconButton"

s = button_src.read_text()


def swap(old, new):
    global s
    if s.count(old) != 1:
        print(f"bar button: expected one of: {old!r}, found {s.count(old)}")
        sys.exit(1)
    s = s.replace(old, new)


# The copy lives outside Omarchy's Ui folder, so it has to import it.
swap("import qs.Commons\n", "import qs.Commons\nimport qs.Ui\n")
# The icon now sits left of the centre of the group, not right of it.
swap("      - (label.visible ? (label.implicitWidth + Style.space(4)) / 2 : 0)",
     "      + (label.visible ? (label.implicitWidth + Style.space(4)) / 2 : 0)")
# Label: after the icon.
swap("      text: root.labelText\n",
     "      text: root.labelText\n      x: root.canvasSize + Style.space(4)\n")
# Icon: at the start.
swap("      x: label.visible ? label.implicitWidth + Style.space(4) : 0\n", "      x: 0\n")

panel = dest / "Panel.qml"
p = panel.read_text()
old, new = "  BarIconButton {\n    id: button\n", f"  {NAME} {{\n    id: button\n"
if p.count(new) != 1:
    if p.count(old) != 1:
        print(f"power panel: expected one of: {old!r}, found {p.count(old)}")
        sys.exit(1)
    p = p.replace(old, new)

changed = False
for path, text in ((dest / f"{NAME}.qml", s), (panel, p)):
    if not path.exists() or path.read_text() != text:
        path.write_text(text)
        changed = True
if changed:
    print(f"percentage moved after the icon in {dest.name}")
