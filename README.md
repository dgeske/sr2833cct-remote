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
| Wheel up / down | brightness | `08 33` | level, up to `40` |
| Wheel left / right | cooler / warmer | `08 36` | level, `00` coldest to `20` warmest |
| Power | on / off | `02 12` | `ab` on, `a9` off |
| 1 to 4, click | add the zone to the selection | | |
| 1 to 4, hold | zone on / off | `02 0c` `0d` `0e` `0f` | see below |
| S (scene), click | recall the scene | `02 14` | `b0` |
| S (scene), hold | save the scene (one slot) | `02 14` | `b1` |
| Play / pause | start / stop a warm-to-cool cycle | `02 4e` / `02 4f` | `15` |

Number hold values, off / on: zone 1 `98` / `99`, zone 2 `9b` / `9c`, zone 3 `9e` / `9f`, zone 4 `a1` / `a2`.
Each S press also sends `02 0a 91`.

## Good to know

- Power, play and number holds alternate from the remote's memory. Nothing happened? Press again.
- The wheel sends absolute levels from the remote's memory, so the light can jump after a scene or the play cycle.
- Clicking 4 while zone 1 is selected controls both. Holding a number selects only that zone.
- Saving a scene blinks the light bright and cool.

## Radio and message

About 868.46 MHz (uncalibrated dongle), on-off keying, PCM, about 64 us per bit. Each press repeats the message.

Alternating preamble, sync `2d d4`, then:

| Byte | Meaning |
|---|---|
| 0 | `55` |
| 1 to 3 | remote ID |
| 4 | unknown, varies |
| 5 | zone bitmask: `01 02 04 08` for zones 1 to 4, combined for several zones, `ff` on S |
| 6 | type: `02` key, `08` level |
| 7 | key |
| 8 | value |
| 9 | checksum: sum of bytes 4 to 8, mod 256 |
| 10, 11 | `aa aa` |

## Related work

- [Manual](https://www.sunricher.com/media/resources/manual/SR-2833CCT%20instruction.pdf)
- [magcode/sunricher-wifi-mqtt](https://github.com/magcode/sunricher-wifi-mqtt): code for Sunricher's Wi-Fi bridge, same 12-byte layout and checksum.
- [FHEM thread](https://forum.fhem.de/index.php?topic=34254.45) (German), peterk_de's notes on Lead Energy lamps: same layout.

Further codes from those two sources:

| Type, key | Meaning | From |
|---|---|---|
| `08 38` | brightness, single-color | both |
| `08 23` | brightness, color lights | bridge |
| `08 48` to `4b` | red, green, blue, white | both |
| `08 22` | program speed, 1 to 10 | bridge |
| `02 4e`, `16` to `1e` | programs 2 to 10 | bridge |
| `02 0a` | zone on / off, 8 zones | bridge |
| `08 4c`, `01 01`, `02 05` | dimming, color wheel, white key | FHEM |

For zone on/off the bridge uses key `0a` with one value per zone. This remote uses keys `0c` to `0f`,
and its zone 1 values equal the bridge's zone 3 values.
