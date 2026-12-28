# 06 — The mover & XMODEM transfer

## Why a mover is needed

The rescue httpd drops your file at roughly `0x80020000 + offset`, but the OpenWrt
initramfs is linked to execute at **`0x84000000`**
(`CONFIG_ZBOOT_LOAD_ADDRESS=0x84000000`). The bootloader has no single "copy this
block" command, and hand-poking memory with `memwl` proved unsafe (it threw an
`Undefined Exception`). So the reliable path is a tiny **MIPS relocator program** —
the "mover" — uploaded over XMODEM and run with `jump`.

## What the mover does

1. Copies the image from the httpd landing address up to `0x84000000`.
2. Flushes CPU caches (so the copied code/data is coherent before you jump to it).
3. Computes a **CRC32** of the copy and writes a small result record to
   `0xa0020200`:
   ```
   [ CRC32 ] [ copied size ] [ "COPY" ]
   ```
   The ASCII `COPY` marker is the "I finished" signal; the CRC lets you confirm the
   copy is byte-perfect against your initramfs's known CRC32.

The mover is a handful of hundred bytes of position-independent MIPS code. Build your
own from the documented behaviour, or adapt an existing relocator — **do not blindly
run a stranger's binary on your board.** Treat any prebuilt mover as untrusted and
verify it.

## Sending it over XMODEM

The bootloader becomes an XMODEM receiver with:

```
xmdm <addr> <length>
```

Then the host sends the file in **XMODEM-CRC** mode (128-byte blocks, last block
padded with `0x1A`), finishing with `EOT`. A minimal sender is in
[../scripts/xmodem_send.py](../scripts/xmodem_send.py); it opens the serial port in
raw mode, issues `xmdm`, waits for the receiver's `C`/`NAK`, sends the blocks, and
ends with `EOT`.

> **Stop your serial capture first.** Two processes cannot own the port at once;
> XMODEM will fail silently if a `cat`/terminal is still reading.

## Verifying the result

After `jump <mover_addr>`:

```
dump 0xa0020200      # [CRC32][size]["COPY"]
dump 0x84000000      # first bytes of the relocated image
```

- The CRC32 at `0xa0020200` **must equal** your initramfs's CRC32. If it matches,
  the copy is exact and `jump 0x84000000` is safe.
- `43 4f 50 59` = ASCII `COPY` confirms the mover ran to completion.

Only after both checks pass do you boot the image
([05-recovery-steps.md](05-recovery-steps.md), step 5).
