# 07 — Yedek ve kalıcı flaş (sysupgrade)

Bunu **yalnızca** RAM'de açılan OpenWrt'nin kararlılığı kanıtlandıktan sonra
(ping + SSH) yap. Sıra: önce yedek, sonra kuru çalıştırma, en son gerçek flaş.

## 1. Her MTD bölümünü yedekle

RAM OpenWrt'den her bölümü oku ve cihazdan dışarı kopyala:

```sh
# cihazda
cat /proc/mtd                         # bölümleri gör
for i in 0 1 2 3 4 5 6; do
  dd if=/dev/mtd$i of=/tmp/mtd$i.bin bs=64k 2>/dev/null
  md5sum /dev/mtd$i /tmp/mtd$i.bin
done
# sonra scp /tmp/mtd*.bin ile host'a al
```

- **md5sum'ları doğrula** (cihaz bölümü vs. kopyalanan dosya) eşleşmeli.
- Bootloader'ı ve radyo-kalibrasyonu/kart-verisi bölümlerini özellikle güvende tut —
  Wi-Fi kalibrasyonunu kaybetmek telafisi zor bir kayıptır.

## 2. Doğru sysupgrade imajını edin

`econet-en751221` / `tplink,archer-c5v` için bir OpenWrt
**squashfs-sysupgrade** imajı kullan. Cihaz desteğinin/derlemelerin nereden geldiği
için [Teşekkür ve kaynaklar](../../README.tr.md#teşekkür-ve-kaynaklar) bölümüne bak.
**İndirdiğin dosyanın checksum'ını doğrula.**

Cihaza kopyala ve yeniden kontrol et:

```sh
# host'tan
scp openwrt-...-tplink_archer-c5v-squashfs-sysupgrade.bin root@192.168.1.1:/tmp/fw.bin
# cihazda
md5sum /tmp/fw.bin        # yayınlanan checksum ile karşılaştır
```

## 3. Kuru çalıştırma (imaj bu kart için geçerli mi)

```sh
sysupgrade -T /tmp/fw.bin
```

Başarı dönmeli. İmajı reddederse **dur** — yanlış dosyan var.

## 4. Gerçek flaş

```sh
sysupgrade -n /tmp/fw.bin
```

- `-n` = ayarları koru**ma** — temiz kurulum. Brick nedeni bozuk UBI olduğu için
  temiz yazma tam da istediğin şeydir: `sysupgrade`/`ubiformat` NAND'i **doğru
  geometriyle** (`vid_hdr_offset = 2048`) yeniden biçimlendirir ve asıl arızayı
  giderir (bkz. [02-brick-nedeni.md](02-brick-nedeni.md)).
- Cihaz taze flaşlanan OpenWrt'ye yeniden açılır: UBI bağlanır, `/overlay`
  okunur-yazılır bağlanır, Wi-Fi ve `br-lan` ayağa kalkar.

## 5. Reboot testi (kalıcılığı kanıtla)

Güç döngüsü (ya da `reboot`) yapıp doğrula:

- ping + SSH çalışıyor,
- UBI temiz bağlanıyor (tek cilt),
- `/overlay` okunur-yazılır (ayarlar kalıcı olacak),
- uptime sıfırlandı (gerçekten RAM'den değil flash'tan yeniden açıldı).

Hepsi geçerse cihaz tamamen kurtarıldı ve OpenWrt'yi flash'tan çalıştırıyor.

Sırada, onu router yap: [08-ana-router.md](08-ana-router.md).
