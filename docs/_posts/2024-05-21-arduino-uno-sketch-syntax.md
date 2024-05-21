---
title: Learning Arduino Uno Sketch Syntax
date: 2024-05-21 09:00:00
featured_image: https://images.unsplash.com/photo-1682945364499-1716bc5b4720?q=90&fm=jpg&w=1000&fit=max
excerpt: A short tour of the Arduino Uno sketch language. Covers setup() and loop(), pins, analog and digital I/O, timing, serial, tones, pulse timing, and interrupts.
keywords: arduino, arduino-uno, sketch, cpp, embedded, microcontroller, electronics, iot
---

![](https://images.unsplash.com/photo-1682945364499-1716bc5b4720?q=90&fm=jpg&w=1000&fit=max)

An Arduino sketch is a `C++` program with two required functions: `setup()` and `loop()`. The Arduino Uno runs it, and the IDE hides most of the build steps. This post covers the syntax you need to write useful sketches for the Uno.

A sketch lives in its own folder, and the folder name and the `.ino` file name must match:

```
sketch/blink/blink.ino
```

Compile and upload with `arduino-cli`:

```bash
arduino-cli compile --fqbn arduino:avr:uno blink
arduino-cli upload -p /dev/cu.usbmodem14101 --fqbn arduino:avr:uno blink
```

Replace the port with the one your board shows up on.

### File layout

```cpp
// comments and constants go here

void setup() {
  // runs once after reset or power-up
}

void loop() {
  // runs again and again
}
```

Rules that matter when you start:

- Statements end with `;`
- Blocks are wrapped in `{ }`
- Names are case-sensitive: `ledPin` and `LedPin` are different
- `setup` and `loop` must be spelled exactly that way, in lowercase

### Comments

```cpp
// this is a one-line comment

/*
  this is a
  block comment
*/
```

### Types

| Type | Holds | Example |
| :--- | :--- | :--- |
| `int` | whole number, usually −32768 to 32767 on Uno | `int count = 0;` |
| `long` | larger whole number | `long ms = 100000;` |
| `unsigned int` | whole number, 0 or more | `unsigned int reading;` |
| `float` | decimal number | `float volts = 3.3;` |
| `bool` | `true` or `false` | `bool on = false;` |
| `char` | one character | `char grade = 'A';` |
| `byte` | 0 to 255 | `byte level = 128;` |

Declare a variable by writing the type, then the name, then an optional starting value:

```cpp
int ledPin = 13;
bool ledOn = false;
```

Use `const` for a value that should not change:

```cpp
const int LED_PIN = 13;
const int BUTTON_PIN = 2;
```

### Operators

```cpp
a = 5;        // assign
a + b         // add
a - b         // subtract
a * b         // multiply
a / b         // divide
a % b         // remainder

a == b        // equal
a != b        // not equal
a < b         // less than
a > b         // greater than
a <= b        // less than or equal
a >= b        // greater than or equal

a && b        // and
a || b        // or
!a            // not
```

Integer division drops the fraction. `5 / 2` is `2`. Use `float` if you need `2.5`.

### if, else, and switch

```cpp
if (value > 500) {
  digitalWrite(LED_PIN, HIGH);
} else if (value > 200) {
  analogWrite(9, 128);
} else {
  digitalWrite(LED_PIN, LOW);
}
```

```cpp
switch (mode) {
  case 0:
    digitalWrite(LED_PIN, LOW);
    break;
  case 1:
    digitalWrite(LED_PIN, HIGH);
    break;
  default:
    break;
}
```

`break` stops the `switch` from falling through into the next case.

### Loops

```cpp
for (int i = 0; i < 10; i++) {
  // runs 10 times, i = 0..9
}
```

```cpp
while (digitalRead(BUTTON_PIN) == LOW) {
  // repeats while the condition is true
}
```

```cpp
do {
  // runs at least once
} while (count < 5);
```

`i++` means `i = i + 1`. `i--` means `i = i - 1`.

### Functions

A function has a return type, a name, and parameters in `( )`. Use `void` when it returns nothing.

```cpp
void blinkOnce(int pin, int ms) {
  digitalWrite(pin, HIGH);
  delay(ms);
  digitalWrite(pin, LOW);
  delay(ms);
}

int add(int a, int b) {
  return a + b;
}
```

Call them by name:

```cpp
blinkOnce(LED_PIN, 200);
int total = add(2, 3);
```

Define helper functions above `setup()` and `loop()`, or declare them first and define them later.

### Pins on the Uno

| Pins | Use |
| :--- | :--- |
| `0` to `13` | digital I/O |
| `A0` to `A5` | analog input |
| `3, 5, 6, 9, 10, 11` | PWM with `analogWrite()` |
| `13` | onboard LED, also `LED_BUILTIN` |
| `0` and `1` | USB serial `RX` and `TX`; avoid them for other wiring |

Uno GPIO is **5 V**.

### Digital I/O

```cpp
pinMode(pin, OUTPUT);       // pin can drive HIGH or LOW
pinMode(pin, INPUT);        // pin reads an external voltage
pinMode(pin, INPUT_PULLUP); // pin reads HIGH until pulled to GND

digitalWrite(pin, HIGH);    // 5 V
digitalWrite(pin, LOW);     // 0 V

int state = digitalRead(pin);  // HIGH or LOW
```

A button wired from a pin to GND is usually read with `INPUT_PULLUP`. Pressed means `LOW`.

### Analog I/O

```cpp
int raw = analogRead(A0);     // 0 to 1023, for 0 V to 5 V
analogWrite(9, 128);          // PWM duty, 0 to 255
```

`analogRead()` works on `A0`–`A5`. `analogWrite()` works only on PWM pins.

Convert a reading to volts:

```cpp
float volts = raw * (5.0 / 1023.0);
```

Scale one range onto another:

```cpp
int brightness = map(raw, 0, 1023, 0, 255);
```

### Time

```cpp
delay(1000);          // wait 1000 milliseconds
delayMicroseconds(50);

unsigned long now = millis();   // milliseconds since boot
unsigned long us = micros();    // microseconds since boot
```

Prefer `millis()` over `delay()` when the sketch must keep checking a button or sensor while it waits.

```cpp
unsigned long lastToggle = 0;
const unsigned long interval = 500;

void loop() {
  unsigned long now = millis();

  if (now - lastToggle >= interval) {
    lastToggle = now;
    // do the periodic work here
  }
}
```

### Serial

```cpp
Serial.begin(9600);           // start serial; 9600 is the usual Uno rate
Serial.print("raw=");
Serial.println(raw);          // print, then a newline
Serial.available();           // bytes waiting to be read
char c = Serial.read();       // read one byte
```

Open the serial monitor at the same baud rate used in `Serial.begin()`.

### Math helpers

```cpp
min(a, b);
max(a, b);
abs(x);
constrain(x, low, high);      // clamp x into low..high
map(x, inMin, inMax, outMin, outMax);
```

### Arrays

An array holds several values of the same type under one name. Each slot has an index, starting at `0`.

```cpp
int pins[] = {9, 10, 11};
int first = pins[0];   // 9
pins[1] = 13;          // change the second slot
```

Use an array for a list: several LED pins, several sensor readings, or a short melody.

```cpp
const int LED_PINS[] = {9, 10, 11};

void setup() {
  for (int i = 0; i < 3; i++) {
    pinMode(LED_PINS[i], OUTPUT);
  }
}
```

`LED_PINS[i]` means the pin stored at index `i`.

### Strings

A string is text. Arduino sketches usually use one of two forms.

A C string is a `char` array ending in a hidden `'\0'`:

```cpp
char label[] = "ready";
```

The Arduino `String` class is easier to join and search:

```cpp
String message = "raw=";
message += 512;            // "raw=512"
int n = message.length();  // 7
```

`Serial.println()` can print either form. On an Uno, `String` is convenient for small sketches. For tight memory, a `char` array is safer.

### `#define`

`#define` is a name the compiler replaces with a value before the sketch is compiled. It is not a variable, and the line has no `;`.

```cpp
#define LED_PIN 13
#define BAUD 9600
```

After that, `LED_PIN` is treated as `13` everywhere it appears. `#define` is common in older sketches. `const int LED_PIN = 13;` does the same job for a pin number and also keeps a type.

### `tone()`

`tone()` makes a square wave on a pin, which a buzzer or speaker hears as a pitch.

```cpp
tone(8, 440);        // play 440 Hz on pin 8 until stopped
tone(8, 440, 500);   // play 440 Hz for 500 ms
noTone(8);           // stop the tone
```

The second argument is frequency in hertz. Higher numbers sound higher. On an Uno, `tone()` uses a timer, so only one pin can play a tone at a time.

### `pulseIn()`

`pulseIn()` waits for a pulse on a pin and returns how long that pulse lasted, in microseconds.

```cpp
pinMode(7, INPUT);
unsigned long width = pulseIn(7, HIGH);
```

`pulseIn(7, HIGH)` waits until pin 7 goes `HIGH`, then measures how long it stays `HIGH`. Ultrasonic sensors use this: the sensor sends a pulse whose length matches the echo time.

If no pulse arrives, `pulseIn()` gives up after a timeout and returns `0`. You can set that timeout yourself:

```cpp
unsigned long width = pulseIn(7, HIGH, 30000);  // wait up to 30,000 µs
```

While `pulseIn()` is waiting, `loop()` is paused.

### Interrupts

An interrupt lets a pin event run a special function immediately, even if `loop()` is busy.

On an Uno, the interrupt pins are **2** and **3**.

```cpp
volatile bool pressed = false;

void onButton() {
  pressed = true;
}

void setup() {
  pinMode(2, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(2), onButton, FALLING);
}

void loop() {
  if (pressed) {
    pressed = false;
    // handle the button press
  }
}
```

- `attachInterrupt(...)` connects the pin event to `onButton`.
- `FALLING` means the pin went from `HIGH` to `LOW`. Other modes are `RISING`, `CHANGE`, and `LOW`.
- `onButton` is the interrupt handler. Keep it short: set a flag, and leave `delay()` and Serial for `loop()`.
- `volatile` tells the compiler the value can change outside `loop()`, so it must re-read it.

Use an interrupt when a short pulse could be missed if the sketch only checked the pin inside `loop()`.

### A complete sketch

This is the usual shape of a small Uno sketch: constants, `setup()`, `loop()`, and the built-in pin functions.

```cpp
const int LED_PIN = 13;
const int BUTTON_PIN = 2;

void setup() {
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  bool pressed = digitalRead(BUTTON_PIN) == LOW;

  if (pressed) {
    digitalWrite(LED_PIN, HIGH);
  } else {
    digitalWrite(LED_PIN, LOW);
  }

  Serial.println(pressed ? "down" : "up");
  delay(50);
}
```

`condition ? a : b` means: if `condition` is true, use `a`, otherwise use `b`.

### Syntax checklist

1. The folder name matches the `.ino` file name.
2. The file defines `setup()` and `loop()`.
3. Every statement ends with `;`.
4. Every `{` has a matching `}`.
5. Pins are set with `pinMode()` before they are used.
6. Types match the values: `int` for pin numbers and raw readings, `float` for volts, `unsigned long` for `millis()`.
7. Comparisons use `==`. A single `=` assigns a value.
