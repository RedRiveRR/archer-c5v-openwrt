# TP-Link Archer C5v — OpenWrt unbrick & main-router guide

A complete, battle-tested walkthrough for **rescuing a bricked TP-Link Archer C5v**
over a solderless serial (UART) console, booting OpenWrt from RAM, flashing it
permanently, and turning the device into your home's **main router** (PPPoE WAN +
Wi-Fi) on an OpenWrt build.

> 🇹🇷 **Türkçe (ana / main):** [README.md](README.md) · Türkçe dökümanlar [docs/tr/](docs/tr/)

This is a **research + experience** repo, not a polished manual. It's written up from
a real recovery of a device stuck in a boot loop — every step here actually worked.
The [troubleshooting chapter](docs/09-troubleshooting.md) collects the dead-ends and
surprises, [lessons learned](docs/10-lessons-learned.md) turns our mistakes into
rules, and [platform research](docs/11-platform-research.md) gives the honest answer
to "can it be installed without UART?" plus EcoNet EN751221 family findings.

---

## ⚠️ Read this first

- **You can permanently destroy the device.** Writing wrong data to NAND, cutting
  power mid-write, or flashing a firmware built for a different board can leave it
  unrecoverable. Proceed only if you accept that risk.
- **A serial (UART) console is effectively mandatory** for recovery. Without it you
  are flashing blind.
- **Do not `sysupgrade` until the RAM-booted OpenWrt is proven stable** (ping + SSH
  working). Flashing an unstable system is how boards die.
- Firmware images, checksums and addresses here are **examples**. Always verify the
  checksum of *your own* downloaded file; never trust a hash from a web page blindly.
- This guide is provided as-is, no warranty. See [LICENSE](LICENSE).

---

## The device at a glance

| | |
|---|---|
| Model | TP-Link Archer C5v |
| SoC | EcoNet EN751221 (MIPS 34Kc, **big-endian**) |
| OpenWrt target | `econet-en751221` |
| Bootloader | `free bootbase version 1.1` — prompt `bldr>` |
| Recovery path | bootloader rescue **httpd** → load initramfs into RAM → `jump` → `sysupgrade` |
| WAN (as a router) | Ethernet WAN only (no usable DSL in this build); PPPoE over VLAN on `eth0` |

Full hardware/flash details: [docs/01-hardware.md](docs/01-hardware.md).

---

## What happened (the short version)

1. A previous flash wrote the UBI rootfs with the **wrong NAND geometry**
   (`vid_hdr_offset` 512 instead of 2048). The kernel booted but UBI could not
   attach → kernel panic → ~2-second boot loop (all LEDs blinking).
   → [docs/02-why-it-bricked.md](docs/02-why-it-bricked.md)
2. Recovery: a solderless UART console to reach `bldr>`, the bootloader's rescue
   **httpd** to drop an OpenWrt **initramfs** image into RAM, a tiny **mover**
   program (loaded via XMODEM) to relocate it to the kernel's load address, then
   `jump` to boot OpenWrt entirely from RAM.
3. With OpenWrt running from RAM and **proven stable**, a real `sysupgrade`
   rewrote the flash with the **correct geometry**, fixing the broken UBI for good.
4. The recovered device was then configured as the **main home router**: PPPoE WAN,
   NAT, DHCP, and Wi-Fi.

---

## Table of contents

| # | Chapter | What it covers |
|---|---------|----------------|
| 01 | [Hardware & flash layout](docs/01-hardware.md) | SoC, bootloader, MTD partitions, RAM address map |
| 02 | [Why it bricked](docs/02-why-it-bricked.md) | The UBI `vid_hdr_offset` 512-vs-2048 root cause |
| 03 | [Solderless UART setup](docs/03-uart-setup.md) | Wiring a Pi (or USB-TTL) to the board's serial header |
| 04 | [Bootloader rescue httpd](docs/04-bootloader-rescue-httpd.md) | How the in-ROM HTTP uploader actually behaves (reverse-engineered) |
| 05 | [Recovery, step by step](docs/05-recovery-steps.md) | The exact working sequence from `bldr>` to a RAM OpenWrt |
| 06 | [Mover & XMODEM](docs/06-mover-xmodem.md) | Why a relocator is needed and how it's verified |
| 07 | [Backup & sysupgrade](docs/07-backup-sysupgrade.md) | Dumping MTD backups, dry-run, permanent flash, reboot test |
| 08 | [Main-router setup](docs/08-main-router-setup.md) | PPPoE WAN, firewall/NAT, Wi-Fi, seamless SSID migration |
| 09 | [Troubleshooting & real scenarios](docs/09-troubleshooting.md) | Every dead-end we hit and how we got out |
| 10 | [Lessons learned](docs/10-lessons-learned.md) | Our mistakes turned into concrete rules |
| 11 | [Platform research](docs/11-platform-research.md) | "Can it be done without UART?" + EcoNet EN751221 family findings |

Helper scripts (generalized, no personal data): [scripts/](scripts/).

---

## Quick start (if you already have a serial console)

```text
# at the bldr> prompt
re                       # soft-reboot the bootloader to reset the httpd write pointer
httpd                    # start the rescue HTTP server
# upload your OpenWrt *initramfs* image so it lands at the RAM address (see ch. 04–05)
# load + run the mover via XMODEM to relocate it to the kernel load address (ch. 06)
jump 0x84000000          # boot OpenWrt from RAM
# verify it is STABLE (ping + ssh), take MTD backups, then:
sysupgrade -n /tmp/openwrt-...-squashfs-sysupgrade.bin
```

Do **not** run this blind — read chapters 04–07 first.

---

## Contributing

Corrections, additional scenarios, and results on neighbouring boards
(other EcoNet EN751221 devices) are welcome. Please keep personal data
(credentials, public IPs, SSIDs, MAC addresses) out of issues and PRs.

## License

[MIT](LICENSE). Documentation and scripts may be reused with attribution.

## Credits & sources

**Be clear about what came from where:**

- The **device support itself** — the OpenWrt `econet-en751221` target and the
  Archer C5v profile — is **not** this repo's work. It comes from the OpenWrt
  project and the contributors below. You get your firmware images from them, not
  from here.
- The **recovery technique** documented here (the bootloader rescue-httpd behaviour,
  the RAM-relocation "mover", the exact `bldr>` sequence, the UBI geometry
  diagnosis) was worked out empirically during a real unbrick of a boot-looping
  C5v. That's the original contribution of this repository.

### Thank you to

- **The [OpenWrt project](https://openwrt.org/)** and everyone maintaining the
  `econet` / EN751221 platform.
- **[@EmreYavuzalp](https://github.com/EmreYavuzalp)** — brought the Archer C5v to
  OpenWrt: upstream PR [openwrt/openwrt#25889](https://github.com/openwrt/openwrt/pull/25889)
  (new target: TP-Link Archer C5v) and PR
  [#25704](https://github.com/openwrt/openwrt/pull/25704) (bringing up the EN751221's
  second VPE). Also a device port repo:
  [EmreYavuzalp/openwrt-tplink-archer-c5v](https://github.com/EmreYavuzalp/openwrt-tplink-archer-c5v).
- **[@XperfectTR](https://github.com/XperfectTR)** —
  [openwrt-archer-c5v-phone](https://github.com/XperfectTR/openwrt-archer-c5v-phone):
  an OpenWrt build for the C5v with a working analog phone port (SIP, caller ID),
  and a serial-plus-USB NAND install guide that is valuable prior art for anyone
  installing (rather than rescuing) this board.
- Additional community ports and mirrors for the same hardware (and the Vestel
  16DGW9000 clone):
  [@ozgunokan](https://github.com/ozgunokan/openwrt-tplink-archer-c5v),
  [@echza](https://github.com/echza/openwrt-tplink-archer-c5v),
  [@woguz](https://github.com/woguz/openwrt-vestel-16dgw9000).

> **Status note (as of late 2026):** mainline merge of the C5v target was still in
> flight (PR #25889) and several community forks provided working builds. Check the
> current status on GitHub and the [OpenWrt Table of Hardware](https://openwrt.org/toh/start)
> before you flash.

This repository is an independent community guide and is not affiliated with
TP-Link or OpenWrt.
