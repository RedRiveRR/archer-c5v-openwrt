#!/bin/sh
# serial_break.sh — send a burst of Ctrl-C + CR to interrupt boot into bldr>.
# Usage: ./serial_break.sh [DEVICE] [COUNT]
#   DEVICE default: /dev/ttyAMA0
#   COUNT  default: 20

DEV="${1:-/dev/ttyAMA0}"
N="${2:-20}"

stty -F "$DEV" 115200 cs8 -cstopb -parenb -crtscts raw -echo 2>/dev/null
i=0
while [ "$i" -lt "$N" ]; do
  printf '\003\r' > "$DEV"   # Ctrl-C (ETX) + CR
  i=$(( i + 1 ))
done
echo "sent $N break sequences to $DEV"
