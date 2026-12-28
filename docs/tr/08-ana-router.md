# 08 — Ana router kurulumu (PPPoE WAN, firewall, Wi-Fi)

OpenWrt flash'tan çalışınca C5v'yi evinin ana router'ı yapabilirsin. Bu bölüm
geneldir — **repoda hiçbir kişisel kimlik bilgisi, SSID veya IP yoktur.** Her
yer tutucuyu kendi değerlerinle değiştir.

> **Önce root şifresi koy.** Taze bir OpenWrt'de root şifresi boş ve SSH açıktır.
> Cihazda `passwd` çalıştır ya da hash'li bir şifreyi `/etc/shadow`'a yaz. Bu
> yapılmadan cihazı WAN'a açma.

## WAN seçenekleri

Bu OpenWrt derlemesi **Ethernet WAN** sunar (kullanılabilir DSL arayüzü yok).
WAN'ı nasıl bağlayacağın hattına bağlı:

- **Fiber (GPON) / xDSL bakır:** C5v bunları doğrudan sonlandıramaz. Önünde bir ONT /
  modem tut (tercihen **bridge** modunda) ve C5v'nin WAN portunu Ethernet ile besle.
- **Ethernet teslim (ör. sana RJ45 veren bir ONT ya da bina teslimi):** doğrudan
  C5v'nin WAN portuna tak ve PPPoE'yi C5v yapsın — eski router'ı tamamen kaldırabilirsin.

### Etiketli VLAN üzerinde PPPoE

Birçok ISS PPPoE'yi etiketli bir VLAN üzerinde verir (örneğin bazı ağlarda VLAN 35
yaygındır). Bu kartın varsayılan ayarı WAN'ı zaten `eth0`'ın bir VLAN alt
arayüzünde PPPoE olarak getirir:

```sh
uci set network.wan.proto='pppoe'
uci set network.wan.device='eth0.35'        # etiketli VLAN örneği; seninki farklı olabilir
uci set network.wan.username='<ISS_KULLANICI_ADIN>'
uci set network.wan.password='<ISS_SIFREN>'
uci set network.wan.ipv6='0'                 # ISS IPv6 veriyorsa aç
uci commit network
```

**Etiketli mi etiketsiz mi — 1 numaralı belirsizlik.** ONT VLAN'ı soyuyorsa
`eth0.35` yerine düz `eth0` (etiketsiz) gerekir. ISS'ine soramıyorsan, router'ın
**ikisini birden** denemesini sağlayabilirsin: etiketsiz `eth0` üzerinde aynı kimlik
bilgileriyle ikinci bir PPPoE arayüzü tanımla ve `wan` firewall zone'una ekle —
hangisi bağlanırsa o kazanır:

```sh
uci set network.wanb='interface'
uci set network.wanb.proto='pppoe'
uci set network.wanb.device='eth0'
uci set network.wanb.username='<ISS_KULLANICI_ADIN>'
uci set network.wanb.password='<ISS_SIFREN>'
uci add_list firewall.@zone[1].network='wanb'   # [1] genelde 'wan' zone'u — doğrula!
uci commit
```

Hangisinin bağlandığını öğrendikten sonra (`ifstatus wan` → `"up": true` ve
`pppoe-wan` gibi bir `l3_device` + genel adres), gereksiz denemeleri durdurmak için
**kullanılmayanı sil**.

## Firewall / NAT

Varsayılan `wan` zone'unda zaten `masq='1'` (NAT) var ve WAN'dan giriş reddediliyor —
istediğin de bu. WAN arayüz(ler)inin `wan` zone'unun `network`'ünde listelendiğinden
emin ol:

```sh
uci show firewall | grep -E "name='wan'|masq|network"
```

## DHCP / LAN

LAN varsayılan olarak `192.168.1.1/24`, DHCP açık. Doğrula:

```sh
uci get dhcp.lan.start; uci get dhcp.lan.limit     # ör. 100 / 150 → .100–.250
```

## Wi-Fi

İki radyoyu da aç ve SSID/şifreni koy (en uyumlusu WPA2):

```sh
for r in radio0 radio1; do uci set wireless.$r.disabled='0'; done
for i in default_radio0 default_radio1; do
  uci set wireless.$i.disabled='0'
  uci set wireless.$i.ssid='<SSID>'
  uci set wireless.$i.encryption='psk2'
  uci set wireless.$i.key='<WIFI_SIFREN>'   # >= 8 karakter
done
uci commit wireless
wifi reload
```

AP'lerin yayında olduğunu doğrula:

```sh
iwinfo | grep -E "ESSID|Mode|Channel"
```

### Kopmasız geçiş (cihazların ağı unutmasın)

Mevcut bir router'ı **değiştiriyorsan**, C5v'nin SSID'sini **ve** şifresini eski
Wi-Fi'ndekiyle **aynı** yap, WPA2 ile. Telefonların, dizüstülerin ve akıllı
cihazların C5v'yi aynı ağ sanar ve donanımı değiştirince **kendiliğinden yeniden
bağlanır** — yeniden eşleştirme yok. (Çakışmasınlar diye eski router'ın Wi-Fi'sini
kapat.)

Sıradaki: [09-sorun-giderme.md](09-sorun-giderme.md).
