# 10 — Çıkarılan dersler (hatalarımız → kurallar)

Bu depo bir "nasıl yapılır" olduğu kadar **neyin yanlış gittiğinin kaydıdır** da.
Aşağıdaki her kural, kurtarma sırasında gerçek bir hatayla ödendi. Bu repodan başka
hiçbir şey almayacaksan, bu bölümü al.

## 1. UBI'yi yanlış geometriyle ham yazma — cihazı brick eden buydu

**Ne oldu:** önceki bir flaş, UBI rootfs'i **ham** ve **512 baytlık subpage
geometrisiyle**, sürücüsü `vid_hdr_offset = 2048` bekleyen bir NAND'e yazdı. UBI her
bloğu reddetti (`bad VID header offset 512, expected 2048`), kernel paniği ve boot
döngüsü.

**Kural:** UBI'yi cihazın kendi doğru geometrisini uygulayan `sysupgrade` /
`ubiformat` ile yaz. Subpage/`vid_hdr_offset` geometrisini açıkça eşlemediysen bir UBI
imajını **asla** elle `dd`/`nandwrite` ile NAND'e yazma. Bu tek hata, bu reponun var
olma sebebidir.

## 2. Yanıp sönen LED döngüsünü, seri log'u okumadan "ölü" sanma

**Ne oldu:** cihaz onarılamaz görünüyordu. Seri boot log'u **kernel'in sorunsuz
açıldığını** gösterdi — sadece UBI başarısızdı. Baştan beri kurtarılabilirdi.

**Kural:** sonuç çıkarmadan **önce** seri konsol al ve gerçek boot log'unu oku.
2 saniyelik LED döngüsü genelde kernel paniğidir, ölü silikon değil.

## 3. Rescue httpd'nin tuhaflıklarına karşı savaşma, uy

**Ne oldu:** yüklemeler kilitlendi, bayat RAM'e "eklendi" ve hayali "finalize"
mesajları kovaladık — birçok boşa deneme.

**Kurallar:**
- httpd gövdesini **8192'nin katına** doldur, yoksa son blokta kilitlenir.
- Yüklemeler **eklenir (append)**; yazma işaretçisini yalnızca `re` (ya da gerçek
  reboot) sıfırlar.
- Dosyadan önce **benzersiz bir imza** koy ve `dump` ile doğrula — hiçbir log
  satırının varlığına/yokluğuna güvenme.

## 4. RAM'i elle `memwl` ile yazma

**Ne oldu:** elle bir `memwl` yazması `Undefined Exception` fırlattı ve bootloader'ı
kilitledi.

**Kural:** veriyi `memwl` ile değil, httpd + XMODEM-mover yoluyla taşı.

## 5. `jump`'tan önce imajın yük adresini kontrol et

**Ne oldu:** initramfs `0x84000000` için linklenmiş ama httpd dosyayı daha aşağıya
koyuyor. Yanlış adrese atlamak hiçbir yere gitmez; bir taşıyıcıya ("mover") ihtiyaç
vardı.

**Kural:** imajının `CONFIG_ZBOOT_LOAD_ADDRESS`'ini bil, oraya taşı ve `jump`'tan
önce kopyanın CRC32'sini doğrula.

## 6. Kararsız RAM sistemini asla sysupgrade etme

**Ne oldu (ve bilinçle engellendi):** OpenWrt RAM'den açılır açılmaz flaşlama isteği.
Kararsız sistemi flaşlamak kartları öldürür.

**Kural:** önce ping + SSH + uptime kararlılığını kanıtla. Tüm MTD bölümlerini
yedekle, md5sum'ları doğrula. Kuru çalıştır (`sysupgrade -T`). **Ancak o zaman**
`sysupgrade -n`.

## 7. `pkill` desenlerine dikkat et

**Ne oldu:** `pkill -f keyspam.sh`, onu çalıştıran kabuğun kendisiyle eşleşti ve
öldürdü.

**Kural:** deseni kendisiyle eşleşmeyecek şekilde böl: `P=key; pkill -9 -f "${P}spam"`.

## 8. Gevşek lehimsiz jumper'lar almayı değil *göndermeyi* bozar

**Ne oldu:** log'u almak güvenilirdi; komut göndermek aralıklıydı ve bu ölü bir
bootloader gibi göründü.

**Kural:** telleri yeniden otur, sağlam ortak toprak sağla ve `bldr>`'a ulaşmak için
CR tuş-spam'i kullan. Hep alıp hiç gönderemiyorsan, kartı değil kabloyu şüphelen.

## 9. WAN VLAN'ını tahmin etme — ikisini de dene

**Ne oldu:** ISS teslimin etiketli (`eth0.35`) mi etiketsiz (`eth0`) mi olduğu
bilinmiyordu.

**Kural:** doğrulayamıyorsan iki PPPoE arayüzü tanımla, hangisi bağlanırsa o kazansın,
sonra kullanılmayanı sil. (Bkz. [08-ana-router.md](08-ana-router.md).)

---

### Kartı gerçekten kurtaran dört kural

1. **Sonuç çıkarmadan önce seri konsol.**
2. **Herhangi bir `sysupgrade`'den önce RAM OpenWrt'nin kararlı olduğunu kanıtla.**
3. **Her MTD bölümünü yedekle; md5sum'ları doğrula.**
4. **`dump`/checksum ile doğrula — bir hatanın yokluğuna asla güvenme.**
