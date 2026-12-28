# 05 — Adım adım kurtarma

Cihazı boot döngüsünden RAM'de açılan bir OpenWrt'ye getiren tam sıra budur. Önce
[04](04-rescue-httpd.md) ve [06](06-mover-xmodem.md)'yı oku.

## 0. Ön koşullar

- 115200 seri konsol ([03](03-uart-kurulumu.md)).
- `econet-en751221` / `tplink,archer-c5v` için bir OpenWrt **initramfs** imajı
  (RAM'den açılan `...-initramfs-kernel.bin` tarzı imaj).
- **Mover** taşıyıcısı ([06](06-mover-xmodem.md)).
- Başlatıp durdurabildiğin bir yakalama/konsol.

> Aşağıdaki adresler (`0x80020000`, `0x84000000`, `0xa6000000`, `0xa0020200`) bu
> kartındır; dosya boyutların ve dolguların farklı olacak. Her adımı `dump` ile
> doğrula.

## 1. `bldr>`'a ulaş

Tuş-spam (sürekli carriage return) ve `re` (ya da güç ver) çalıştır. Boot `bldr>`'da
durur. Gönderme aksıyorsa UART jumper'larını yeniden otur (böl. 03).

## 2. initramfs'i httpd ile RAM'e yükle

Önce seri yakalamayı durdur (port başına tek süreç), sonra:

```
# bldr> isteminde
re            # temiz yazma işaretçisi
httpd         # rescue sunucusunu başlat
# host'tan: initramfs'i, dosya bilinen bir RAM adresine düşecek, hemen önünde
# benzersiz imza olacak ve gövde 8192'nin katına dolacak şekilde yükle.
```

[`scripts/upload_initramfs.py`](../../scripts/upload_initramfs.py) yardımcısı isteği
kurar, imzayı ekler ve gövdeyi doldurur.

### Doğrula

```
dump <imza_adresi>
```

Benzersiz imzanı ve ardından **initramfs'in ilk baytlarını** görmelisin. Görüyorsan
yükleme tam ve doğrudur. Sonra yakalamayı yeniden başlat.

## 3. Mover'ı XMODEM ile yükle

initramfs `0x84000000`'da çalışmak üzere linklenmiştir ama httpd onu daha aşağıya
koydu. Küçük bir **mover** programı onu yukarı kopyalar ve doğrular. Mover'ı `xmdm`
ile yükle:

```
# bldr> isteminde
xmdm 0xa6000000 <mover_uzunlugu>
# host mover'ı XMODEM (CRC modu) ile gönderir
```

Gönderen ve ayrıntılar için [06-mover-xmodem.md](06-mover-xmodem.md).

### Doğrula

```
dump 0xa6000000     # mover'ın ilk komutlarını göstermeli
```

## 4. Mover'ı çalıştır — kernel yük adresine taşı

```
jump 0xa6000000
```

Mover imajı httpd adresinden `0x84000000`'a kopyalar, önbellekleri flush eder, kopyanın
CRC32'sini hesaplar ve `0xa0020200`'e `[CRC32][kopyalanan boyut]["COPY"]` yazar.

### Doğrula

```
dump 0xa0020200     # [CRC32] [boyut] ["COPY"] — CRC initramfs'inle eşleşmeli
dump 0x84000000     # taşınan imajın ilk baytları
```

`0xa0020200`'deki CRC32 initramfs'inin bilinen CRC32'sine eşitse kopya bit-bit
doğrudur. Ancak o zaman devam et.

## 5. OpenWrt'yi RAM'den aç

```
jump 0x84000000
```

OpenWrt tamamen RAM'den açılır. Varsayılan olarak `192.168.1.1`'de, **şifresiz** SSH
ile gelir. Flash'taki cilt için UBI bağlanma hataları görürsün — **görmezden gel**,
flash hâlâ bozuk; initramfs ona ihtiyaç duymaz.

### FLAŞLAMADAN ÖNCE kararlılığı kanıtla

- Host'tan cihazı `ping`le.
- SSH ile bağlan.
- Ayakta kaldığını doğrula.

**Kararsız RAM sistemini flaşlama.** Bu, gerçek kurtarmada açık bir kuraldı ve
düzelmiş router ile ölü kart arasındaki farktır.

## 6. Yedekle ve kalıcı flaşla

Devam: [07-yedek-sysupgrade.md](07-yedek-sysupgrade.md).
