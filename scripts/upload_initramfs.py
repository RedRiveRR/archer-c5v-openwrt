#!/usr/bin/env python3
"""
upload_initramfs.py — upload an image into the C5v bootloader's rescue httpd so the
file lands at a chosen RAM address.

How the rescue httpd behaves (see ../docs/04-bootloader-rescue-httpd.md):
  * It writes the ENTIRE HTTP request (headers + body) into RAM starting at a fixed
    base address (0x80020000 on this board).
  * It reads the body in 8192-byte chunks and HANGS if the body is not a multiple
    of 8192 -> we pad the body with newlines.
  * Uploads APPEND across requests; only a real reboot or `re` resets the pointer.

So the file's RAM address = BASE + (len(head) + len(pre-padding + marker)).
We choose the pre-padding so the file lands where you want, put a unique MARKER
right before the file (to defeat stale-RAM/append confusion), and pad the body.

This is a REFERENCE implementation. Your bootloader's httpd may expect a slightly
different request line/headers; the only thing that truly matters is that the file
bytes end up at the intended offset. VERIFY with `dump <marker_addr>` on serial.

Usage:
  python3 upload_initramfs.py --host 192.168.1.1 --file initramfs.bin \\
      --want-file-offset 0x325 [--base 0x80020000] [--marker-len 17] [--nonce 1234]

--want-file-offset is how many bytes after BASE you want the FILE to start
(i.e. file_addr = base + want_file_offset). The script sizes the pre-padding so
that len(head)+len(pre+marker) == want_file_offset exactly.
"""
import argparse, socket, sys, time


def build_request(image: bytes, want_file_offset: int, marker: bytes) -> bytes:
    # A minimal HTTP head. Its exact text is irrelevant to the httpd (it just copies
    # bytes to RAM); only its LENGTH matters for alignment.
    head = (b"POST / HTTP/1.0\r\n"
            b"Content-Type: application/octet-stream\r\n"
            b"Connection: close\r\n\r\n")
    # Bytes that must sit between end-of-head and start-of-file:
    #   [pre-padding][marker][FILE]
    # We need len(head) + len(pre) + len(marker) == want_file_offset
    need = want_file_offset - len(head) - len(marker)
    if need < 0:
        sys.exit(f"want-file-offset too small: head({len(head)})+marker({len(marker)}) "
                 f"= {len(head)+len(marker)} > {want_file_offset}")
    pre = b"Z" * need

    body = pre + marker + image
    # Pad the body up to a multiple of 8192 so the httpd's last chunk read completes.
    pad = (-len(body)) % 8192
    body += b"\n" * pad

    return head + body


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", required=True, help="rescue httpd IP (e.g. 192.168.1.1)")
    ap.add_argument("--port", type=int, default=80)
    ap.add_argument("--file", required=True, help="initramfs image to upload")
    ap.add_argument("--want-file-offset", required=True,
                    help="file offset after --base, e.g. 0x325")
    ap.add_argument("--base", default="0x80020000",
                    help="httpd RAM write base (default 0x80020000)")
    ap.add_argument("--marker-len", type=int, default=17)
    ap.add_argument("--nonce", default=str(int(time.time()) & 0xFFFF),
                    help="unique id for the marker (default: time-based)")
    args = ap.parse_args()

    base = int(args.base, 0)
    want = int(args.want_file_offset, 0)

    marker = (b"MG" + str(args.nonce).encode() + b"MG")
    marker = marker.ljust(args.marker_len, b"Z")[:args.marker_len]

    with open(args.file, "rb") as f:
        image = f.read()

    req = build_request(image, want, marker)
    file_addr = base + want

    print(f"image           : {args.file} ({len(image)} bytes)")
    print(f"marker          : {marker!r}")
    print(f"file RAM address: {hex(file_addr)}")
    print(f"marker address  : {hex(base + want - len(marker))}  (dump this to verify)")
    print(f"request size    : {len(req)} bytes (body is a multiple of 8192)")

    s = socket.create_connection((args.host, args.port), timeout=30)
    s.sendall(req)
    try:
        s.shutdown(socket.SHUT_WR)
        _ = s.recv(4096)  # response is optional / may be empty; not an error signal
    except OSError:
        pass
    s.close()
    print("uploaded. Now on serial:  dump", hex(base + want - len(marker)))


if __name__ == "__main__":
    main()
