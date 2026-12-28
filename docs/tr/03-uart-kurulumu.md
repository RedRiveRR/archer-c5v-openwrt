# 03 — Lehimsiz UART kurulumu

**115200 8N1** seri konsol gerekir. Herhangi bir 3.3 V USB-TTL adaptör iş görür; bu
rehber seri cihaz olarak bir **Raspberry Pi**'nin GPIO UART'ını, karttaki header'a
bastırılmış jumper tellerle (lehimsiz) kullandı.

## Kablolama

Karttaki 4 pinli UART header'ını bul (GND / TX / RX / VCC — multimetreyle ölç ya da
cihazın OpenWrt wiki sayfasından pinleri doğrula).

| C5v header | Adaptör tarafı |
|---|---|
| GND | GND |
| TX (kart → adaptör) | RX |
| RX (adaptör → kart) | TX |
| VCC (3.3 V) | **Bağlama** — her iki taraf kendi gücünden beslenir |

- **VCC'yi bağlama.** TX↔RX çaprazla. Ortak toprak (GND) şarttır.
- **Sadece 3.3 V mantık.** 5 V adaptör SoC'yi yakabilir.

### Adaptör olarak Raspberry Pi kullanırsan

- Kararlı 115200 için mini-UART yerine PL011 UART'ı (`/dev/ttyAMA0`) kullan.
- Linux portla çekişmesin diye `raspi-config` / `config.txt` içinde seri login
  konsolunu kapat, seri donanımı aç.

## Seri ayarlar

```
115200 baud, 8 veri biti, parite yok, 1 stop biti, akış kontrolü yok
```

Minimal yakalama (Linux):

```sh
stty -F /dev/ttyAMA0 115200 cs8 -cstopb -parenb -crtscts raw -echo
cat /dev/ttyAMA0            # boot log'unu izle
```

Ya da `picocom -b 115200 /dev/ttyAMA0` / `screen /dev/ttyAMA0 115200`.

## `bldr>` komut istemine ulaşma

Bootloader kesme tuşunu yalnızca güç verildiği anın kısa bir penceresinde dinler.
Güvenilir yaklaşım:

1. Yakalama/konsol çalışsın.
2. Sürekli carriage return gönder (tuş spam'i).
3. Karta güç ver (ya da zaten prompt'un varsa `re` ile yazılımdan reboot et).
4. Boot `bldr>`'da durur.

Genelleştirilmiş yardımcı scriptler [../../scripts/](../../scripts/) içinde:
`serial_capture.sh`, `serial_keyspam.sh`, `serial_break.sh`.

## Zorla öğrenilen pratik notlar

- **Port başına tek süreç.** Yakalaman (`cat`) ve XMODEM gönderenin aynı anda
  `/dev/ttyAMA0`'ı sahiplenemez. XMODEM transferinden önce yakalamayı durdur, sonra
  yeniden başlat.
- **Gevşek jumper'lar *göndermeyi* aksatır.** Elle bastırılmış jumper tellerle
  kart→adaptör yönü (alma) güvenilirdi, ama adaptör→kart (gönderme) **aralıklıydı**.
  Komutlar işlenmiyorsa telleri yeniden otur; tuş-spam döngüsü prompt'a ulaşmaya
  yardım eder. Log'u almak neredeyse her zaman sorunsuzdur.
- **`re` dostundur.** Fişe dokunmadan bootloader'ı yazılımdan yeniden başlatır; bu da
  rescue httpd'nin RAM yazma işaretçisini sıfırlamanın tek temiz yoludur (böl. 04).

Sıradaki: [04-rescue-httpd.md](04-rescue-httpd.md).
