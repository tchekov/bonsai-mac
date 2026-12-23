#!/bin/sh
# Regenerate the README pictures in docs/images/ (SVGs of terminal output).
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
py=${PYTHON:-python3}
shot() { "$py" tools/termshot.py "$@"; }

shot docs/images/logo.svg --title bonsai --cols 72 -- "$py" -c 'from bonsai import ui
ui.logo([ui.style("bonsai", "leaf", "bold"), "", "a 27B coding agent on a 16 GB Mac",
         ui.muted("Ternary Bonsai 2.5 · driven by Pi"), ui.muted("local · private · unattended")])'
"$py" tools/example_run.py docs/images
short='/Evaluate/ {skip = 1} /Details/ {skip = 0} !skip'      # the first group of commands is enough
COLUMNS=100 FORCE_COLOR=1 "$py" -m bonsai | awk "$short" | shot docs/images/help.svg --title bonsai --cols 84 --animate --type bonsai --delay 0.06 -
echo "updated docs/images: logo.svg, run.svg and help.svg (animated), context.svg, view.svg, session.svg, task-end.svg"
