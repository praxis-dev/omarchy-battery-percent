#!/usr/bin/env python3
"""Give a copy of Omarchy's power panel a choice of where the bar percentage stands.

Usage: patch.py <packaged BarIconButton.qml> <folder with the panel copy>

Writes BatteryPercentButton.qml into the folder: Omarchy's bar button with a
property for the side the label stands on. Then, in Panel.qml, names that
button for the bar and adds a section to the panel: a switch for the
percentage and a choice of its side (setting "percentagePosition": "after" or
"before"). Every edit must match exactly once; if Omarchy changed the code,
exit 1 with the reason rather than guess.
"""
import pathlib
import sys

button_src = pathlib.Path(sys.argv[1])
dest = pathlib.Path(sys.argv[2])
NAME = "BatteryPercentButton"

s = button_src.read_text()


def swap(old, new):
    global s
    if s.count(old) != 1:
        print(f"bar button: expected one of: {old!r}, found {s.count(old)}")
        sys.exit(1)
    s = s.replace(old, new)


# The copy lives outside Omarchy's Ui folder, so it has to import it.
swap("import qs.Commons\n", "import qs.Commons\nimport qs.Ui\n")
# The side is a property, so the panel can switch it.
swap("  property string labelText: \"\"\n",
     "  property string labelText: \"\"\n  property bool labelAfterIcon: true\n")
if "labelExtent" in s:
    # Omarchy 4.6 and later: the button measures the label's share of the slot
    # itself (labelExtent), so the copy only mirrors where things stand.
    # With the label after it, the icon sits left of the centre of the group.
    swap("      - labelExtent / 2\n",
         "      - (root.labelAfterIcon ? -1 : 1) * labelExtent / 2\n")
    # The label keeps the same gap to the icon and the same margin to the
    # neighbour, on the other side.
    swap("      x: root.labelInset\n",
         "      x: root.labelAfterIcon ? root.canvasSize + root.labelExtent - root.labelInset - label.implicitWidth : root.labelInset\n")
    swap("      x: root.labelExtent\n",
         "      x: root.labelAfterIcon ? 0 : root.labelExtent\n")
    # The number is bar text: the size of the clock and the workspace numbers,
    # and on their line. Omarchy's button draws it larger and a pixel higher.
    # Placed as the bar's text button places its label: centered the way Qt
    # centers an anchored item (an odd size counts as one more), then moved by
    # half the figures' share of the line.
    swap("      font.pixelSize: root.fontSize\n      color:",
         "      font.pixelSize: Style.font.body\n      color:")
    swap("      y: parent.height / 2 - (baselineOffset + (figureMetrics.tightBoundingRect.y + figureMetrics.tightBoundingRect.height / 2) / 100)\n",
         "      y: (Math.floor(root.height) % 2 ? root.height + 1 : root.height) / 2 - (Math.floor(height) % 2 ? height + 1 : height) / 2 - content.y + (barTextMetrics.descent - barTextMetrics.ascent + barTextMetrics.tightBoundingRect(\"0\").height) / 2\n")
    swap("    TextMetrics {\n      id: figureMetrics\n",
         "    FontMetrics {\n      id: barTextMetrics\n      font: label.font\n    }\n\n    TextMetrics {\n      id: figureMetrics\n")
else:
    # Omarchy 4.5 and earlier.
    swap("      - (label.visible ? (label.implicitWidth + Style.space(4)) / 2 : 0)",
         "      - (label.visible ? (root.labelAfterIcon ? -1 : 1) * (label.implicitWidth + Style.space(4)) / 2 : 0)")
    swap("      text: root.labelText\n",
         "      text: root.labelText\n      x: root.labelAfterIcon ? root.canvasSize + Style.space(4) : 0\n")
    swap("      x: label.visible ? label.implicitWidth + Style.space(4) : 0\n",
         "      x: label.visible && !root.labelAfterIcon ? label.implicitWidth + Style.space(4) : 0\n")

BEGIN, END = "// battery-percent: begin", "// battery-percent: end"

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
for old, new in EDITS:
    if p.count(old) != 1:
        print(f"power panel: expected one of: {old!r}, found {p.count(old)}")
        sys.exit(1)
    p = p.replace(old, new)

(dest / f"{NAME}.qml").write_text(s)
panel.write_text(p)
