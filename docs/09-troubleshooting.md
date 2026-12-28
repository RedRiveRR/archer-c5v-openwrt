# 09 — Troubleshooting & real scenarios

Every item here is something that actually happened or bit us during the recovery.
Read it before you assume the worst.

## "All LEDs blink ~every 2 seconds, nothing on the network"

A kernel-panic boot loop, **not** a dead board. Get a serial console and read the
log. If the kernel boots and only UBI fails to attach, the device is recoverable
(see [02](02-why-it-bricked.md)).

## "UBI attach errors even in the rescue image"

Expected. The **initramfs** runs from RAM and doesn't use the flash UBI, which is
still broken at that point. You only fix the flash UBI later, with `sysupgrade`.

## "bad VID header offset 512, expected 2048"

The root cause of the brick: a UBI image written with the wrong NAND geometry. Don't
try to "patch" it — reformat with a real `sysupgrade`/`ubiformat` from a working
(RAM) OpenWrt, which uses the correct `vid_hdr_offset = 2048`.

## "The httpd upload hangs / never finishes"

Your body length isn't a multiple of **8192**. Pad it up (the uploader script does
this). Also: don't wait for a "finalize"/"Check data" message — it won't come on a
good upload. **Verify with `dump`**, not with log lines.

## "The uploaded file looks wrong / mixed with old data"

Uploads **append** in RAM and DRAM holds stale bytes. Use a **unique marker** before
the file each time, `dump` to confirm it, and `re` (soft reboot) to get a clean write
pointer before re-uploading. (See [04](04-bootloader-rescue-httpd.md).)

## "Commands don't register on the serial console"

With solderless jumper wires, the **transmit** direction (host→board) is often
intermittent while **receive** is fine. Reseat the wires; run a carriage-return
key-spam to punch through to `bldr>`. Check your TX↔RX crossing and common ground.

## "`memwl` threw an Undefined Exception"

Don't hand-write RAM with `memwl` for this job. Use the httpd + XMODEM-mover path.
If the bootloader wedges, `re` or power-cycle and start over.

## "XMODEM transfer fails"

Something else owns the serial port. Kill your capture/terminal (one process per
port), then run the sender. Make sure you're in XMODEM-**CRC** mode.

## "I killed my own ssh/shell with pkill"

Watch your `pkill -f` patterns — `pkill -f keyspam.sh` can match the very shell
you're typing in. Split the pattern so it can't match itself, e.g.
`P=key; pkill -9 -f "${P}spam"`.

## "The CRC after the mover doesn't match"

The copy is not byte-perfect — do **not** `jump` to it. Re-check that the httpd
upload landed correctly (marker + first bytes), re-run the mover, and only boot when
`0xa0020200` shows your initramfs's exact CRC32.

## Main-router / PPPoE scenarios

- **No internet after swapping in the C5v:** most often the VLAN assumption. Try
  untagged `eth0` vs. tagged `eth0.35` (or run both, see [08](08-main-router-setup.md)).
  Then re-check the PPPoE username/password.
- **Double NAT / some apps misbehave:** you left an upstream router doing NAT too.
  Put the ONT/modem in bridge mode so only the C5v does NAT.
- **This build has no DSL:** the C5v can't terminate a phone line or fiber directly
  here — it needs an Ethernet hand-off on its WAN port.
- **Devices won't auto-reconnect after the swap:** the new SSID/password/encryption
  don't exactly match the old Wi-Fi. Match all three (WPA2) for a seamless migration.

## General rules that saved the board

1. **Serial console before conclusions.**
2. **Prove RAM OpenWrt is stable before you ever `sysupgrade`.**
3. **Back up all MTD partitions first; verify md5sums.**
4. **Verify everything with `dump` / checksums — don't trust the absence of errors.**
