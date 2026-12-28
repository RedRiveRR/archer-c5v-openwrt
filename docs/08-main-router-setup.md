# 08 — Main-router setup (PPPoE WAN, firewall, Wi-Fi)

Once OpenWrt runs from flash, you can make the C5v your home's main router. This
chapter is generic — **no personal credentials, SSIDs, or IPs are in this repo.**
Replace every placeholder with your own values.

> **Set a root password first.** A fresh OpenWrt has an empty root password and open
> SSH. `passwd` on the device, or push a hashed password into `/etc/shadow`. Don't
> expose the box to WAN until this is done.

## WAN options

This OpenWrt build exposes **Ethernet WAN** (no usable DSL interface). How you wire
WAN depends on your line:

- **Fiber (GPON) / xDSL copper:** the C5v cannot terminate these directly. Keep an
  ONT / modem in front (ideally in **bridge** mode) and feed the C5v's WAN port with
  Ethernet.
- **Ethernet hand-off (e.g. an ONT or building hand-off giving you RJ45):** plug it
  straight into the C5v's WAN port and let the C5v do PPPoE — you can remove the old
  router entirely.

### PPPoE over a tagged VLAN

Many ISPs deliver PPPoE on a tagged VLAN (for example VLAN 35 is common on some
networks). The default config for this board already ships WAN as PPPoE over a
VLAN subinterface of `eth0`:

```sh
uci set network.wan.proto='pppoe'
uci set network.wan.device='eth0.35'        # tagged VLAN example; yours may differ
uci set network.wan.username='<YOUR_ISP_USERNAME>'
uci set network.wan.password='<YOUR_ISP_PASSWORD>'
uci set network.wan.ipv6='0'                 # enable if your ISP gives IPv6
uci commit network
```

**Tagged vs. untagged is the #1 unknown.** If the ONT strips the VLAN, you need
plain `eth0` (untagged) instead of `eth0.35`. If you can't ask your ISP, you can let
the router try **both at once** by defining a second PPPoE interface on untagged
`eth0` with the same credentials and adding it to the `wan` firewall zone — whichever
one links up wins:

```sh
uci set network.wanb='interface'
uci set network.wanb.proto='pppoe'
uci set network.wanb.device='eth0'
uci set network.wanb.username='<YOUR_ISP_USERNAME>'
uci set network.wanb.password='<YOUR_ISP_PASSWORD>'
uci add_list firewall.@zone[1].network='wanb'   # [1] is usually the 'wan' zone — verify!
uci commit
```

Once you know which one connected (`ifstatus wan` → `"up": true`, and an
`l3_device` like `pppoe-wan` with a public address), **delete the unused one** to
stop pointless reconnection attempts.

## Firewall / NAT

The default `wan` zone already has `masq='1'` (NAT) and input rejected from WAN —
that's what you want. Just make sure your WAN interface(s) are listed in the `wan`
zone's `network`:

```sh
uci show firewall | grep -E "name='wan'|masq|network"
```

## DHCP / LAN

LAN defaults to `192.168.1.1/24` with DHCP enabled. Confirm:

```sh
uci get dhcp.lan.start; uci get dhcp.lan.limit     # e.g. 100 / 150 → .100–.250
```

## Wi-Fi

Enable both radios and set your SSID/key (WPA2 is the most compatible):

```sh
for r in radio0 radio1; do uci set wireless.$r.disabled='0'; done
for i in default_radio0 default_radio1; do
  uci set wireless.$i.disabled='0'
  uci set wireless.$i.ssid='<YOUR_SSID>'
  uci set wireless.$i.encryption='psk2'
  uci set wireless.$i.key='<YOUR_WIFI_PASSWORD>'   # >= 8 chars
done
uci commit wireless
wifi reload
```

Verify the APs are broadcasting:

```sh
iwinfo | grep -E "ESSID|Mode|Channel"
```

### Seamless migration (don't make your devices forget the network)

If you're **replacing** an existing router, set the C5v's SSID **and** password to
the **same values your old Wi-Fi used**, with WPA2. Your phones, laptops and smart
devices then treat the C5v as the same network and **reconnect automatically** when
you swap the hardware — no re-pairing. (Turn off the old router's Wi-Fi so they
don't collide.)

Next: [09-troubleshooting.md](09-troubleshooting.md).
