# Sunricher SR-2833CCT remote: what it says on 868 MHz

I only wanted to know if my kitchen remote was dead. It wasn't. Here is everything it sends.

## Is my remote dead?

You need an RTL-SDR dongle, [rtl_433](https://github.com/merbanan/rtl_433) and Python 3.

    rtl_433 -R 0 -c sr2833.conf -F json | python3 sr2833.py

Press a button about 1 m from the antenna. Long-press the number buttons.
If a button name appears, the remote works. Check the receiver or the pairing.

## Buttons

| Button | What it does | Type, key | Value |
|---|---|---|---|
| Wheel up / down | brightness | `08 33` | level, up to `40`; dimmest seen about `03` |
| Wheel left / right | cooler / warmer | `08 36` | level, `00` coldest to `20` warmest |
| Power | on / off | `02 12` | `ab` on, `a9` off |
| 1 to 4, click | select zone | nothing received | |
| 1 to 4, hold | zone on / off | `02 0c` to `0f` | `0x74 + 3*key` off, +1 on (direction taken from the bridge code) |
| S (scene), click | recall scene | `02 14` | `b0` |
| S (scene), hold | save scene | `02 14` | `b1` |
| Play / pause | slow warm-to-cool cycle | `02 4e` / `02 4f` | `15` |

S also sends `02 0a 91` each time. Purpose unknown.

## Looks broken, is not

- Power and play alternate from the remote's own memory. It cannot see the light, so one press may do nothing.
- Holding S overwrites your saved scene.
- On my light, power worked whichever zone was selected.

## Radio and message

About 868.46 MHz (uncalibrated dongle), on-off keying, PCM, about 64 us per bit. Each press repeats the message.

Alternating preamble, sync `2d d4`, then:

| Byte | Meaning |
|---|---|
| 0 | `55` |
| 1 to 3 | remote address, fixed |
| 4 | unknown (`01` on number and S; `2a 3a aa ab ba bb` seen on wheel and power) |
| 5 | zone bitmask: `01 02 04 08` for zones 1 to 4, combined if several are selected, `ff` on S |
| 6 | type: `02` key, `08` level |
| 7 | key |
| 8 | value |
| 9 | checksum: sum of bytes 4 to 8, mod 256 |
| 10, 11 | `aa aa` |

Decoding it yourself: `rtl_433 -A` suggests PWM for this signal and the codes then look random. Use PCM.

## Related

- [Manual](https://www.sunricher.com/media/resources/manual/SR-2833CCT%20instruction.pdf)
- Sunricher's Wi-Fi bridge uses the same 12-byte layout: [magcode/sunricher-wifi-mqtt](https://github.com/magcode/sunricher-wifi-mqtt)
- Similar level ranges in this [FHEM thread](https://forum.fhem.de/index.php?topic=34254.45)

## Codes from other projects

My remote never sent these, and I haven't tried them.

| Type, key | Meaning | From |
|---|---|---|
| `08 38` | brightness, 0 to 255 | bridge |
| `08 23` | brightness for color lights | bridge |
| `08 48` to `4b` | red, green, blue, white | bridge |
| `08 22` | program speed, 1 to 10 | bridge |
| `02 4e`, other values | other programs | bridge |
| `02 0a` | zone on / off, up to 8 zones | bridge |
| `08 4c`, `01 01`, `02 05` | dimming, color wheel, white key (another brand) | FHEM thread |

Zone on/off differs. The bridge always uses key `0a` and changes the value. My remote uses `0c` to `0f`,
so its button 1 sends the value the bridge uses for zone 3. I don't know which of the two a receiver reads.

## Limits

- One remote, one light. Other variants, including 434 and 915 MHz, are untested.
- Receiving only. Sending is untested.
- I saw no rolling code. Fine for a lamp; don't trust this kind of remote with anything that matters.
