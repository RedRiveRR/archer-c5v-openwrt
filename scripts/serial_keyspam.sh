#!/bin/sh
# serial_keyspam.sh — continuously send carriage returns to catch the bldr> prompt.
# Run this, then power-on (or `re`) the board. Stop it once you see bldr>.
# Usage: ./serial_keyspam.sh [DEVICE] [SECONDS]
#   DEVICE  default: /dev/ttyAMA0
#   SECONDS default: 60

DEV="${1:-/dev/ttyAMA0}"
DUR="${2:-60}"

stty -F "$DEV" 115200 cs8 -cstopb -parenb -crtscts raw -echo 2>/dev/null
echo "Spamming CR to $DEV for ${DUR}s ..."
end=$(( $(date +%s) + DUR ))
while [ "$(date +%s)" -lt "$end" ]; do
  printf '\r' > "$DEV"
done
echo "done"

# Tip: to stop a stray spam loop without killing your own shell, split the pattern:
#   P=key; pkill -9 -f "${P}spam"
