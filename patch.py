#!/usr/bin/env python3
"""Make the power panel's bar button draw its label after the icon.

Usage: patch.py <packaged BarIconButton.qml> <power panel folder>

Writes PercentAfterIconButton.qml into the panel folder: Omarchy's bar button
with a property for the side the label stands on. Then points the panel's bar
button at it and adds a section to the panel: a switch for the percentage and
a choice of its side (setting "percentagePosition": "after" or "before").
Every edit must match exactly once; if Omarchy changed the code, exit 1 and
change nothing rather than guess. Prints a line only when a file changed.
"""
import pathlib
import re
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
# With the label after it, the icon sits left of the centre of the group.
swap("      - (label.visible ? (label.implicitWidth + Style.space(4)) / 2 : 0)",
     "      - (label.visible ? (root.labelAfterIcon ? -1 : 1) * (label.implicitWidth + Style.space(4)) / 2 : 0)")
# The side is a property, so the panel can switch it.
swap("  property string labelText: \"\"\n",
     "  property string labelText: \"\"\n  property bool labelAfterIcon: true\n")
swap("      text: root.labelText\n",
     "      text: root.labelText\n      x: root.labelAfterIcon ? root.canvasSize + Style.space(4) : 0\n")
swap("      x: label.visible ? label.implicitWidth + Style.space(4) : 0\n",
     "      x: label.visible && !root.labelAfterIcon ? label.implicitWidth + Style.space(4) : 0\n")

BEGIN, END = "// percent-after-icon: begin", "// percent-after-icon: end"

SECTION = f"""        {BEGIN}

        PanelSeparator {{
          foreground: root.bar.foreground
        }}

        Column {{
          width: parent.width
          spacing: Style.space(10)

          Item {{
            width: parent.width
            implicitHeight: Math.max(barPercentHeader.implicitHeight, barPercentSwitch.implicitHeight)

            PanelSectionHeader {{
              id: barPercentHeader
              anchors.left: parent.left
              anchors.verticalCenter: parent.verticalCenter
              text: "PERCENTAGE IN BAR"
              foreground: root.bar.foreground
              fontFamily: root.bar.fontFamily
            }}

            ToggleSwitch {{
              id: barPercentSwitch
              anchors.right: parent.right
              anchors.verticalCenter: parent.verticalCenter
              cursorPad: 0
              trackHeight: Style.space(18)
              checked: root.showPercentage
              foreground: root.bar.foreground
              onToggled: root.togglePercentage()
            }}
          }}

          Row {{
            id: barPercentRow
            visible: root.showPercentage
            width: parent.width
            spacing: Style.space(6)

            Repeater {{
              model: [
                {{ after: false, text: "Before icon" }},
                {{ after: true, text: "After icon" }}
              ]
              Button {{
                required property var modelData
                width: (barPercentRow.width - barPercentRow.spacing) / 2
                text: modelData.text
                fontSize: Style.font.bodySmall
                foreground: root.bar.foreground
                fontFamily: root.bar.fontFamily
                horizontalPadding: Style.spacing.controlPaddingX
                verticalPadding: Style.spacing.controlPaddingY + Style.space(2)
                bordered: true
                active: root.percentageAfterIcon === modelData.after
                onClicked: root.setPercentageAfterIcon(modelData.after)
              }}
            }}
          }}
        }}
        {END}
"""

PROPS = f"""  {BEGIN}
  readonly property bool percentageAfterIcon: setting("percentagePosition", "after") !== "before"
  function setPercentageAfterIcon(after) {{
    root.settings = Object.assign({{}}, root.settings, {{ percentagePosition: after ? "after" : "before" }})
    if (root.bar && root.bar.shell) root.bar.shell.updateEntryInline(root.moduleName, root.settings)
  }}
  {END}
"""

SHOW = '  readonly property bool showPercentage: setting("showPercentage", false) === true\n'
TAIL = "        }\n      }\n    }\n  }\n\n  component InfoPair: Row {"
# (what Omarchy has, what this tweak makes of it)
EDITS = [
    ("  BarIconButton {\n    id: button\n",
     f"  {NAME} {{\n    id: button\n    labelAfterIcon: root.percentageAfterIcon\n"),
    (SHOW, SHOW + PROPS),
    (TAIL, "        }\n" + SECTION + TAIL[len("        }\n"):]),
]

panel = dest / "Panel.qml"
p = panel.read_text()
# Take this tweak's edits out first, whatever version of it made them, so
# every run starts from Omarchy's text.
p = re.sub(rf"[ \t]*{re.escape(BEGIN)}\n.*?{re.escape(END)}\n", "", p, flags=re.S)
p = re.sub(rf"  {NAME} \{{\n    id: button\n(    labelAfterIcon: [^\n]*\n)?", "  BarIconButton {\n    id: button\n", p)
for old, new in EDITS:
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
    print(f"percentage options added to {dest.name}")
