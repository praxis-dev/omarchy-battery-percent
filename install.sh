#!/bin/bash
# Installs the post-update hook, builds the panel, puts it in the bar in place
# of the power panel that is there, and turns the percentage on.
set -euo pipefail
here="$(dirname "$(readlink -f "$0")")"
# "zz-": after the hooks of other tweaks that rebuild their own copy of the
# power panel, so this one is built from their fresh result.
hook="$HOME/.config/omarchy/hooks/post-update.d/zz-battery-percent"
mkdir -p "$(dirname "$hook")"
printf '#!/bin/bash\nexec %q\n' "$here/rebuild" >"$hook"
chmod +x "$hook"

id="${USER:-$(id -un)}.battery-percent"
src="$("$here/rebuild" --source)"
old=omarchy.power
[[ -f $src/manifest.json && $src != /usr/* ]] && old="$(jq -r .id "$src/manifest.json")"
"$here/rebuild"

cfg="$HOME/.config/omarchy/shell.json"
if ! grep -qF "\"$id\"" "$cfg"; then
  cp "$cfg" "$cfg.bak.$(date +%s)"
  for was in "$old" omarchy.power; do
    if grep -qF "\"id\": \"$was\"" "$cfg"; then
      sed -i "s/\"id\": \"${was//./\\.}\"/\"id\": \"$id\"/" "$cfg"
      break
    fi
  done
fi
grep -qF "\"$id\"" "$cfg" || { echo "No power panel found in the bar; add \"$id\" to $cfg by hand." >&2; exit 1; }
[[ $(omarchy bar get "$id" showPercentage 2>/dev/null) == false ]] || omarchy bar set "$id" showPercentage true --json
