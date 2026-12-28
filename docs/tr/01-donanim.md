# 01 — Donanım ve flash düzeni

## SoC ve CPU

- **SoC:** EcoNet EN751221
- **CPU:** MIPS 34Kc, **big-endian** (önemli — BE toolchain/imaj kullan)
- **OpenWrt hedefi:** `econet-en751221`, cihaz `tplink,archer-c5v`

Big-endian önemlidir: adresler, CRC'ler ve imaj başlıkları hep BE'dir. Bir değer
"bayt sırası ters" gibi görünüyorsa sebebi budur.

## Bootloader

- Banner: `free bootbase version 1.1`
- Komut istemi: `bldr>`
- Açılışın ilk anında seri konsola sürekli bir tuş (carriage return) basarak
  ulaşırsın. Bkz. [03-uart-kurulumu.md](03-uart-kurulumu.md).

### Bootloader komut seti (`help`)

```
re        memrl     dump      flash     bdstore   bdswitch  miiw      httpd
go        memwl     memtest   imginfo   bdshow    xmdm      cpufreq   mtd
decomp                                                      ipaddr    ddrdrv
```

Kurtarmada gerçekten işe yarayanlar:

| Komut | İşlev |
|---|---|
| `re` | Bootloader'ı **yazılımdan yeniden başlat** (fişe dokunmadan). Rescue httpd'nin RAM yazma işaretçisini sıfırlayan tek temiz yol. |
| `httpd` | ROM içi rescue HTTP sunucusunu başlat. |
| `dump <adres>` | RAM'i hexdump — ana doğrulama aracın. |
| `xmdm <adres> <uzunluk>` | `<uzunluk>` baytı XMODEM ile `<adres>`'e al. |
| `jump <adres>` | `<adres>`'teki koda atla. |

> ⚠️ **Elle RAM yazmak için `memwl` kullanma.** Testlerde başıboş bir `memwl`
> yazması `Undefined Exception` fırlattı ve bootloader'ı kitledi (reset gerekti).
> Elle bellek yazmak yerine httpd + XMODEM yolunu kullan.

## RAM adres haritası (kurtarmada kullanılan)

| Adres | Anlamı |
|---|---|
| `0x80020000` | Rescue httpd'nin yüklenen HTTP isteğini yazmaya başladığı yer |
| `0x80020000 + ofset` | Yüklediğin **dosyanın** gerçekte düştüğü yer (ofset = HTTP başlık + dosyadan önceki dolgu) |
| `0x84000000` | Kernel yük adresi — OpenWrt initramfs `CONFIG_ZBOOT_LOAD_ADDRESS=0x84000000` ile linklenir |
| `0xa6000000` | **Mover** taşıyıcısının yüklendiği yer (örnek) |
| `0xa0020200` | Mover'ın doğrulama için sonucunu (CRC32 + kopyalanan boyut + ASCII imza) yazdığı yer |

Bu adresler bu kartın/bootloader'ın özellikleridir ve paylaşılması güvenlidir;
kurtarmayı tekrarlanabilir kılan tam da bunlardır.

## Flash (NAND / MTD) düzeni

Tam bölüm boyutları firmware'e göre biraz değişir, ama düzen kabaca:

| MTD | Tipik ad | Not |
|---|---|---|
| mtd0 | `boot` | bootloader |
| mtd1 | `kernel` | |
| mtd* | `rootfs` / `ubi` | **UBI** cildi — yanlış geometriyle yazınca bozulan budur |
| mtd* | config / radyo kalibrasyonu | kart verisi, Wi-Fi kalibrasyonu — **yedekle, körlemesine silme** |

Cihazdaki gerçek düzeni şununla oku:

```sh
cat /proc/mtd
```

**Kilit nokta:** bu NAND'deki UBI cildi `vid_hdr_offset = 2048` bekler. 512 baytlık
subpage geometrisi için yazılmış ham bir imaj bağlanmaz. Cihazın brick olmasının
tüm nedeni budur — bkz. [02-brick-nedeni.md](02-brick-nedeni.md).
