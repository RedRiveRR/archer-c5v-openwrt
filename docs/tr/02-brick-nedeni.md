# 02 — Brick nedeni (kök neden)

## Belirti

Cihaz **boot döngüsünde** takılıydı: tüm LED'ler kabaca iki saniyede bir yanıp
sönüyor, ağ yok, web arayüzü yok.

## Yanlış teşhis (düzeltildi)

İlk varsayım "cihaz öldü / bootloader'da takıldı" oldu. Temiz bir seri boot log'u
bunu çürüttü: **kernel sorunsuz açılıyordu** (OpenWrt, güncel kernel) ve sadece
**UBI rootfs bağlanamıyordu**. Yani kart ölü değildi — kurtarılabilirdi.

Ders: **sonuç çıkarmadan önce seri konsol al ve gerçek boot log'unu oku.**
Yanıp sönen LED döngüsü ölümcül görünür ama genelde değildir.

## Gerçek kök neden

Önceki bir flaş UBI imajını **ham (raw)** ve **512 baytlık subpage geometrisi** ile,
sürücüsü **`vid_hdr_offset = 2048`** bekleyen bir NAND'e yazmış.

Sonuç: kernel yükleniyor ama UBI cildi bağlanamıyor. Tipik seri hatalar:

```
ubi0 error: ubi_io_read_ec_hdr: validation failed for PEB 0
ubi0 error: ubi_attach_mtd_dev: failed to attach mtd<X>, error -22
UBI error: cannot attach mtd<X>
```

ve en belirleyicisi:

```
bad VID header offset 512, expected 2048
```

Geçerli rootfs olmayınca kernel panikliyor → `Rebooting in 1 seconds` → gördüğün
yanıp sönen LED'ler olarak ~2 saniyelik döngü.

> Not: daha sonra **initramfs** kurtarma imajını açtığında, flash'taki cilt için
> **yine** UBI bağlanma hataları görürsün. **Bu normaldir** — flash UBI o noktada
> hâlâ bozuk. initramfs tamamen RAM'den çalışır ve ona ihtiyaç duymaz.

## Ham yazma neden tuzak

`vid_hdr_offset` NAND'in sayfa/subpage geometrisinin bir fonksiyonudur. Yanlış
geometri için üretilmiş bir UBI imajı yazmak — ya da UBI imajını `ubiformat` yerine
düz `nandwrite`/`dd` ile yazmak — VID başlığını yanlış yere koyar. UBI de her fiziksel
silme bloğunu reddeder.

## Çözüm (kavram)

Bozuk UBI'yi onarmanın doğru yolu, **canlı OpenWrt**'nin yeniden yazmasıdır:

- `sysupgrade` (içeride `ubiformat` kullanır) flash'ı **cihazın kendi doğru
  geometrisiyle** (`vid_hdr_offset = 2048`) yeniden biçimlendirir.

Ama `sysupgrade` **çalışan bir OpenWrt** ister ve flash'taki bozuk. Dolayısıyla plan:

```
Bozuk UBI (yanlış geometri)
        │  kernel açılıyor, UBI bağlanmıyor  →  panik / boot döngüsü
        ▼
OpenWrt'yi RAM'den aç (bootloader rescue ile initramfs)   →  böl. 03–06
        │
        ▼
sysupgrade -n  →  UBI'yi doğru geometriyle yeniden yazar   →  böl. 07
        │
        ▼
Kalıcı, çalışan OpenWrt
```

Devam: [03-uart-kurulumu.md](03-uart-kurulumu.md).
