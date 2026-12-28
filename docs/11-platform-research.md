# 11 — Is a UART-less install possible? (platform research)

A common, reasonable wish: *install OpenWrt without opening the case and attaching a
serial cable.* This chapter is the honest research answer for the C5v, plus what the
wider EcoNet EN751221 family does. It is **research + field experience**, not a
promise.

## Short answer

For the **Archer C5v specifically, there is no documented, reliable UART-less first
install.** All three community ports install over UART:

- [XperfectTR/openwrt-archer-c5v-phone](https://github.com/XperfectTR/openwrt-archer-c5v-phone)
  — explicitly a serial install (`xmdm 80020000 …` from `bldr>`, then an installer
  from a USB stick). Written to be the step-by-step guide, and it still needs serial.
- [ozgunokan/openwrt-tplink-archer-c5v](https://github.com/ozgunokan/openwrt-tplink-archer-c5v)
  — "installation is done over UART" (boot to RAM, back up, `sysupgrade`).
- [EmreYavuzalp/openwrt-tplink-archer-c5v](https://github.com/EmreYavuzalp/openwrt-tplink-archer-c5v)
  — does not publish an install method at all.

Why: the stock TP-Link web UI rejects unsigned firmware, and this EcoNet bootloader
has no documented TFTP/web recovery you can trigger without the serial console.

## The subtle point from our recovery

We did **not** push the image over UART. The initramfs **data went over Ethernet**,
through the bootloader's own `httpd` (the `bldr>` command set includes `httpd` and
`ipaddr` — it is network-capable). UART was used only to **type the commands**:
stop boot at `bldr>`, start `httpd`, send the mover via `xmdm`, `jump`, and `dump` to
verify.

So the real blocker is **not** our geometry mistake and **not** the data path — it's
that the **bootloader console is serial**. There is no proven way to drive those
commands without UART on this board.

> If we'd known the correct geometry from the start, we'd simply have avoided the
> brick — but we'd still have needed `bldr>` (i.e. UART) to do the install. "Learning
> from our mistakes" makes the process **safe**, not **serial-free**.

## What the EN751221 family shows (the real leads)

The same SoC family *does* have serial-less paths on other devices — because they run
a different or replaced bootloader:

| Device | Bootloader | Serial-less path | Source |
|---|---|---|---|
| Zyxel Keenetic LTE | U-Boot | `tftpboot 81000000 …-initramfs-kernel.bin` (server at 192.168.1.2) | [openwrt#25810](https://github.com/openwrt/openwrt/pull/25810) |
| TP-Link Archer XR500v v1 | EcoNet **TCBoot** (`bldr>`), **replaceable with U-Boot** | TFTP recovery filename after U-Boot | [OpenWrt wiki](https://openwrt.org/inbox/toh/tp-link/archer_xr500v_v1) |
| TP-Link Archer VR1200v v2 | TCBoot | load initramfs + `jump 80020000` (same idea as ours) | [OpenWrt wiki](https://openwrt.org/inbox/toh/tp-link/archer_vr1200v) |
| Nokia G-240G-E | TCBoot | `flash 80000 80020000 <len>` then `bootImage 0` | [OpenWrt wiki](https://openwrt.org/inbox/toh/bt/g-240g-e_1) |
| Generic EN751221 | — | "load the generic kernel into memory and jump to it from the bootloader" | [EcoNet Linux](https://econet-linux.pkt.tv/) |

Our C5v's bootloader is in the TCBoot / "free bootbase" family. Its `help` lists
`httpd`, `ipaddr`, `xmdm`, `flash`, `jump` — **but no `tftpboot`**. It can take data
over the network (httpd), yet you still reach and drive it from serial.

## The only realistic route to a UART-less future

The XR500v precedent is the key: its EcoNet TCBoot can be **replaced with U-Boot**,
and U-Boot gives you **TFTP recovery** — a genuine serial-less path. So, in principle:

1. (One-time, needs UART) install a U-Boot that supports this board's NAND/network.
2. After that, U-Boot's TFTP recovery lets you re-flash **without serial**.

This is **experimental and risky** (a bad bootloader flash is the one thing that
*really* bricks a device beyond the methods in this repo), and no one has published a
U-Boot port specifically for the C5v that we found. It is listed here as an honest
**research direction**, not a procedure.

## Open questions / help wanted

- Does the C5v's stock bootloader enter any **automatic** network-recovery mode on a
  key/button at power-on (no interactive serial)? Not observed here — unconfirmed.
- Is there a safe **U-Boot** build for the C5v's exact NAND + MT7530 switch?
- Does any stock-firmware path (a documented maintenance mode, not an exploit) allow
  writing OpenWrt without serial?

If you have data on any of these, please open an issue. Until then, treat UART as
**required** for the first install on this board, and use the
[lessons in chapter 10](10-lessons-learned.md) to make that install safe.
