#!/bin/zsh
set -euo pipefail
kit_dir=${0:A:h}
/usr/bin/osascript "$kit_dir/Create.applescript" "$kit_dir"
