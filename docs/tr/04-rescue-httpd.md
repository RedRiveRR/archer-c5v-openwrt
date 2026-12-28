# 04 — Bootloader rescue httpd (tersine mühendislik)

Bootloader'ın `httpd` komutu, yüklenen bir dosyayı RAM'e yazan ROM içi bir HTTP
sunucusu başlatır. Davranışı hiçbir yerde belgeli değil; aşağıdaki deneyle çıkarıldı.
Bunu anlamak, kurtarmayı şanstan çıkarıp güvenilir kılan şeydir.

## Ağ stack'i

- lwIP tabanlı, küçük bir `PBUF_POOL_BUFSIZE` (≈256) ile.
- Yüklenen **tüm HTTP isteğini** (başlıklar **ve** gövde) RAM'e **sabit** bir
  adresten, `0x80020000`'dan başlayarak yazar. İstek baytları oraya sırayla düşer.

## Dosyan gerçekte nereye düşer

Tüm istek `0x80020000`'dan yazıldığı için, **dosyan** HTTP başlığının ve önüne
koyduğun dolgunun ardından başlar:

```
dosya_RAM_adresi = 0x80020000 + (len(HTTP başlık) + len(dosyadan önceki dolgu))
```

Yani dosyanın RAM adresini, önüne kaç bayt koyduğunu ayarlayarak kontrol edersin.
Dolguyu dosya bilinen, kullanışlı bir adrese düşecek şekilde seç ve her şeyden önce
**`dump` ile doğrula**.

## Gövde okuma davranışı (kritik tuzak)

- Sunucu gövdeyi **8192 baytlık bloklar** halinde okur.
- Gövde uzunluğu **8192'nin katı değilse**, son kısmi blokta **kilitlenir**.
  → **Gövdeyi 8192'nin katına kadar doldur** (ör. newline baytlarıyla).
  [../../scripts/](../../scripts/) içindeki yükleyici script bu dolguyu otomatik
  hesaplar.
- Yüklemeler RAM'de **birbirine eklenir (append)** — ikinci yükleme ilkinin üstüne
  yazmaz, ardına yığar. Yazma işaretçisini sıfırlayan **tek** şey gerçek bir reboot
  ya da `re` komutudur.

## "Finalize" mesajı bekleme

`rcvdata_size` / `Check data fail` gibi mesajlar bozuk boyutlarda çıkar. Doğru bir
yüklemede **asla çıkmazlar** — çıkmamaları başarısızlık **anlamına gelmez**.
**Doğrulama = RAM adresini `dump` edip baytlarını görmek**, bir log satırı değil.

## Bayat-RAM / append karışıklığı → benzersiz imza kullan

Yüklemeler eklendiği ve DRAM önceki denemelerden bayat veri tuttuğu için, "*doğru*
dosya gerçekten doğru adreste mi?" gerçek bir sorudur. Sağlam yanıt: her yüklemede
**dosyadan hemen önce benzersiz bir sihirli imza** yaz, ör.:

```
IMZA = ("MG" + <benzersiz-nonce> + "MG")   sabit uzunluğa doldurulmuş
```

Sonra dosyadan hemen önceki adresi `dump` edip imzayı ve ardından dosyanın ilk
baytlarını gör. Eski bir imza (ya da çöp) görürsen bayat/append artığına bakıyorsun —
`re` yapıp temiz başla.

## Temiz yükleme reçetesi

1. `re` — bootloader'ı yeniden başlat ki yazma işaretçisi `0x80020000`'da olsun.
2. `httpd` — sunucuyu başlat.
3. **Bir kez** yükle: `[HTTP başlık][dolgu + benzersiz imza][DOSYA][×8192'ye dolgu]`.
4. `dump <imza adresi>` — imza + dosyanın ilk baytlarını doğrula.

Ayrıntı ve kullanılan tam sıra: [05-kurtarma-adimlar.md](05-kurtarma-adimlar.md).
