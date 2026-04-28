"""
Versão avançada com interface gráfica usando tkinter
Controle de LED com botão visual (GUI)
"""

import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import time
import threading

try:
    import RPi.GPIO as GPIO
    GPIO_AVAILABLE = True
except ImportError:
    GPIO_AVAILABLE = False

class LEDControllerGUI:
    def __init__(self, master, button_pin=17, led_pin=27):
        self.master = master
        self.button_pin = button_pin
        self.led_pin = led_pin
        self.led_state = False
        self.button_pressed = False
        self.running = False
        
        # Inicializar GPIO se disponível
        if GPIO_AVAILABLE:
            GPIO.setmode(GPIO.BCM)
            GPIO.setup(self.button_pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
            GPIO.setup(self.led_pin, GPIO.OUT, initial=GPIO.LOW)
            self.mode = "GPIO"
        else:
            self.mode = "simulado"
        
        # Configurar janela
        self.master.title("Controlador de LED - Interface Gráfica")
        self.master.geometry("400x300")
        self.master.resizable(False, False)
        
        # Frame principal
        main_frame = ttk.Frame(master, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Título
        title_label = ttk.Label(main_frame, text="🔌 Controlador de LED", 
                               font=("Arial", 18, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Status do LED
        self.led_status_label = ttk.Label(main_frame, text="LED: DESLIGADO ⚪", 
                                          font=("Arial", 14))
        self.led_status_label.grid(row=1, column=0, columnspan=2, pady=10)
        
        # Canvas para visualização do LED
        self.led_canvas = tk.Canvas(main_frame, width=100, height=100, bg="lightgray")
        self.led_canvas.grid(row=2, column=0, columnspan=2, pady=10)
        self.led_circle = self.led_canvas.create_oval(25, 25, 75, 75, fill="gray", outline="black", width=2)
        
        # Botão toggle manual
        self.toggle_button = ttk.Button(main_frame, text="Toggle LED (Manual)", 
                                        command=self.toggle_led)
        self.toggle_button.grid(row=3, column=0, columnspan=2, pady=10, padx=5, sticky=(tk.W, tk.E))
        
        # Modo de operação
        mode_frame = ttk.LabelFrame(main_frame, text="Modo de Operação", padding="10")
        mode_frame.grid(row=4, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E))
        
        self.mode_var = tk.StringVar(value="GPIO")
        ttk.Radiobutton(mode_frame, text=f"GPIO (Raspberry Pi) - {'Disponível' if GPIO_AVAILABLE else 'Não disponível'}", 
                       variable=self.mode_var, value="GPIO", state="normal" if GPIO_AVAILABLE else "disabled").pack()
        ttk.Radiobutton(mode_frame, text="Simulado", 
                       variable=self.mode_var, value="simulado").pack()
        
        # Status
        self.status_label = ttk.Label(main_frame, text=f"Status: {self.mode}", 
                                     font=("Arial", 10), foreground="green")
        self.status_label.grid(row=5, column=0, columnspan=2, pady=10)
        
        # Botão iniciar/parar
        self.start_button = ttk.Button(main_frame, text="Iniciar", command=self.start_monitoring)
        self.start_button.grid(row=6, column=0, pady=10, padx=5, sticky=(tk.W, tk.E))
        
        self.stop_button = ttk.Button(main_frame, text="Parar", command=self.stop_monitoring, 
                                      state="disabled")
        self.stop_button.grid(row=6, column=1, pady=10, padx=5, sticky=(tk.W, tk.E))
        
        # Atualizar status
        self.update_led_display()
        
        # Cleanup ao fechar
        self.master.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def toggle_led(self):
        """Alterna o estado do LED"""
        self.led_state = not self.led_state
        
        if self.mode == "GPIO" and GPIO_AVAILABLE:
            GPIO.output(self.led_pin, GPIO.HIGH if self.led_state else GPIO.LOW)
        
        self.update_led_display()
    
    def update_led_display(self):
        """Atualiza a exibição do LED na GUI"""
        if self.led_state:
            self.led_status_label.config(text="LED: LIGADO 🔴", foreground="red")
            self.led_canvas.itemconfig(self.led_circle, fill="red")
        else:
            self.led_status_label.config(text="LED: DESLIGADO ⚪", foreground="gray")
            self.led_canvas.itemconfig(self.led_circle, fill="gray")
    
    def start_monitoring(self):
        """Inicia o monitoramento do botão"""
        self.running = True
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        
        # Iniciar thread de monitoramento
        thread = threading.Thread(target=self.monitor_button, daemon=True)
        thread.start()
    
    def stop_monitoring(self):
        """Para o monitoramento do botão"""
        self.running = False
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
    
    def monitor_button(self):
        """Monitora o botão em thread separada"""
        while self.running:
            if self.mode == "GPIO" and GPIO_AVAILABLE:
                button_state = GPIO.input(self.button_pin)
                
                if button_state == 0 and not self.button_pressed:
                    self.button_pressed = True
                    self.master.after(0, self.toggle_led)
                    time.sleep(0.5)  # Debounce
                elif button_state == 1:
                    self.button_pressed = False
            
            time.sleep(0.01)
    
    def on_closing(self):
        """Executa ao fechar a janela"""
        self.running = False
        if GPIO_AVAILABLE:
            GPIO.cleanup()
        self.master.destroy()

# ============================================================
# Executar aplicação
# ============================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = LEDControllerGUI(root)
    root.mainloop()
