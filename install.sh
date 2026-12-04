#!/bin/bash
# Installs the post-update hook, patches the power panel, switches the bar to
# it and turns the percentage on.
set -euo pipefail
here="$(dirname "$(readlink -f "$0")")"
hook="$HOME/.config/omarchy/hooks/post-update.d/percent-after-icon"
mkdir -p "$(dirname "$hook")"
printf '#!/bin/bash\nexec %q\n' "$here/rebuild" >"$hook"
chmod +x "$hook"
"$here/rebuild"
prefix="${USER:-$(id -un)}"
cfg="$HOME/.config/omarchy/shell.json"
if grep -q '"omarchy\.power"' "$cfg"; then
  cp "$cfg" "$cfg.bak.$(date +%s)"
  sed -i "s/\"omarchy\.power\"/\"$prefix.power\"/" "$cfg"
fi
omarchy bar set "$prefix.power" showPercentage true --json
