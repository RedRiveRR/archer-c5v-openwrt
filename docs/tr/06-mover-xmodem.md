# 06 — Mover ve XMODEM transferi

## Mover neden gerekir

Rescue httpd dosyanı kabaca `0x80020000 + ofset`'e bırakır, ama OpenWrt initramfs
**`0x84000000`**'da çalışmak üzere linklenmiştir
(`CONFIG_ZBOOT_LOAD_ADDRESS=0x84000000`). Bootloader'ın tek seferlik bir "şu bloğu
kopyala" komutu yok ve belleği elle `memwl` ile dürtmek güvensiz çıktı (`Undefined
Exception` fırlattı). Dolayısıyla güvenilir yol, XMODEM ile yüklenip `jump` ile
çalıştırılan küçük bir **MIPS taşıyıcı programıdır** — "mover".

## Mover ne yapar

1. İmajı httpd'nin bıraktığı adresten `0x84000000`'a kopyalar.
2. CPU önbelleklerini flush eder (atlamadan önce kopyalanan kod/veri tutarlı olsun).
3. Kopyanın **CRC32**'sini hesaplar ve `0xa0020200`'e küçük bir sonuç kaydı yazar:
   ```
   [ CRC32 ] [ kopyalanan boyut ] [ "COPY" ]
   ```
   ASCII `COPY` imzası "bitti" sinyalidir; CRC ise kopyanın initramfs'inin bilinen
   CRC32'sine karşı bit-bit doğru olduğunu teyit etmeni sağlar.

Mover birkaç yüz baytlık, konuma bağımsız (position-independent) MIPS kodudur.
Belgelenen davranıştan kendininkini derle ya da mevcut bir taşıyıcıyı uyarla —
**bir yabancının binary'sini körlemesine kartında çalıştırma.** Hazır herhangi bir
mover'ı güvenilmez say ve doğrula.

## XMODEM ile gönderme

Bootloader şununla XMODEM alıcısı olur:

```
xmdm <adres> <uzunluk>
```

Sonra host dosyayı **XMODEM-CRC** modunda gönderir (128 baytlık bloklar, son blok
`0x1A` ile doldurulur), `EOT` ile biter. Minimal bir gönderici
[../../scripts/xmodem_send.py](../../scripts/xmodem_send.py) içinde; portu raw modda
açar, `xmdm` komutunu verir, alıcının `C`/`NAK`'ını bekler, blokları gönderir ve
`EOT` ile bitirir.

> **Önce seri yakalamayı durdur.** İki süreç portu aynı anda sahiplenemez; bir
> `cat`/terminal hâlâ okuyorsa XMODEM sessizce başarısız olur.

## Sonucu doğrulama

`jump <mover_adresi>`'nden sonra:

```
dump 0xa0020200      # [CRC32][boyut]["COPY"]
dump 0x84000000      # taşınan imajın ilk baytları
```

- `0xa0020200`'deki CRC32 initramfs'inin CRC32'sine **eşit olmalı**. Eşitse kopya
  tamdır ve `jump 0x84000000` güvenlidir.
- `43 4f 50 59` = ASCII `COPY`, mover'ın sonuna kadar çalıştığını teyit eder.

Ancak iki doğrulama da geçtikten sonra imajı aç
([05-kurtarma-adimlar.md](05-kurtarma-adimlar.md), 5. adım).
