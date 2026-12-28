# 02 — Why it bricked (root cause)

## Symptom

The device was stuck in a **boot loop**: all LEDs blinking roughly every two
seconds, no network, no web UI.

## Misdiagnosis (corrected)

The first assumption was "the device is dead / stuck in the bootloader." A clean
serial boot log disproved that: **the kernel booted fine** (OpenWrt, modern kernel),
and only the **UBI rootfs failed to attach**. So the board was not dead — it was
recoverable.

Lesson: **get a serial console and read the actual boot log before concluding
anything.** A blinking-LED loop looks fatal and usually isn't.

## The real root cause

A previous flash wrote the UBI image **raw**, using a **512-byte subpage geometry**,
onto a NAND whose driver expects **`vid_hdr_offset = 2048`**.

Result: the kernel loads, but UBI cannot attach the volume. Typical serial errors:

```
ubi0 error: ubi_io_read_ec_hdr: validation failed for PEB 0
ubi0 error: ubi_attach_mtd_dev: failed to attach mtd<X>, error -22
UBI error: cannot attach mtd<X>
```

and the tell-tale:

```
bad VID header offset 512, expected 2048
```

With no valid rootfs, the kernel panics → `Rebooting in 1 seconds` → the ~2-second
loop you see as blinking LEDs.

> Note: when you later boot the **initramfs** rescue image, you will *also* see UBI
> attach errors for the on-flash volume. **That is normal** — the flash UBI is still
> broken at that point. initramfs runs entirely from RAM and doesn't need it.

## Why a raw write is the trap

`vid_hdr_offset` is a function of the NAND's page/subpage geometry. Writing a UBI
image that was produced for the wrong geometry — or writing a UBI image with plain
`nandwrite`/`dd` instead of `ubiformat` — puts the VID header in the wrong place.
UBI then rejects every physical erase block.

## The fix (concept)

The correct way to repair a broken UBI is to let the **live OpenWrt** rewrite it:

- `sysupgrade` (which internally uses `ubiformat`) reformats the flash with the
  **device's own correct geometry** (`vid_hdr_offset = 2048`).

But `sysupgrade` needs a **running OpenWrt**, and the on-flash one is broken. So the
plan becomes:

```
Broken UBI (wrong geometry)
        │  kernel boots, UBI won't attach  →  panic / boot loop
        ▼
Boot OpenWrt from RAM (initramfs via bootloader rescue)   →  ch. 03–06
        │
        ▼
sysupgrade -n  →  reformats UBI with correct geometry     →  ch. 07
        │
        ▼
Permanent, working OpenWrt
```

Continue with [03-uart-setup.md](03-uart-setup.md).
