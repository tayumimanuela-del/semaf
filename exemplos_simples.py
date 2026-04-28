"""
EXEMPLOS SIMPLES - LED Controller
Copie e cole o código que você precisa
"""

# ============================================================
# EXEMPLO 1: Arduino (C++) mais simples possível
# ============================================================
"""
// Versão mínima para Arduino Uno

const int BUTTON_PIN = 2;
const int LED_PIN = 13;
boolean ledOn = false;
boolean lastPressHandled = false;

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
}

void loop() {
  if (digitalRead(BUTTON_PIN) == LOW && !lastPressHandled) {
    ledOn = !ledOn;
    digitalWrite(LED_PIN, ledOn ? HIGH : LOW);
    lastPressHandled = true;
    delay(300);  // Debounce simples
  } else if (digitalRead(BUTTON_PIN) == HIGH) {
    lastPressHandled = false;
  }
}
"""


# ============================================================
# EXEMPLO 2: Python simples com Raspberry Pi
# ============================================================
"""
import RPi.GPIO as GPIO
import time

BUTTON_PIN = 17
LED_PIN = 27
led_state = False

GPIO.setmode(GPIO.BCM)
GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(LED_PIN, GPIO.OUT)

try:
    last_press = 0
    while True:
        if GPIO.input(BUTTON_PIN) == 0:
            if time.time() - last_press > 0.3:
                led_state = not led_state
                GPIO.output(LED_PIN, led_state)
                print(f"LED {'ON' if led_state else 'OFF'}")
                last_press = time.time()
        time.sleep(0.01)
except KeyboardInterrupt:
    GPIO.cleanup()
"""


# ============================================================
# EXEMPLO 3: Python com Arduino via Serial
# ============================================================
"""
import serial
import time

BUTTON_PIN = 2
ser = serial.Serial('COM3', 9600, timeout=1)
time.sleep(2)

led_state = False
last_press = 0

while True:
    if ser.in_waiting > 0:
        data = ser.readline().decode().strip()
        if data == "BUTTON_PRESSED":
            led_state = not led_state
            ser.write(f"LED_{int(led_state)}\n".encode())
            print(f"LED {'ON' if led_state else 'OFF'}")
"""


# ============================================================
# EXEMPLO 4: Teste rápido sem hardware
# ============================================================

class SimpleLED:
    """Controlador LED ultra simples para teste"""
    def __init__(self):
        self.state = False
    
    def toggle(self):
        self.state = not self.state
        return "LED ON" if self.state else "LED OFF"
    
    def is_on(self):
        return self.state

# Usar:
if __name__ == "__main__":
    led = SimpleLED()
    
    # Simular 5 pressionamentos
    for i in range(5):
        print(f"Pressionamento {i+1}: {led.toggle()}")
    
    # Resultado esperado:
    # Pressionamento 1: LED ON
    # Pressionamento 2: LED OFF
    # Pressionamento 3: LED ON
    # Pressionamento 4: LED OFF
    # Pressionamento 5: LED ON


# ============================================================
# EXEMPLO 5: Classe LED com logging detalhado
# ============================================================

from datetime import datetime

class LEDWithLogging:
    """LED com log de operações"""
    def __init__(self, name="LED"):
        self.state = False
        self.name = name
        self.presses = 0
        self.log = []
    
    def toggle(self):
        self.state = not self.state
        self.presses += 1
        timestamp = datetime.now().strftime("%H:%M:%S")
        msg = f"[{timestamp}] Pressão #{self.presses}: {self.name} {'LIGADO' if self.state else 'DESLIGADO'}"
        self.log.append(msg)
        return msg
    
    def print_log(self):
        print("\n=== HISTÓRICO DE OPERAÇÕES ===")
        for entry in self.log:
            print(entry)
        print(f"Total de pressionamentos: {self.presses}")

# Usar:
if __name__ == "__main__":
    led = LEDWithLogging("LED da Sala")
    
    for _ in range(4):
        print(led.toggle())
    
    led.print_log()


# ============================================================
# EXEMPLO 6: Controlador com múltiplos LEDs
# ============================================================

class MultiLEDController:
    """Controla múltiplos LEDs"""
    def __init__(self):
        self.leds = {}
    
    def add_led(self, name, pin):
        self.leds[name] = {"pin": pin, "state": False}
    
    def toggle_led(self, name):
        if name in self.leds:
            self.leds[name]["state"] = not self.leds[name]["state"]
            return f"{name}: {'LIGADO' if self.leds[name]['state'] else 'DESLIGADO'}"
        return f"LED {name} não encontrado"
    
    def toggle_all(self):
        for name in self.leds:
            self.leds[name]["state"] = not self.leds[name]["state"]
        return "Todos os LEDs alternados"
    
    def status(self):
        return {name: led["state"] for name, led in self.leds.items()}

# Usar:
if __name__ == "__main__":
    controller = MultiLEDController()
    controller.add_led("LED1", 13)
    controller.add_led("LED2", 12)
    controller.add_led("LED3", 11)
    
    print(controller.toggle_led("LED1"))
    print(controller.toggle_led("LED2"))
    print(controller.toggle_all())
    print("Status:", controller.status())
