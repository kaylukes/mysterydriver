# Charging Display

A MicroPython driver for the charlieplexed 7-segment display salvaged from a broken power bank.

<img src="resources/display.jpeg" width="600" alt="Salvaged power bank display">

---

## Background

This display was pulled from a dead power bank. After some probing and experimentation it turned out to use **charlieplexing** — a technique that drives *n(n−1)* LEDs/segments with just *n* pins by cycling through each segment individually, setting one pin HIGH, one pin LOW, and leaving the rest floating (input mode). The result: 20 individually addressable segments controlled by only 5 GPIO pins.

---

## How Charlieplexing Works Here

With 5 pins you get 5×4 = 20 unique (hi, lo) pairs, one per segment. At any instant only a single segment is lit; persistence of vision makes them all appear simultaneously. The driver cycles through every active segment in the current frame, spending a proportional slice of time on each one.

```
Segment index → (hi_pin_index, lo_pin_index)

 0→(0,1)   1→(0,2)   2→(0,3)   3→(0,4)
 4→(1,0)   5→(1,2)   6→(1,3)   7→(1,4)
 8→(2,0)   9→(2,1)  10→(2,3)  11→(2,4)
12→(3,0)  13→(3,1)  14→(3,2)  15→(3,4)
16→(4,0)  17→(4,1)  18→(4,2)  19→(4,3)
```

---

## Display Layout

The display shows a **percentage value (0–100)** split across three digit positions plus two indicator segments:

| Position | Segments used | Notes |
|---|---|---|
| Hundreds digit ("1") | 10, 6 | Only lights when value = 100 |
| Tens digit (left) | 5, 9, 13, 14, 17, 18, 19 | Standard 7-seg, left side |
| Units digit (right) | 0, 1, 2, 4, 8, 12, 16 | Standard 7-seg, right side |
| `%` symbol | 7 | Optional |
| charging indicator | 11 | Optional |

---

## Installation

Copy `chargedisplay.py` onto your MicroPython board:

---

## Usage

```python
from chargedisplay import ChargingDisplay

# Pass the 5 GPIO numbers wired to the display, and an optional refresh rate
cd = ChargingDisplay([11, 12, 13, 14, 15], hz=100)
```

The refresh loop runs on the **second core** automatically — no polling required in your main code.

### Show a battery percentage

```python
cd.display_value(73)              # "73%" 
cd.display_value(73, percent=True, charging=True)  # "73%" + charging bolt
cd.display_value(100)             # "100%"
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `value` | `int` | — | 0–100; clamped automatically |
| `percent` | `bool` | `True` | Show the `%` segment |
| `charging` | `bool` | `False` | Show the charging indicator |

### Animate through values

```python
import time

for i in range(101):
    cd.display_value(i, charging=True)
    time.sleep(0.05)
```

### Light arbitrary segments

Useful for testing wiring or building custom glyphs:

```python
cd.light_segments([0, 4, 8, 12, 16])
```

### Clear the display

```python
cd.clear()
```

### Stop the driver

Halts the background thread and turns all pins to inputs:

```python
cd.stop()
```

---

## Constructor Parameters

| Parameter | Default | Description |
|---|---|---|
| `gpios` | *(required)* | List of 5 GPIO pin numbers, in charlieplex order |
| `hz` | `200` | Target refresh rate. 100–200 Hz avoids visible flicker |

---

## Wiring Notes

- Connect the display's 5 control lines to any 5 free GPIOs.
- The `gpios` list must match the physical order (left to right)
- Current limiting resistors on all 5 pins might be a good idea.

---

## Tested On

- Raspberry Pi Pico (RP2040) running MicroPython 1.23+

Should work on any MicroPython board with `_thread` support and at least 5 free GPIO pins.