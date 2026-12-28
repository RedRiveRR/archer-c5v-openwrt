# 01 — Hardware & flash layout

## SoC and CPU

- **SoC:** EcoNet EN751221
- **CPU:** MIPS 34Kc, **big-endian** (important — use BE toolchains/images)
- **OpenWrt target:** `econet-en751221`, device `tplink,archer-c5v`

Big-endian matters: addresses, CRCs and image headers are all BE. If a value
"looks byte-swapped," that's why.

## Bootloader

- Banner: `free bootbase version 1.1`
- Prompt: `bldr>`
- You reach it by spamming a key (carriage return) on the serial console during the
  first moment of boot. See [03-uart-setup.md](03-uart-setup.md).

### Bootloader command set (`help`)

```
re        memrl     dump      flash     bdstore   bdswitch  miiw      httpd
go        memwl     memtest   imginfo   bdshow    xmdm      cpufreq   mtd
decomp                                                      ipaddr    ddrdrv
```

Commands that actually matter for recovery:

| Command | Use |
|---|---|
| `re` | **Soft-reboot** the bootloader (no power cycle). The only clean way to reset the rescue httpd's RAM write pointer. |
| `httpd` | Start the in-ROM rescue HTTP server. |
| `dump <addr>` | Hexdump RAM — your main verification tool. |
| `xmdm <addr> <len>` | Receive `<len>` bytes over XMODEM into `<addr>`. |
| `jump <addr>` | Jump to code at `<addr>`. |

> ⚠️ **Avoid `memwl` for manual RAM pokes.** In testing, a stray `memwl` write
> threw an `Undefined Exception` and wedged the bootloader (needed a reset). Use the
> httpd + XMODEM path instead of hand-writing memory.

## RAM address map (used during recovery)

| Address | Meaning |
|---|---|
| `0x80020000` | Where the rescue httpd starts writing the uploaded HTTP request |
| `0x80020000 + offset` | Where your uploaded **file** actually lands (offset = size of HTTP head + padding before the file) |
| `0x84000000` | Kernel load address — the OpenWrt initramfs is linked with `CONFIG_ZBOOT_LOAD_ADDRESS=0x84000000` |
| `0xa6000000` | Where the **mover** relocator is loaded (example) |
| `0xa0020200` | Where the mover writes its result (CRC32 + copied size + an ASCII marker) for verification |

These addresses are properties of this board/bootloader and are safe to share;
they are what make the recovery reproducible.

## Flash (NAND / MTD) layout

The exact partition sizes vary slightly by firmware, but the layout is roughly:

| MTD | Typical name | Notes |
|---|---|---|
| mtd0 | `boot` | bootloader |
| mtd1 | `kernel` | |
| mtd* | `rootfs` / `ubi` | **UBI** volume — this is what gets corrupted by a wrong-geometry write |
| mtd* | config / radio cal | board data, Wi-Fi calibration — **back these up, never wipe blindly** |

Read your real layout on the device with:

```sh
cat /proc/mtd
```

**Key fact:** the UBI volume on this NAND expects `vid_hdr_offset = 2048`. A raw
image written for a 512-byte subpage geometry will not attach. This is the whole
reason the device bricked — see [02-why-it-bricked.md](02-why-it-bricked.md).
