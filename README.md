# TP-Link Archer C5v — OpenWrt kurtarma (unbrick) ve ana router rehberi

Boot döngüsünde **brick olmuş bir TP-Link Archer C5v**'yi lehimsiz seri (UART)
konsolla kurtarmak, OpenWrt'yi RAM'den açmak, kalıcı olarak flaşlamak ve cihazı
evin **ana router'ı** (PPPoE WAN + Wi-Fi) yapmak için uçtan uca, denenmiş bir rehber.

> 🇬🇧 **English:** [README.en.md](README.en.md) · İngilizce dökümanlar [docs/](docs/)

Bu, cilalı bir kılavuz değil; **araştırma + deneyim** reposudur. Boot döngüsüne girmiş
gerçek bir cihazın kurtarılmasından yazıldı — buradaki her adım gerçekten işe yaradı.
[Sorun giderme bölümü](docs/tr/09-sorun-giderme.md) çıkmaz sokakları ve sürprizleri,
[Çıkarılan dersler](docs/tr/10-dersler.md) bizim hatalarımızı → kurallara dönüştürülmüş
halde, [Platform araştırması](docs/tr/11-platform-arastirma.md) ise "UART'sız kurulabilir
mi?" sorusunun dürüst yanıtını ve EcoNet EN751221 ailesi bulgularını toplar.

---

## ⚠️ Önce bunu oku

- **Cihazı kalıcı olarak öldürebilirsin.** NAND'e yanlış veri yazmak, yazma
  ortasında elektriği kesmek ya da başka bir karta ait firmware yazmak cihazı
  kurtarılamaz hale getirebilir. Bu riski kabul ediyorsan devam et.
- **Seri (UART) konsol kurtarma için fiilen zorunludur.** Onsuz körlemesine
  flaşlarsın.
- **RAM'deki OpenWrt kararlı olduğu kanıtlanmadan `sysupgrade` yapma** (ping + SSH
  çalışmalı). Kararsız sistemi flaşlamak kartları böyle öldürür.
- Buradaki firmware imajları, checksum'lar ve adresler **örnektir**. Her zaman
  **kendi indirdiğin dosyanın** checksum'ını doğrula; bir web sayfasındaki hash'e
  körü körüne güvenme.
- Bu rehber olduğu gibi, garantisiz sunulur. Bkz. [LICENSE](LICENSE).

---

## Cihaz özeti

| | |
|---|---|
| Model | TP-Link Archer C5v |
| SoC | EcoNet EN751221 (MIPS 34Kc, **big-endian**) |
| OpenWrt hedefi | `econet-en751221` |
| Bootloader | `free bootbase version 1.1` — komut istemi `bldr>` |
| Kurtarma yolu | bootloader rescue **httpd** → initramfs'i RAM'e yükle → `jump` → `sysupgrade` |
| WAN (router olarak) | Sadece Ethernet WAN (bu derlemede kullanılabilir DSL yok); `eth0` üzerinde VLAN'lı PPPoE |

Ayrıntı: [docs/tr/01-donanim.md](docs/tr/01-donanim.md).

---

## Kısaca ne oldu

1. Önceki bir flaş, UBI rootfs'i **yanlış NAND geometrisiyle** yazmış
   (`vid_hdr_offset` 2048 yerine 512). Kernel açılıyordu ama UBI bağlanamıyordu →
   kernel panik → ~2 saniyelik boot döngüsü (tüm LED'ler yanıp sönüyor).
   → [docs/tr/02-brick-nedeni.md](docs/tr/02-brick-nedeni.md)
2. Kurtarma: `bldr>`'a ulaşmak için lehimsiz UART konsol, bootloader'ın rescue
   **httpd**'si ile OpenWrt **initramfs** imajını RAM'e bırakma, XMODEM ile yüklenen
   küçük bir **mover** programıyla imajı kernel yük adresine taşıma, sonra `jump` ile
   OpenWrt'yi tamamen RAM'den açma.
3. OpenWrt RAM'de çalışırken ve **kararlılığı kanıtlandıktan sonra**, gerçek bir
   `sysupgrade` flash'ı **doğru geometriyle** yeniden yazdı; bozuk UBI kalıcı olarak
   düzeldi.
4. Kurtarılan cihaz **ana ev router'ı** olarak yapılandırıldı: PPPoE WAN, NAT, DHCP
   ve Wi-Fi.

---

## İçindekiler

| # | Bölüm | Kapsam |
|---|-------|--------|
| 01 | [Donanım ve flash düzeni](docs/tr/01-donanim.md) | SoC, bootloader, MTD bölümleri, RAM adres haritası |
| 02 | [Brick nedeni](docs/tr/02-brick-nedeni.md) | UBI `vid_hdr_offset` 512'ye karşı 2048 kök nedeni |
| 03 | [Lehimsiz UART kurulumu](docs/tr/03-uart-kurulumu.md) | Pi (ya da USB-TTL) ile karttaki seri header'ı bağlama |
| 04 | [Bootloader rescue httpd](docs/tr/04-rescue-httpd.md) | ROM içi HTTP yükleyicinin gerçek davranışı (tersine mühendislik) |
| 05 | [Adım adım kurtarma](docs/tr/05-kurtarma-adimlar.md) | `bldr>`'dan RAM OpenWrt'ye tam çalışan sıra |
| 06 | [Mover ve XMODEM](docs/tr/06-mover-xmodem.md) | Neden taşıyıcı gerekir ve nasıl doğrulanır |
| 07 | [Yedek ve sysupgrade](docs/tr/07-yedek-sysupgrade.md) | MTD yedekleri, kuru çalıştırma, kalıcı flaş, reboot testi |
| 08 | [Ana router kurulumu](docs/tr/08-ana-router.md) | PPPoE WAN, firewall/NAT, Wi-Fi, kopmasız SSID geçişi |
| 09 | [Sorun giderme ve gerçek senaryolar](docs/tr/09-sorun-giderme.md) | Yaşanan her çıkmaz ve çözümü |
| 10 | [Çıkarılan dersler](docs/tr/10-dersler.md) | Bizim hatalarımız → somut kurallar |
| 11 | [Platform araştırması](docs/tr/11-platform-arastirma.md) | "UART'sız olur mu?" + EcoNet EN751221 ailesi bulguları |

Yardımcı scriptler (genelleştirilmiş, kişisel veri yok): [scripts/](scripts/).

---

## Katkı

Düzeltmeler, ek senaryolar ve komşu kartlardaki (diğer EcoNet EN751221 cihazları)
sonuçlar memnuniyetle karşılanır. Lütfen kişisel verileri (kimlik bilgileri, genel
IP'ler, SSID'ler, MAC adresleri) issue ve PR'lardan uzak tutun.

## Lisans

[MIT](LICENSE).

## Teşekkür ve kaynaklar

**Neyin nereden geldiği konusunda net olalım:**

- **Cihaz desteğinin kendisi** — OpenWrt `econet-en751221` hedefi ve Archer C5v
  profili — **bu reponun işi değildir.** OpenWrt projesinden ve aşağıdaki
  katkıcılardan gelir. Firmware imajlarını buradan değil, onlardan edinirsin.
- Burada belgelenen **kurtarma tekniği** (bootloader rescue-httpd davranışı, RAM'e
  taşıyan "mover", tam `bldr>` sırası, UBI geometri teşhisi) boot döngüsündeki bir
  C5v'nin gerçek kurtarılması sırasında deneyerek çıkarıldı. Bu reponun özgün katkısı
  budur.

### Teşekkürler

- **[OpenWrt projesi](https://openwrt.org/)** ve `econet` / EN751221 platformunu
  sürdüren herkese.
- **[@EmreYavuzalp](https://github.com/EmreYavuzalp)** — Archer C5v'yi OpenWrt'ye
  kazandırdı: üst akış PR
  [openwrt/openwrt#25889](https://github.com/openwrt/openwrt/pull/25889) (yeni hedef:
  TP-Link Archer C5v) ve PR
  [#25704](https://github.com/openwrt/openwrt/pull/25704) (EN751221'in ikinci VPE
  çekirdeğini ayağa kaldırma). Ayrıca cihaz port deposu:
  [EmreYavuzalp/openwrt-tplink-archer-c5v](https://github.com/EmreYavuzalp/openwrt-tplink-archer-c5v).
- **[@XperfectTR](https://github.com/XperfectTR)** —
  [openwrt-archer-c5v-phone](https://github.com/XperfectTR/openwrt-archer-c5v-phone):
  C5v için çalışan analog telefon portlu (SIP, arayan kimliği) bir OpenWrt derlemesi
  ve bu kartı (kurtarmak değil) **kurmak** isteyenler için değerli bir seri+USB NAND
  kurulum rehberi.
- Aynı donanım (ve Vestel 16DGW9000 klonu) için ek topluluk portları:
  [@ozgunokan](https://github.com/ozgunokan/openwrt-tplink-archer-c5v),
  [@echza](https://github.com/echza/openwrt-tplink-archer-c5v),
  [@woguz](https://github.com/woguz/openwrt-vestel-16dgw9000).

> **Durum notu (2026 sonu itibarıyla):** C5v hedefinin mainline'a merge'ü henüz
> sürüyordu (PR #25889) ve birkaç topluluk forku çalışan derlemeler sağlıyordu.
> Flaşlamadan önce GitHub'daki güncel durumu ve
> [OpenWrt Donanım Tablosu](https://openwrt.org/toh/start)'nu kontrol et.

Bu depo bağımsız bir topluluk rehberidir; TP-Link veya OpenWrt ile bağlantılı
değildir.
