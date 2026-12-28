# 11 — UART'sız kurulum mümkün mü? (platform araştırması)

Makul ve sık gelen bir istek: *kasayı açıp seri kablo takmadan OpenWrt kurmak.* Bu
bölüm, C5v için dürüst araştırma yanıtı ve daha geniş EcoNet EN751221 ailesinin ne
yaptığıdır. Bu bir **araştırma + saha deneyimidir**, bir vaat değil.

## Kısa yanıt

**Archer C5v özelinde, belgelenmiş ve güvenilir bir UART'sız ilk kurulum yoktur.**
Üç topluluk portu da UART ile kurar:

- [XperfectTR/openwrt-archer-c5v-phone](https://github.com/XperfectTR/openwrt-archer-c5v-phone)
  — açıkça seri kurulum (`bldr>`'dan `xmdm 80020000 …`, sonra USB bellekten
  installer). Adım adım rehber olsun diye yazılmış ve yine de seri gerektiriyor.
- [ozgunokan/openwrt-tplink-archer-c5v](https://github.com/ozgunokan/openwrt-tplink-archer-c5v)
  — "kurulum UART üzerinden yapılır" (RAM'e aç, yedekle, `sysupgrade`).
- [EmreYavuzalp/openwrt-tplink-archer-c5v](https://github.com/EmreYavuzalp/openwrt-tplink-archer-c5v)
  — kurulum yöntemini hiç yayınlamıyor.

Neden: stok TP-Link web arayüzü imzasız firmware'i reddeder ve bu EcoNet
bootloader'ında seri konsol olmadan tetikleyebileceğin belgeli bir TFTP/web recovery
yoktur.

## Kurtarmamızdan çıkan ince nokta

İmajı UART üzerinden **göndermedik**. initramfs **verisi Ethernet üzerinden**,
bootloader'ın kendi `httpd`'si ile gitti (`bldr>` komut seti `httpd` ve `ipaddr`
içeriyor — ağ yeteneği var). UART yalnızca **komutları yazmak** için kullanıldı:
boot'u `bldr>`'da durdur, `httpd` başlat, mover'ı `xmdm` ile yolla, `jump` ve
doğrulama için `dump`.

Yani asıl engel **geometri hatamız değil** ve **veri yolu değil** — engel
**bootloader konsolunun seri olması**. Bu kartta o komutları UART olmadan sürmenin
kanıtlanmış bir yolu yok.

> Doğru geometriyi baştan bilseydik brick'ten kaçınırdık — ama kurulumu yapmak için
> yine `bldr>`'a (yani UART'a) ihtiyacımız olurdu. "Hatalarımızdan ders çıkarmak"
> süreci **güvenli** yapar, **serisiz** değil.

## EN751221 ailesi ne gösteriyor (gerçek ipuçları)

Aynı SoC ailesinde başka cihazlarda *serisiz* yollar **var** — çünkü farklı ya da
değiştirilmiş bir bootloader çalıştırıyorlar:

| Cihaz | Bootloader | Serisiz yol | Kaynak |
|---|---|---|---|
| Zyxel Keenetic LTE | U-Boot | `tftpboot 81000000 …-initramfs-kernel.bin` (sunucu 192.168.1.2) | [openwrt#25810](https://github.com/openwrt/openwrt/pull/25810) |
| TP-Link Archer XR500v v1 | EcoNet **TCBoot** (`bldr>`), **U-Boot ile değiştirilebilir** | U-Boot sonrası TFTP recovery | [OpenWrt wiki](https://openwrt.org/inbox/toh/tp-link/archer_xr500v_v1) |
| TP-Link Archer VR1200v v2 | TCBoot | initramfs yükle + `jump 80020000` (bizimkiyle aynı fikir) | [OpenWrt wiki](https://openwrt.org/inbox/toh/tp-link/archer_vr1200v) |
| Nokia G-240G-E | TCBoot | `flash 80000 80020000 <len>` sonra `bootImage 0` | [OpenWrt wiki](https://openwrt.org/inbox/toh/bt/g-240g-e_1) |
| Genel EN751221 | — | "generic kernel'i belleğe yükleyip bootloader'dan jump et" | [EcoNet Linux](https://econet-linux.pkt.tv/) |

Bizim C5v'nin bootloader'ı TCBoot / "free bootbase" ailesinde. `help` çıktısı `httpd`,
`ipaddr`, `xmdm`, `flash`, `jump` listeliyor — **ama `tftpboot` yok**. Veriyi ağdan
(httpd) alabiliyor ama yine de ona seriden ulaşıp sürüyorsun.

## UART'sız bir geleceğe tek gerçekçi yol

XR500v emsali anahtar: onun EcoNet TCBoot'u **U-Boot ile değiştirilebiliyor** ve
U-Boot sana **TFTP recovery** veriyor — gerçek bir serisiz yol. Yani prensipte:

1. (Bir kerelik, UART gerekir) bu kartın NAND/ağını destekleyen bir U-Boot kur.
2. Sonrasında U-Boot'un TFTP recovery'si **seri olmadan** yeniden flaşlamaya izin
   verir.

Bu **deneysel ve risklidir** (kötü bir bootloader flaşı, bu repodaki yöntemlerin
ötesinde *gerçekten* brick eden tek şeydir) ve C5v'ye özel yayınlanmış bir U-Boot
portu bulamadık. Burada dürüst bir **araştırma yönü** olarak listelendi, bir prosedür
olarak değil.

## Açık sorular / katkı aranıyor

- C5v'nin stok bootloader'ı güç verilince bir tuş/düğmeyle **otomatik** bir ağ-recovery
  moduna giriyor mu (etkileşimli seri olmadan)? Burada gözlenmedi — doğrulanmadı.
- C5v'nin tam NAND + MT7530 switch'i için güvenli bir **U-Boot** derlemesi var mı?
- Herhangi bir stok-firmware yolu (exploit değil, belgeli bir bakım modu) seri olmadan
  OpenWrt yazmaya izin veriyor mu?

Bunlardan biri hakkında verin varsa lütfen bir issue aç. O zamana dek bu kartta ilk
kurulum için UART'ı **gerekli** say ve o kurulumu güvenli yapmak için
[10. bölümdeki dersleri](10-dersler.md) kullan.
