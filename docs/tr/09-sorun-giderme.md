# 09 — Sorun giderme ve gerçek senaryolar

Buradaki her madde, kurtarma sırasında gerçekten yaşandı ya da canımızı yaktı.
En kötüsünü varsaymadan önce oku.

## "Tüm LED'ler ~2 saniyede bir yanıp sönüyor, ağda hiçbir şey yok"

Kernel-panik boot döngüsü, **ölü kart değil**. Seri konsol al ve log'u oku. Kernel
açılıyor ve sadece UBI bağlanamıyorsa cihaz kurtarılabilir (bkz.
[02](02-brick-nedeni.md)).

## "Kurtarma imajında bile UBI bağlanma hataları var"

Beklenen. **initramfs** RAM'den çalışır ve o noktada hâlâ bozuk olan flash UBI'sini
kullanmaz. Flash UBI'sini sonradan `sysupgrade` ile düzeltirsin.

## "bad VID header offset 512, expected 2048"

Brick'in kök nedeni: yanlış NAND geometrisiyle yazılmış bir UBI imajı. "Yamalamaya"
çalışma — çalışan (RAM) bir OpenWrt'den gerçek bir `sysupgrade`/`ubiformat` ile
yeniden biçimlendir; o doğru `vid_hdr_offset = 2048`'i kullanır.

## "httpd yüklemesi kilitleniyor / hiç bitmiyor"

Gövde uzunluğun **8192**'nin katı değil. Doldur (yükleyici script bunu yapar). Ayrıca:
"finalize"/"Check data" mesajı bekleme — doğru yüklemede gelmez. **`dump` ile
doğrula**, log satırıyla değil.

## "Yüklenen dosya yanlış görünüyor / eski veriyle karışmış"

Yüklemeler RAM'de **eklenir (append)** ve DRAM bayat bayt tutar. Her seferinde
dosyadan önce **benzersiz bir imza** kullan, `dump` ile doğrula ve yeniden yüklemeden
önce temiz yazma işaretçisi için `re` (yazılımdan reboot) yap. (Bkz.
[04](04-rescue-httpd.md).)

## "Seri konsolda komutlar işlenmiyor"

Lehimsiz jumper tellerle **gönderme** yönü (host→kart) genelde aralıklıyken **alma**
sorunsuzdur. Telleri yeniden otur; `bldr>`'a ulaşmak için carriage-return tuş-spam'i
çalıştır. TX↔RX çaprazını ve ortak toprağı kontrol et.

## "`memwl` Undefined Exception fırlattı"

Bu iş için RAM'i elle `memwl` ile yazma. httpd + XMODEM-mover yolunu kullan.
Bootloader kitlenirse `re` ya da güç döngüsü yapıp baştan başla.

## "XMODEM transferi başarısız"

Portu başka bir şey sahipleniyor. Yakalamanı/terminalini öldür (port başına tek
süreç), sonra göndericiyi çalıştır. XMODEM-**CRC** modunda olduğundan emin ol.

## "pkill ile kendi ssh/shell'imi öldürdüm"

`pkill -f` desenlerine dikkat et — `pkill -f keyspam.sh`, içinde yazdığın kabuğun
kendisiyle eşleşebilir. Deseni kendisiyle eşleşmeyecek şekilde böl, ör.
`P=key; pkill -9 -f "${P}spam"`.

## "Mover sonrası CRC eşleşmiyor"

Kopya bit-bit doğru değil — ona `jump` **yapma**. httpd yüklemesinin doğru düştüğünü
(imza + ilk baytlar) yeniden kontrol et, mover'ı yeniden çalıştır ve ancak
`0xa0020200` initramfs'inin tam CRC32'sini gösterince aç.

## Ana router / PPPoE senaryoları

- **C5v'yi taktıktan sonra internet gelmiyor:** çoğunlukla VLAN varsayımı. Etiketsiz
  `eth0` ile etiketli `eth0.35`'i dene (ya da ikisini birden, bkz.
  [08](08-ana-router.md)). Sonra PPPoE kullanıcı adı/şifresini yeniden kontrol et.
- **Çift NAT / bazı uygulamalar bozuk:** üst tarafta hâlâ NAT yapan bir router
  bıraktın. ONT/modemi bridge moduna al ki NAT'ı sadece C5v yapsın.
- **Bu derlemede DSL yok:** C5v burada telefon hattını ya da fiberi doğrudan
  sonlandıramaz — WAN portunda Ethernet teslim ister.
- **Cihazlar geçişten sonra kendiliğinden bağlanmıyor:** yeni SSID/şifre/şifreleme
  eski Wi-Fi ile tam eşleşmiyor. Kopmasız geçiş için üçünü de eşle (WPA2).

## Kartı kurtaran genel kurallar

1. **Sonuç çıkarmadan önce seri konsol.**
2. **`sysupgrade` yapmadan önce RAM OpenWrt'nin kararlı olduğunu kanıtla.**
3. **Önce tüm MTD bölümlerini yedekle; md5sum'ları doğrula.**
4. **Her şeyi `dump` / checksum ile doğrula — hata olmamasına güvenme.**
