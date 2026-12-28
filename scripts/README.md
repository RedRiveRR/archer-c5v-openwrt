# scripts/

Generalized helpers used during recovery. **No personal data, IPs, or paths are
baked in** — everything is a command-line argument or a placeholder.

> These are **reference implementations**. Your bootloader's rescue httpd may expect
> a slightly different request shape, and your file sizes/addresses differ. Always
> confirm each step with `dump` on the serial console before trusting it. Read
> [../docs/04-bootloader-rescue-httpd.md](../docs/04-bootloader-rescue-httpd.md) and
> [../docs/05-recovery-steps.md](../docs/05-recovery-steps.md) first.

| Script | Purpose |
|---|---|
| `serial_capture.sh` | Configure the port (115200 8N1 raw) and log the serial output to a file. |
| `serial_keyspam.sh` | Continuously send carriage returns to catch the `bldr>` prompt at boot. |
| `serial_break.sh` | Send a burst of Ctrl-C + CR to interrupt boot into `bldr>`. |
| `upload_initramfs.py` | Build an HTTP upload for the rescue httpd: marker before the file, body padded to a multiple of 8192, file landing at a chosen RAM offset. |
| `xmodem_send.py` | Minimal XMODEM-CRC sender (issues `xmdm`, waits for `C`/`NAK`, sends blocks, `EOT`). |

## Golden rules baked into these tools

- **One process per serial port.** Stop `serial_capture.sh` before running
  `xmodem_send.py`, then restart it.
- **Pad the httpd body to a multiple of 8192** or the upload hangs on the last chunk.
- **Use a unique marker** before the file each upload; `dump` to verify; `re` to
  reset the write pointer between attempts.
- **Never hand-poke RAM with `memwl`.**
