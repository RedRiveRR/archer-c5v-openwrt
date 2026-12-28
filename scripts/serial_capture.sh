#!/bin/sh
# serial_capture.sh — configure the serial port and log everything to a file.
# Usage: ./serial_capture.sh [DEVICE] [LOGFILE]
#   DEVICE  default: /dev/ttyAMA0
#   LOGFILE default: boot_115200.log
#
# NOTE: only ONE process may own the port. Stop this before an XMODEM transfer
# (pgrep -x cat; kill <pid>) and restart it afterwards.

DEV="${1:-/dev/ttyAMA0}"
LOG="${2:-boot_115200.log}"

stty -F "$DEV" 115200 cs8 -cstopb -parenb -crtscts raw -echo
echo "Capturing $DEV at 115200 8N1 -> $LOG (Ctrl-C to stop)"
cat "$DEV" >> "$LOG"
