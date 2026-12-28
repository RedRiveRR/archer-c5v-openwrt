# 10 — Lessons learned (our mistakes → rules)

This repository is as much a **record of what went wrong** as a how-to. Every rule
below was paid for with a real mistake during the recovery. If you take nothing else
from this repo, take this chapter.

## 1. Don't write UBI raw with the wrong geometry — this is what bricked the device

**What happened:** an earlier flash wrote the UBI rootfs **raw**, with a **512-byte
subpage geometry**, onto a NAND whose driver expects `vid_hdr_offset = 2048`. UBI
rejected every block (`bad VID header offset 512, expected 2048`), the kernel
panicked, and the box fell into a boot loop.

**Rule:** write UBI with `sysupgrade` / `ubiformat`, which apply the device's own
correct geometry. **Never** `dd`/`nandwrite` a UBI image onto NAND by hand unless you
have explicitly matched the subpage/`vid_hdr_offset` geometry. This single mistake is
the reason this whole repo exists.

## 2. Don't call a blinking-LED loop "dead" before reading the serial log

**What happened:** the device looked bricked beyond repair. The serial boot log
showed the **kernel booting fine** — only UBI failed. It was recoverable all along.

**Rule:** get a serial console and read the actual boot log **before** concluding
anything. A 2-second LED loop is usually a kernel panic, not dead silicon.

## 3. Respect the rescue httpd's quirks instead of fighting them

**What happened:** uploads hung, "appended" onto stale RAM, and we chased phantom
"finalize" messages — several wasted attempts.

**Rules:**
- Pad the httpd body to a **multiple of 8192**, or it hangs on the last chunk.
- Uploads **append**; only `re` (or a real reboot) resets the write pointer.
- Put a **unique marker** before the file and verify with `dump` — don't trust the
  presence/absence of any log line.

## 4. Don't hand-poke RAM with `memwl`

**What happened:** a manual `memwl` write threw an `Undefined Exception` and wedged
the bootloader.

**Rule:** move data with the httpd + XMODEM-mover path, not `memwl`.

## 5. Check the image's load address before you jump

**What happened:** the initramfs is linked for `0x84000000`, but httpd lands the file
lower. Jumping to the wrong address goes nowhere; we needed a relocator ("mover").

**Rule:** know your image's `CONFIG_ZBOOT_LOAD_ADDRESS`, relocate to it, and verify
the copy's CRC32 before `jump`.

## 6. Never sysupgrade an unstable RAM system

**What happened (and was explicitly guarded against):** the temptation to flash as
soon as OpenWrt booted from RAM. Flashing an unstable system is how boards die.

**Rule:** prove ping + SSH + uptime stability first. Back up all MTD partitions and
verify md5sums. Dry-run (`sysupgrade -T`). **Only then** `sysupgrade -n`.

## 7. Watch your `pkill` patterns

**What happened:** `pkill -f keyspam.sh` matched (and killed) the very shell running
it.

**Rule:** split the pattern so it can't match itself: `P=key; pkill -9 -f "${P}spam"`.

## 8. Loose solderless jumpers break *sending*, not receiving

**What happened:** receiving the log was reliable; sending commands was intermittent,
which looked like a dead bootloader.

**Rule:** reseat the wires, ensure a solid common ground, and use a CR key-spam to
punch through to `bldr>`. If you only ever receive and never send, suspect the wiring,
not the board.

## 9. Don't guess the WAN VLAN — try both

**What happened:** it was unknown whether the ISP hand-off was tagged (`eth0.35`) or
untagged (`eth0`).

**Rule:** if you can't confirm, define both PPPoE interfaces and let whichever links
up win, then delete the unused one. (See [08-main-router-setup.md](08-main-router-setup.md).)

---

### The four rules that actually saved the board

1. **Serial console before conclusions.**
2. **Prove RAM OpenWrt stable before any `sysupgrade`.**
3. **Back up every MTD partition; verify md5sums.**
4. **Verify with `dump`/checksums — never trust the absence of an error.**
