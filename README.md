# Battery percent for Omarchy

Omarchy can show the battery charge in the bar as a number, and it puts the
number before the icon. There is no setting for the order, and the number is
turned on by a right-click that is easy to miss. This tweak adds both to the
power panel:

- a switch, "Percentage in bar", that shows or hides the number;
- two buttons, "Before icon" and "After icon", that choose its side.

![The power panel with the Percentage in bar section](preview.png)

With the tweak installed the number is on and stands after the icon.

## Install

```
git clone https://github.com/praxis-dev/omarchy-battery-percent
cd omarchy-battery-percent
./install.sh
```

The script builds the panel as the plugin `<user>.battery-percent`, puts it in
the bar in place of the power panel that is there (a backup of `shell.json` is
made first), turns the number on and restarts the bar. It needs `jq`, `rsync`
and `python3`, which Omarchy has.

## How it works

Nothing of Omarchy is edited. `rebuild` copies Omarchy's packaged power panel
to `~/.config/omarchy/plugins/<user>.battery-percent` and `patch.py` changes
the copy:

- adds `BatteryPercentButton.qml`: Omarchy's bar button
  (`Ui/BarIconButton.qml`) with a property for the side the label stands on;
- in `Panel.qml`, names that button for the bar and adds the section, between
  `// battery-percent: begin` and `end` lines.

A post-update hook (`~/.config/omarchy/hooks/post-update.d/zz-battery-percent`)
runs `rebuild` at the end of every `omarchy update`, so the copy always
carries the current Omarchy code. The bar restarts only when the copy changed.

If an update changes the lines the script edits, the rebuild fails with a
desktop notification and the previous build stays in use. Fix the matching
edit in `patch.py` and run `./rebuild`.

The choice is kept in `shell.json` on the panel's entry: `showPercentage`
(`true` or `false`) and `percentagePosition` (`after` or `before`).

## If you already have your own copy of the power panel

When your plugins folder holds another copy of Omarchy's power panel (one made
with `omarchy plugin clone omarchy.power`, or by another tweak), `rebuild`
builds from that copy, not from the packaged panel, so its changes are kept.
That copy is left as it is and stays out of the bar.

## Remove

Put `omarchy.power` (or your own copy's id) back in `shell.json` in place of
`<user>.battery-percent`, then delete the hook and the folder
`~/.config/omarchy/plugins/<user>.battery-percent`.

## License

MIT
