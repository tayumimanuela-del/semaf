"""
Programa Python para controlar LED com botão toggle
Versão 1: Usando RPi.GPIO (para Raspberry Pi)
Versão 2: Usando simulação/serial for Arduino
"""

import time
import sys

# Tente importar GPIO (para Raspberry Pi)
try:
    import RPi.GPIO as GPIO
    GPIO_AVAILABLE = True
except ImportError:
    GPIO_AVAILABLE = False
    print("RPi.GPIO não disponível - usando modo simulado")

class LEDController:
    def __init__(self, button_pin=17, led_pin=27, use_serial=False):
        """
        Inicializa o controlador de LED
        
        Args:
            button_pin: Número do pino do botão (padrão GPIO 17)
            led_pin: Número do pino do LED (padrão GPIO 27)
            use_serial: Se True, comunica via serial com Arduino
        """
        self.button_pin = button_pin
        self.led_pin = led_pin
        self.use_serial = use_serial
        self.led_state = False
        self.button_pressed = False
        self.last_press_time = 0
        self.debounce_delay = 0.05  # 50ms
        
        if use_serial:
            self.init_serial()
        elif GPIO_AVAILABLE:
            self.init_gpio()
        else:
            self.init_simulation()
    
    def init_gpio(self):
        """Inicializa GPIO para Raspberry Pi"""
        try:
            GPIO.setmode(GPIO.BCM)
            GPIO.setup(self.button_pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
            GPIO.setup(self.led_pin, GPIO.OUT, initial=GPIO.LOW)
            print(f"GPIO inicializado - Botão no pino {self.button_pin}, LED no pino {self.led_pin}")
            self.mode = "GPIO"
        except Exception as e:
            print(f"Erro ao inicializar GPIO: {e}")
            self.mode = "simulado"
    
    def init_serial(self):
        """Inicializa comunicação serial com Arduino"""
        try:
            import serial
            self.ser = serial.Serial('COM3', 9600, timeout=1)  # Ajuste COM3 conforme necessário
            time.sleep(2)  # Aguardar inicialização do Arduino
            print("Conectado ao Arduino via serial")
            self.mode = "serial"
        except Exception as e:
            print(f"Erro ao conectar via serial: {e}")
            self.mode = "simulado"
    
    def init_simulation(self):
        """Inicializa modo simulado (sem hardware)"""
        print("Modo simulado - sem hardware conectado")
        self.mode = "simulado"
    
    def toggle_led(self):
        """Alterna o estado do LED"""
        self.led_state = not self.led_state
        
        if self.mode == "GPIO":
            self.toggle_gpio()
        elif self.mode == "serial":
            self.toggle_serial()
        
        status = "LIGADO" if self.led_state else "DESLIGADO"
        print(f"Botão pressionado - LED {status}")
    
    def toggle_gpio(self):
        """Alterna LED via GPIO (Raspberry Pi)"""
        try:
            GPIO.output(self.led_pin, GPIO.HIGH if self.led_state else GPIO.LOW)
        except Exception as e:
            print(f"Erro ao controlar LED: {e}")
    
    def toggle_serial(self):
        """Alterna LED via comunicação serial com Arduino"""
        try:
            command = "1\n" if self.led_state else "0\n"
            self.ser.write(command.encode())
        except Exception as e:
            print(f"Erro ao enviar comando serial: {e}")
    
    def check_button(self):
        """Verifica se o botão foi pressionado (GPIO ou simulado)"""
        if self.mode == "GPIO":
            return self.check_button_gpio()
        elif self.mode == "simulado":
            return False  # Não fazer nada em modo simulado
    
    def check_button_gpio(self):
        """Detecta pressionamento do botão via GPIO"""
        try:
            button_state = GPIO.input(self.button_pin)
            
            # Button pressionado = LOW (com PULL_UP)
            if button_state == 0 and not self.button_pressed:
                current_time = time.time()
                if current_time - self.last_press_time > self.debounce_delay:
                    self.last_press_time = current_time
                    self.button_pressed = True
                    return True
            
            # Button solto
            if button_state == 1 and self.button_pressed:
                self.button_pressed = False
            
            return False
        except Exception as e:
            print(f"Erro ao ler botão: {e}")
            return False
    
    def run(self):
        """Loop principal do programa"""
        print("Aguardando pressionamentos do botão... (Ctrl+C para sair)")
        
        try:
            while True:
                if self.check_button():
                    self.toggle_led()
                
                time.sleep(0.01)  # Pequeno delay para CPU
        
        except KeyboardInterrupt:
            print("\nPrograma interrompido pelo usuário")
            self.cleanup()
    
    def cleanup(self):
        """Limpa recursos"""
        if self.mode == "GPIO":
            try:
                GPIO.cleanup()
                print("GPIO limpo")
            except:
                pass
        elif self.mode == "serial":
            try:
                self.ser.close()
                print("Conexão serial fechada")
            except:
                pass

# ============================================================
# EXEMPLOS DE USO
# ============================================================

if __name__ == "__main__":
    print("=== Controlador de LED com Botão Toggle ===\n")
    
    # Opção 1: Usando GPIO (Raspberry Pi)
    # controller = LEDController(button_pin=17, led_pin=27)
    
    # Opção 2: Usando Comunicação Serial com Arduino
    # controller = LEDController(use_serial=True)
    
    # Opção 3: Modo simulado (para teste)
    controller = LEDController()
    
    # Iniciar o loop principal
    controller.run()
