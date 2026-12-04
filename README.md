# Percent after icon

Omarchy can show the battery charge in the bar as a number (right-click the
battery icon), and it puts the number before the icon: `58% 🔋`. Omarchy has
no setting for the order. This tweak puts the number after the icon: `🔋 58%`.

The power panel also gets a section, "Percentage in bar": a switch that shows
or hides the number, and two buttons, "Before icon" and "After icon". The
choice is kept in `shell.json` as `percentagePosition` (`after` by default).

## How it works

`rebuild` works on your own copy of Omarchy's power panel,
`~/.config/omarchy/plugins/<user>.power`. If there is no copy yet, it makes
one from the packaged panel. Then `patch.py`:

- writes `PercentAfterIconButton.qml` into the copy: Omarchy's bar button
  (`Ui/BarIconButton.qml`) with a property for the side the label stands on;
- in `Panel.qml`, names that button for the bar and adds the section, between
  `// percent-after-icon: begin` and `end` lines.

The bar loads the new button only when it starts, so `rebuild` restarts the
bar when it changed something.

A post-update hook runs `rebuild` at the end of every `omarchy update`, so the
button always carries the current Omarchy code.

If an update changes the lines the script edits, the rebuild fails with a
desktop notification and nothing is changed. Fix the matching edit in
`patch.py` and run `./rebuild`.

## Install

```
./install.sh
```

It installs the hook (`~/.config/omarchy/hooks/post-update.d/percent-after-icon`),
patches the panel, switches `~/.config/omarchy/shell.json` from `omarchy.power`
to the copy and turns the percentage on.

## With other tweaks that copy the power panel

A tweak that rebuilds `<user>.power` from scratch (No status phrases does)
puts the number back before the icon. After an Omarchy update this fixes
itself: hooks run in name order and this one runs after `no-status-phrases`.
After running such a rebuild by hand, run `./rebuild` here too.

## Remove

Delete the hook and the panel copy, put `omarchy.power` back in `shell.json`
(or, with No status phrases installed, run its `rebuild` to get a clean copy).
