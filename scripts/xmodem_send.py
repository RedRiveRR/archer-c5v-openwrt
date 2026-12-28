#!/usr/bin/env python3
"""
xmodem_send.py — minimal XMODEM-CRC sender for the bootloader's `xmdm` receiver.

It issues `xmdm <addr> <len>` on the serial console, waits for the receiver to send
'C' (CRC mode) or NAK, then streams the file in 128-byte XMODEM blocks and finishes
with EOT. Used to load the small "mover" relocator (see ../docs/06-mover-xmodem.md).

IMPORTANT: stop any serial capture first — only one process may own the port.

Usage:
  python3 xmodem_send.py --device /dev/ttyAMA0 --file mover.bin --addr 0xa6000000

Linux-oriented (uses termios). Requires nothing beyond the standard library.
"""
import argparse, os, sys, termios, time

SOH, EOT, ACK, NAK, CAN, CRC_C = 0x01, 0x04, 0x06, 0x15, 0x18, ord('C')


def crc16_xmodem(data: bytes) -> int:
    crc = 0
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if (crc & 0x8000) else (crc << 1) & 0xFFFF
    return crc


def open_raw(dev: str) -> int:
    fd = os.open(dev, os.O_RDWR | os.O_NOCTTY)
    attrs = termios.tcgetattr(fd)
    # raw 115200 8N1
    iflag, oflag, cflag, lflag, ispeed, ospeed, cc = attrs
    cflag |= (termios.CLOCAL | termios.CREAD | termios.CS8)
    cflag &= ~(termios.PARENB | termios.CSTOPB | termios.CRTSCTS)
    lflag &= ~(termios.ICANON | termios.ECHO | termios.ECHOE | termios.ISIG)
    iflag &= ~(termios.IXON | termios.IXOFF | termios.ICRNL | termios.INLCR)
    oflag &= ~termios.OPOST
    cc[termios.VMIN] = 0
    cc[termios.VTIME] = 5  # 0.5s read timeout
    termios.tcsetattr(fd, termios.TCSANOW,
                      [iflag, oflag, cflag, lflag, termios.B115200, termios.B115200, cc])
    return fd


def read_byte(fd, timeout=10.0):
    end = time.time() + timeout
    while time.time() < end:
        b = os.read(fd, 1)
        if b:
            return b[0]
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default="/dev/ttyAMA0")
    ap.add_argument("--file", required=True)
    ap.add_argument("--addr", required=True, help="RAM address, e.g. 0xa6000000")
    args = ap.parse_args()

    with open(args.file, "rb") as f:
        data = f.read()

    fd = open_raw(args.device)
    # Issue the xmdm command (length in hex, no 0x, matching bootloader style).
    cmd = f"xmdm {int(args.addr,0):x} {len(data):x}\r".encode()
    os.write(fd, cmd)
    print(f"sent: {cmd!r}")

    # Wait for 'C' (CRC mode) or NAK.
    start = time.time()
    mode_crc = True
    while True:
        b = read_byte(fd, timeout=15)
        if b == CRC_C:
            mode_crc = True
            break
        if b == NAK:
            mode_crc = False
            break
        if time.time() - start > 20:
            sys.exit("receiver never sent C/NAK — is a capture still holding the port?")

    # Send blocks.
    blocks = [data[i:i+128] for i in range(0, len(data), 128)]
    for n, chunk in enumerate(blocks, start=1):
        chunk = chunk.ljust(128, b"\x1a")  # pad last block with SUB (0x1A)
        header = bytes([SOH, n & 0xFF, 255 - (n & 0xFF)])
        if mode_crc:
            c = crc16_xmodem(chunk)
            trailer = bytes([(c >> 8) & 0xFF, c & 0xFF])
        else:
            trailer = bytes([sum(chunk) & 0xFF])
        for attempt in range(10):
            os.write(fd, header + chunk + trailer)
            r = read_byte(fd, timeout=5)
            if r == ACK:
                break
            if r == CAN:
                sys.exit(f"receiver cancelled at block {n}")
        else:
            sys.exit(f"no ACK for block {n}")
        print(f"block {n}/{len(blocks)} ok")

    os.write(fd, bytes([EOT]))
    read_byte(fd, timeout=5)  # final ACK
    os.close(fd)
    print("done. Verify on serial:  dump", hex(int(args.addr, 0)))


if __name__ == "__main__":
    main()
