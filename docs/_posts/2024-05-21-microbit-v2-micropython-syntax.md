---
title: Learning micro:bit V2 MicroPython Syntax
date: 2024-05-21 11:00:00
featured_image: https://images.unsplash.com/photo-1589121748780-b5b16d2bda55?q=90&fm=jpg&w=1000&fit=max
excerpt: A short tour of MicroPython on the BBC micro:bit V2. Covers edge pins, buttons, the LED display, PWM, timing, sounds, and uploading a .hex file.
keywords: microbit, bbc-microbit, micropython, python, embedded, education, electronics, iot
---

![](https://images.unsplash.com/photo-1589121748780-b5b16d2bda55?q=90&fm=jpg&w=1000&fit=max)

MicroPython is Python for small boards. On the BBC micro:bit V2, a program is a `.py` file, usually named `main.py`. The board already has buttons, a display, and a speaker, so a short program can do a lot before you wire anything.

There is no `setup()` and no `loop()`. Code runs from top to bottom, and a `while True:` loop keeps the program running:

```python
from microbit import *

# setup goes here

while True:
    pass
    # repeats until reset or power-off
```

### Upload

A micro:bit MicroPython program is a `.hex` file copied onto the `MICROBIT` drive.

1. Write the program in the micro:bit Python editor, or save it as `main.py`.
2. Download the `.hex` file, or flash with `uflash main.py`.
3. Plug in the micro:bit. It appears as a drive named `MICROBIT`.
4. Copy the `.hex` file onto that drive.

The board resets and runs the new program. `print()` output shows in the editor's serial view, or in a serial terminal.

```bash
pip install uflash
uflash main.py
```

### File layout

```python
from microbit import *

# constants and helpers go here

while True:
    pass
    # main program
```

Rules that matter when you start:

- Indentation is the syntax. Use 4 spaces. There are no `{ }` and no `;`.
- Names are case-sensitive: `led` and `Led` are different.
- `from microbit import *` loads the board objects: `pin0`, `button_a`, `display`, `sleep`.

### Comments

```python
# this is a one-line comment

"""
this is a
block comment
"""
```

### Types

| Type | Holds | Example |
| :--- | :--- | :--- |
| `int` | whole number | `count = 0` |
| `float` | decimal number | `volts = 3.3` |
| `bool` | `True` or `False` | `on = False` |
| `str` | text | `label = "ready"` |
| `list` | ordered collection | `pins = [pin0, pin1, pin2]` |

Python does not need a type name in front of a variable:

```python
led_on = False
count = 0
```

Use a name in capitals for a value that should stay constant:

```python
LED_PIN = pin0
```

### Operators

```python
a = 5         # assign
a + b         # add
a - b         # subtract
a * b         # multiply
a / b         # divide, always a float
a // b        # divide, drop the fraction
a % b         # remainder

a == b        # equal
a != b        # not equal
a < b         # less than
a > b         # greater than
a <= b        # less than or equal
a >= b        # greater than or equal

a and b       # and
a or b        # or
not a         # not
```

`5 / 2` is `2.5`. `5 // 2` is `2`.

### if, else

```python
if value > 500:
    pin0.write_digital(1)
elif value > 200:
    pin0.write_analog(512)
else:
    pin0.write_digital(0)
```

Python uses `elif`, not `else if`. The colon `:` starts the indented block.

### Loops

```python
for i in range(10):
    pass
    # runs 10 times, i = 0..9
```

```python
while button_a.is_pressed():
    pass
    # repeats while the condition is true
```

```python
while True:
    pass
    # repeats forever
```

`range(10)` gives `0` through `9`. There is no `i++`. Write `i += 1`.

### Functions

A function starts with `def`. Indent the body. Use `return` to send a value back.

```python
def blink_once(pin, ms):
    pin.write_digital(1)
    sleep(ms)
    pin.write_digital(0)
    sleep(ms)

def add(a, b):
    return a + b
```

Call them by name:

```python
blink_once(pin0, 200)
total = add(2, 3)
```

### Pins on the micro:bit V2

| Name | Use |
| :--- | :--- |
| `pin0`, `pin1`, `pin2` | large edge pads; digital, analog, and touch |
| `button_a`, `button_b` | onboard buttons |
| `display` | 5×5 LED matrix |
| `pin_logo` | V2 logo touch |
| `pin_speaker` | V2 onboard speaker |
| `pin3`, `pin4`, `pin6`, `pin7`, `pin10` | shared with the LED matrix |

micro:bit GPIO is **3.3 V**. Do not feed a pin 5 V.

Pins `17` and `18` are not available. A first external LED sketch should use `pin0`.

### Digital I/O

```python
pin0.write_digital(1)     # 3.3 V
pin0.write_digital(0)     # 0 V

state = pin0.read_digital()   # 1 or 0
```

The first `write_digital()` or `read_digital()` sets the pin mode. There is no separate `pinMode()`.

Buttons are already wired on the board:

```python
button_a.is_pressed()     # True while held
button_a.was_pressed()    # True once per press
button_a.get_presses()    # count, then reset to 0
```

An external button from a pin to GND needs a pull-up:

```python
pin8.set_pull(pin8.PULL_UP)
pressed = pin8.read_digital() == 0
```

### Analog I/O

```python
raw = pin0.read_analog()      # 0 to 1023, for 0 V to 3.3 V
pin0.write_analog(512)        # PWM duty, 0 to 1023
```

`write_analog()` is PWM, not a true analog voltage. `512` is about half brightness on an LED.

Convert a reading to volts:

```python
volts = raw * (3.3 / 1023)
```

Scale one range onto another:

```python
brightness = scale(raw, from_=(0, 1023), to=(0, 1023))
```

`scale()` is built into the `microbit` module.

### Time

```python
sleep(1000)               # wait 1000 milliseconds
now = running_time()      # milliseconds since boot
```

Prefer `running_time()` over a long `sleep()` when the program must keep checking a button.

```python
last_toggle = 0
interval = 500

while True:
    now = running_time()
    if now - last_toggle >= interval:
        last_toggle = now
        # do the periodic work here
```

### Serial

```python
print("raw=", raw)        # print to the USB serial connection
```

`print()` is the usual way to send values back to the computer. `uart` is for serial on the edge pins, not for the USB console.

### Display

```python
display.show(Image.HAPPY)
display.scroll("hello")
display.set_pixel(0, 0, 9)    # x, y, brightness 0..9
display.clear()
```

### Lists

A list holds several values under one name. Each slot has an index, starting at `0`.

```python
pins = [pin0, pin1, pin2]
first = pins[0]       # pin0
pins[1] = pin8        # change the second slot
```

```python
for pin in pins:
    pin.write_digital(1)
```

### Strings

```python
label = "ready"
message = "raw=" + str(512)   # "raw=512"
n = len(message)              # 7
```

`str()` converts a number to text so it can be joined to a string. `print()` can show either form.

### Music and tones

```python
import music

music.pitch(440, 500)     # 440 Hz for 500 ms on pin0
music.pitch(440, -1)      # play until stopped
music.stop()
```

On the V2, the onboard speaker can also play built-in sounds:

```python
import audio
audio.play(Sound.HAPPY)
```

### Pulse width

```python
import machine

width = machine.time_pulse_us(pin0, 1)   # high pulse, microseconds
```

`1` times a high pulse. `0` times a low pulse. Ultrasonic sensors use this: the echo pulse length matches the distance.

If the pulse does not arrive in time, the result is `-1` or `-2`.

### Buttons instead of interrupts

The micro:bit MicroPython teaching API does not attach interrupt handlers to pins. Check the button or pin in the `while True:` loop.

```python
while True:
    if button_a.was_pressed():
        pass
        # handle the press
    sleep(20)
```

`was_pressed()` catches a press that happened since the last check, so a short tap is less likely to be missed than `is_pressed()` alone.

### A complete program

Wire an LED and series resistor from pin 0 to GND. Button A is already on the board.

```python
from microbit import *

while True:
    pressed = button_a.is_pressed()

    if pressed:
        pin0.write_digital(1)
        display.show(Image.HAPPY)
    else:
        pin0.write_digital(0)
        display.clear()

    print("down" if pressed else "up")
    sleep(50)
```

`a if condition else b` means: if `condition` is true, use `a`, otherwise use `b`.

### Syntax checklist

1. The file is Python, usually `main.py`.
2. Indentation uses spaces, and every `if`, `for`, `while`, and `def` line ends with `:`.
3. The program imports `microbit`, then runs a `while True:` loop.
4. Pins are used by name: `pin0.write_digital(1)`.
5. Comparisons use `==`. A single `=` assigns a value.
6. GPIO stays at 3.3 V.
7. Upload is a `.hex` file on the `MICROBIT` drive.
