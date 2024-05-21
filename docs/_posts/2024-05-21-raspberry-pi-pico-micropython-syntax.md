---
title: Learning Raspberry Pi Pico MicroPython Syntax
date: 2024-05-21 10:00:00
featured_image: https://images.unsplash.com/photo-1771785992903-b198fa18edf8?q=90&fm=jpg&w=1000&fit=max
excerpt: A short tour of MicroPython on the Raspberry Pi Pico 2 W. Covers main.py at boot, Pin, ADC, PWM, timing, tones, pulse measurement, and interrupts.
keywords: raspberry-pi-pico, pico, micropython, python, embedded, microcontroller, electronics, iot
---

![](https://images.unsplash.com/photo-1771785992903-b198fa18edf8?q=90&fm=jpg&w=1000&fit=max)

MicroPython is Python for small boards. On the Raspberry Pi Pico 2 W, a program is a `.py` file. If the file is named `main.py`, the board runs it at boot.

There is no `setup()` and no `loop()`. Code runs from top to bottom, and a `while True:` loop keeps the program running:

```python
from machine import Pin
import time

# setup goes here

while True:
    pass
    # repeats until reset or power-off
```

### Upload

A Pico MicroPython program is a `.py` file copied onto a board that is already running MicroPython.

**First time only:** install MicroPython firmware.

1. Download the Pico 2 W `.uf2` from [micropython.org](https://micropython.org/download/RPI_PICO2_W/).
2. Hold **BOOTSEL**, plug in USB, then release.
3. Copy the `.uf2` onto the `RP2350` drive.

**Every program after that:**

```bash
pip install mpremote
mpremote cp main.py :main.py
mpremote repl
```

`mpremote cp main.py :main.py` saves the file on the board so it runs at boot. `mpremote run main.py` runs a file once without saving it. Thonny can do the same job with its Run button.

### File layout

```python
from machine import Pin
import time

# constants and helpers go here

while True:
    pass
    # main program
```

Rules that matter when you start:

- Indentation is the syntax. Use 4 spaces. There are no `{ }` and no `;`.
- Names are case-sensitive: `led` and `Led` are different.
- Import the modules you need: `machine` for pins, `time` for delays.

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
| `list` | ordered collection | `pins = [13, 14, 15]` |

Python does not need a type name in front of a variable:

```python
led_on = False
count = 0
```

Use a name in capitals for a value that should stay constant:

```python
LED_PIN = 15
BUTTON_PIN = 14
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
if value > 30000:
    led.on()
elif value > 10000:
    pwm.duty_u16(32768)
else:
    led.off()
```

Python uses `elif`, not `else if`. The colon `:` starts the indented block.

### Loops

```python
for i in range(10):
    pass
    # runs 10 times, i = 0..9
```

```python
while button.value() == 0:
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
    pin.on()
    time.sleep_ms(ms)
    pin.off()
    time.sleep_ms(ms)

def add(a, b):
    return a + b
```

Call them by name:

```python
blink_once(led, 200)
total = add(2, 3)
```

### Pins on the Pico

| Name | Use |
| :--- | :--- |
| `Pin(0)` to `Pin(22)`, `Pin(26)` to `Pin(28)` | digital I/O |
| `ADC(Pin(26))`, `ADC(Pin(27))`, `ADC(Pin(28))` | analog input |
| `Pin("LED")` | onboard LED on the Pico 2 W |
| `Pin(0)`, `Pin(1)` | UART0 `TX` and `RX`; `print()` uses USB |

Pico GPIO is **3.3 V**. The pins are not 5 V tolerant.

On an original Pico, the onboard LED is `Pin(25, Pin.OUT)`. On a Pico 2 W, use `Pin("LED", Pin.OUT)`.

### Digital I/O

```python
from machine import Pin

led = Pin(15, Pin.OUT)
button = Pin(14, Pin.IN, Pin.PULL_UP)

led.on()              # 3.3 V
led.off()             # 0 V
led.value(1)          # same as on()

state = button.value()    # 1 or 0
```

Creating the `Pin` object sets the mode. There is no separate `pinMode()`.

A button wired from a pin to GND is usually read with `Pin.PULL_UP`. Pressed means `0`.

### Analog I/O

```python
from machine import ADC, Pin, PWM

adc = ADC(Pin(26))
raw = adc.read_u16()          # 0 to 65535, for 0 V to 3.3 V

pwm = PWM(Pin(15))
pwm.freq(1000)
pwm.duty_u16(32768)           # about half brightness
```

`read_u16()` always returns 0 to 65535, even though the ADC itself is 12-bit. `duty_u16()` uses the same 0 to 65535 range.

Convert a reading to volts:

```python
volts = raw * (3.3 / 65535)
```

Scale a reading onto PWM:

```python
pwm.duty_u16(raw)
```

### Time

```python
import time

time.sleep(1)             # wait 1 second
time.sleep_ms(500)        # wait 500 milliseconds
time.sleep_us(50)         # wait 50 microseconds

now = time.ticks_ms()     # millisecond counter
delta = time.ticks_diff(time.ticks_ms(), now)
```

Prefer `ticks_ms()` over a long `sleep()` when the program must keep checking a button.

```python
last_toggle = time.ticks_ms()
interval = 500

while True:
    now = time.ticks_ms()
    if time.ticks_diff(now, last_toggle) >= interval:
        last_toggle = now
        # do the periodic work here
```

Use `ticks_diff()` because the millisecond counter wraps around.

### Serial

```python
print("raw=", raw)        # print to the USB serial connection
```

`print()` is the usual way to send values back to the computer. Open the REPL with `mpremote repl` or Thonny. Hardware UART uses `machine.UART`, not `print()`.

### Lists

A list holds several values under one name. Each slot has an index, starting at `0`.

```python
pins = [13, 14, 15]
first = pins[0]       # 13
pins[1] = 16          # change the second slot
```

```python
leds = [Pin(n, Pin.OUT) for n in pins]
for led in leds:
    led.on()
```

### Strings

```python
label = "ready"
message = "raw=" + str(512)   # "raw=512"
n = len(message)              # 7
```

`str()` converts a number to text so it can be joined to a string. `print()` can show either form.

### Tones

MicroPython on the Pico has no `tone()`. Make a square wave with PWM:

```python
buzzer = PWM(Pin(16))
buzzer.freq(440)              # 440 Hz
buzzer.duty_u16(32768)        # start the tone
time.sleep_ms(500)
buzzer.duty_u16(0)            # stop the tone
```

Higher `freq()` values sound higher.

### Pulse width

```python
import machine

pin = Pin(16, Pin.IN)
width = machine.time_pulse_us(pin, 1)   # high pulse, microseconds
```

`1` times a high pulse. `0` times a low pulse. Ultrasonic sensors use this: the echo pulse length matches the distance.

If the pulse does not arrive in time, the result is negative.

### Interrupts

An interrupt lets a pin event run a function immediately, even if the main loop is busy.

```python
pressed = False

def on_button(pin):
    global pressed
    pressed = True

button = Pin(14, Pin.IN, Pin.PULL_UP)
button.irq(trigger=Pin.IRQ_FALLING, handler=on_button)

while True:
    if pressed:
        pressed = False
        # handle the button press
```

- `irq(...)` connects the pin event to `on_button`.
- The handler must take one argument: the pin that fired.
- `IRQ_FALLING` means the pin went from high to low. Other triggers are `IRQ_RISING`, and the two can be combined.
- Keep the handler short: set a flag, and leave `sleep()` and long work for the main loop.
- `global pressed` lets the handler change the variable used in the loop.

Use an interrupt when a short pulse could be missed if the program only checked the pin inside `while True:`.

### A complete program

Wire an LED and series resistor from GP15 to GND, and a button from GP14 to GND.

```python
from machine import Pin
import time

led = Pin(15, Pin.OUT)
button = Pin(14, Pin.IN, Pin.PULL_UP)

while True:
    pressed = button.value() == 0

    if pressed:
        led.on()
    else:
        led.off()

    print("down" if pressed else "up")
    time.sleep_ms(50)
```

`a if condition else b` means: if `condition` is true, use `a`, otherwise use `b`.

To blink the onboard LED instead, use `Pin("LED", Pin.OUT)`.

### Syntax checklist

1. The file is Python. Name it `main.py` if it should run at boot.
2. Indentation uses spaces, and every `if`, `for`, `while`, and `def` line ends with `:`.
3. The program imports `machine` and `time`, then runs a `while True:` loop.
4. Pins are created as objects: `Pin(15, Pin.OUT)`.
5. Comparisons use `==`. A single `=` assigns a value.
6. GPIO stays at 3.3 V, and analog reads use GP26, GP27, or GP28.
7. Upload copies a `.py` file with `mpremote` or Thonny.
