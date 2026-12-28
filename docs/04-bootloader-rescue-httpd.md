# 04 — Bootloader rescue httpd (reverse-engineered behaviour)

The bootloader's `httpd` command starts an in-ROM HTTP server that writes an
uploaded file into RAM. Its behaviour isn't documented anywhere, so here is what was
determined by experiment. Understanding this is what makes the recovery reliable
instead of luck.

## Network stack

- lwIP-based, with a small `PBUF_POOL_BUFSIZE` (≈256).
- It writes the **entire HTTP request** (headers **and** body) into RAM starting at
  a **fixed** address, `0x80020000`. The request bytes land there in order.

## Where your file actually lands

Because the whole request is written from `0x80020000`, your **file** starts after
the HTTP head and any padding you put before it:

```
file_RAM_address = 0x80020000 + (len(HTTP head) + len(padding before file))
```

So you control the file's RAM address by controlling how many bytes precede it.
Pick the padding so the file lands at a known, convenient address, and **verify with
`dump`** before doing anything else.

## Body-read behaviour (the critical gotcha)

- The server reads the body in **8192-byte chunks**.
- If the body length is **not a multiple of 8192**, it **hangs** on the final
  partial chunk.
  → **Pad the body up to a multiple of 8192** (e.g. with newline bytes). The
  uploader script in [../scripts/](../scripts/) computes this padding automatically.
- Uploads **append** in RAM across requests — a second upload does not overwrite the
  first; it piles on after it. The **only** things that reset the write pointer are
  a real reboot or the `re` command.

## Don't wait for a "finalize" message

Messages like `rcvdata_size` / `Check data fail` are emitted on malformed sizes. In
a correct upload they **never appear** — and their absence does **not** mean failure.
**Verification = `dump` the RAM address and see your bytes**, not a log line.

## Stale-RAM / append confusion → use a unique marker

Because uploads append and DRAM can hold stale data from earlier attempts, "is the
*right* file really at the right address?" is a real question. The robust answer:
write a **unique magic marker immediately before the file** in each upload, e.g.:

```
MARKER = ("MG" + <unique-nonce> + "MG")   padded to a fixed length
```

Then `dump` the address just before the file and confirm you see the marker followed
by your file's first bytes. If you see an old marker (or garbage), you're looking at
a stale/append artifact — `re` and start clean.

## The clean upload recipe

1. `re` — reboot the bootloader so the write pointer is at `0x80020000`.
2. `httpd` — start the server.
3. Upload **once**: `[HTTP head][padding + unique marker][FILE][pad to ×8192]`.
4. `dump <marker address>` — confirm marker + file's first bytes.

Details and the exact sequence used: [05-recovery-steps.md](05-recovery-steps.md).
