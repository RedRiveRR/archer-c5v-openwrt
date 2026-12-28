# 05 — Recovery, step by step

This is the exact sequence that took the device from a boot loop to a RAM-booted
OpenWrt. Read [04](04-bootloader-rescue-httpd.md) and [06](06-mover-xmodem.md) first.

## 0. Prerequisites

- Serial console at 115200 ([03](03-uart-setup.md)).
- An OpenWrt **initramfs** image for `econet-en751221` / `tplink,archer-c5v`
  (the `...-initramfs-kernel.bin` style image that boots from RAM).
- The **mover** relocator ([06](06-mover-xmodem.md)).
- A capture/console you can start and stop.

> Addresses below (`0x80020000`, `0x84000000`, `0xa6000000`, `0xa0020200`) are this
> board's; your file sizes and padding will differ. Verify every step with `dump`.

## 1. Get to `bldr>`

Run a key-spam (continuous carriage returns) and `re` (or power-on). The boot stops
at `bldr>`. If sending is flaky, reseat the UART jumpers (ch. 03).

## 2. Upload the initramfs into RAM via httpd

Stop your serial capture first (one process per port), then:

```
# at bldr>
re            # clean write pointer
httpd         # start rescue server
# from the host: upload the initramfs so the file lands at a known RAM address,
# with a unique marker right before it, and the body padded to a multiple of 8192.
```

The [`scripts/upload_initramfs.py`](../scripts/upload_initramfs.py) helper builds the
request, inserts the marker, and pads the body.

### Verify

```
dump <marker_address>
```

You should see your unique marker followed by the **first bytes of the initramfs**.
If so, the upload is complete and correct. Restart your capture afterwards.

## 3. Load the mover via XMODEM

The initramfs is linked to run at `0x84000000`, but httpd put it lower. A small
**mover** program copies it up and verifies it. Load the mover with `xmdm`:

```
# at bldr>
xmdm 0xa6000000 <mover_length>
# host sends the mover over XMODEM (CRC mode)
```

See [06-mover-xmodem.md](06-mover-xmodem.md) for the sender and details.

### Verify

```
dump 0xa6000000     # should show the mover's first instructions
```

## 4. Run the mover — relocate to the kernel load address

```
jump 0xa6000000
```

The mover copies the image from the httpd address up to `0x84000000`, flushes caches,
computes a CRC32 of the copy, and writes `[CRC32][copied size]["COPY"]` to
`0xa0020200`.

### Verify

```
dump 0xa0020200     # [CRC32] [size] ["COPY"] — CRC must match your initramfs
dump 0x84000000     # first bytes of the relocated image
```

If the CRC32 at `0xa0020200` equals your initramfs's known CRC32, the copy is
byte-perfect. Only then continue.

## 5. Boot OpenWrt from RAM

```
jump 0x84000000
```

OpenWrt boots entirely from RAM. By default it comes up at `192.168.1.1` with an
**open** (password-less) SSH. You'll see UBI attach errors for the on-flash volume —
**ignore them**, the flash is still broken; initramfs doesn't need it.

### Prove stability BEFORE flashing

- `ping` the device from your host.
- SSH in.
- Confirm it stays up.

**Do not flash an unstable RAM system.** This was an explicit rule during the real
recovery and it's the difference between a fixed router and a dead one.

## 6. Back up and flash permanently

Continue with [07-backup-sysupgrade.md](07-backup-sysupgrade.md).
