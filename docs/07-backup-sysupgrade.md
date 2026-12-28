# 07 — Backup & permanent flash (sysupgrade)

Do this **only after** the RAM-booted OpenWrt is proven stable (ping + SSH). Order:
back up first, dry-run next, real flash last.

## 1. Back up every MTD partition

From the RAM OpenWrt, read each partition and copy it off the device:

```sh
# on the device
cat /proc/mtd                         # see the partitions
for i in 0 1 2 3 4 5 6; do
  dd if=/dev/mtd$i of=/tmp/mtd$i.bin bs=64k 2>/dev/null
  md5sum /dev/mtd$i /tmp/mtd$i.bin
done
# then scp /tmp/mtd*.bin off to your host
```

- **Verify md5sums** (device partition vs. copied file) match.
- Keep the bootloader and the radio-calibration/board-data partitions especially
  safe — losing Wi-Fi calibration is painful to recover.

## 2. Get the right sysupgrade image

Use an OpenWrt **squashfs-sysupgrade** image for
`econet-en751221` / `tplink,archer-c5v`. See the
[Credits & sources](../README.md#credits--sources) for where device support /
builds come from. **Verify the checksum of the file you downloaded.**

Copy it to the device and re-check:

```sh
# from host
scp openwrt-...-tplink_archer-c5v-squashfs-sysupgrade.bin root@192.168.1.1:/tmp/fw.bin
# on device
md5sum /tmp/fw.bin        # compare to the published checksum
```

## 3. Dry-run (validate the image for this board)

```sh
sysupgrade -T /tmp/fw.bin
```

Must return success. If it rejects the image, **stop** — you have the wrong file.

## 4. Flash for real

```sh
sysupgrade -n /tmp/fw.bin
```

- `-n` = **do not** keep settings — a clean install. Because the brick was a broken
  UBI, a clean write is what you want: `sysupgrade`/`ubiformat` reformats the NAND
  with the **correct geometry** (`vid_hdr_offset = 2048`), fixing the original fault
  (see [02-why-it-bricked.md](02-why-it-bricked.md)).
- The device reboots into the freshly flashed OpenWrt: UBI attaches, `/overlay` is
  mounted read-write, Wi-Fi and `br-lan` come up.

## 5. Reboot test (prove it's permanent)

Power-cycle (or `reboot`) and confirm:

- ping + SSH work,
- UBI attaches cleanly (one volume),
- `/overlay` is read-write (settings will persist),
- uptime resets (it really rebooted from flash, not RAM).

If all pass, the device is fully recovered and running OpenWrt from flash.

Next, make it your router: [08-main-router-setup.md](08-main-router-setup.md).
