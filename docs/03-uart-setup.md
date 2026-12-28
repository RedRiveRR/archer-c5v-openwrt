# 03 — Solderless UART setup

You need a serial console at **115200 8N1**. Any 3.3 V USB-TTL adapter works; this
guide used a **Raspberry Pi**'s GPIO UART as the serial device, with jumper wires
pressed onto the board header (no soldering).

## Wiring

Find the 4-pin UART header on the C5v board (GND / TX / RX / VCC — probe with a
multimeter or check the device's OpenWrt wiki page to identify pins).

| C5v header | Your adapter |
|---|---|
| GND | GND |
| TX (board → adapter) | RX |
| RX (adapter → board) | TX |
| VCC (3.3 V) | **Leave unconnected** — both sides are self-powered |

- **Do not connect VCC.** Cross TX↔RX. Common ground is required.
- **3.3 V logic only.** A 5 V adapter can damage the SoC.

### If you use a Raspberry Pi as the adapter

- Use the PL011 UART (`/dev/ttyAMA0`), not the mini-UART, for a stable 115200.
- Disable the serial login console and enable the serial hardware in
  `raspi-config` / `config.txt` so Linux doesn't fight you for the port.

## Serial settings

```
115200 baud, 8 data bits, no parity, 1 stop bit, no flow control
```

Minimal capture (Linux):

```sh
stty -F /dev/ttyAMA0 115200 cs8 -cstopb -parenb -crtscts raw -echo
cat /dev/ttyAMA0            # watch the boot log
```

Or use `picocom -b 115200 /dev/ttyAMA0` / `screen /dev/ttyAMA0 115200`.

## Reaching the `bldr>` prompt

The bootloader only listens for an interrupt key for a brief window at power-on.
Reliable approach:

1. Have the capture/console running.
2. Continuously send carriage returns (a "key-spam").
3. Power the board (or soft-reboot with `re` if you already have a prompt).
4. The boot stops at `bldr>`.

Helper scripts (generalized) are in [../scripts/](../scripts/):
`serial_capture.sh`, `serial_keyspam.sh`, `serial_break.sh`.

## Hard-won practical notes

- **One process per port.** Your capture (`cat`) and your XMODEM sender cannot both
  own `/dev/ttyAMA0`. Stop the capture before an XMODEM transfer, restart it after.
- **Loose jumpers make *sending* flaky.** With hand-pressed jumper wires, the
  board→adapter direction (receive) was reliable, but adapter→board (transmit) was
  **intermittent**. If commands don't register, reseat the wires; a key-spam loop
  helps punch through to the prompt. Receiving the log is almost always fine.
- **`re` is your friend.** It soft-reboots the bootloader with no power cycle, which
  is the only clean way to reset the rescue httpd's RAM write pointer (ch. 04).

Next: [04-bootloader-rescue-httpd.md](04-bootloader-rescue-httpd.md).
