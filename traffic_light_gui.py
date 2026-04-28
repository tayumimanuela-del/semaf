"""
Interface Gráfica de Semáforo - Versão 2 (Melhorada e com Arduino)
Sistema de trânsito com conexão serial para Arduino
Carros: Pinos 4 (Verde), 5 (Amarelo), 6 (Vermelho)
Pedestres: Pino 2 (Verde), Pino 3 (Vermelho)
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import serial
import serial.tools.list_ports

class TrafficLightGUI:
    def __init__(self, master):
        self.master = master
        self.master.title("🚦 Controle de Semáforo - Arduino")
        self.master.geometry("700x650")
        self.master.resizable(False, False)
        self.master.configure(bg="#1a1a1a")
        
        # Configuração de pinos
        self.CAR_GREEN = 4
        self.CAR_YELLOW = 5
        self.CAR_RED = 6
        self.PEDESTRIAN_GREEN = 2
        self.PEDESTRIAN_RED = 3
        
        # Estados
        self.running = False
        self.car_state = "green"
        self.ser = None
        self.connected = False
        
        # LED states
        self.leds = {
            self.CAR_GREEN: False,
            self.CAR_YELLOW: False,
            self.CAR_RED: False,
            self.PEDESTRIAN_GREEN: False,
            self.PEDESTRIAN_RED: True,
        }
        
        # Criar interface
        self.create_widgets()
        self.update_display()
        
        # Cleanup ao fechar
        self.master.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Thread de leitura serial
        self.read_thread = None
    
    def find_arduino_port(self):
        """Encontra porta serial do Arduino automaticamente"""
        ports = serial.tools.list_ports.comports()
        for port in ports:
            # Procura por Arduino, CH340, ou outras placas
            if 'Arduino' in port.description or 'CH340' in port.description or 'COM' in port.device:
                return port.device
        return None
    
    def connect_arduino(self):
        """Conecta ao Arduino via serial"""
        if self.ser is not None and self.ser.is_open:
            return True
        
        port = self.find_arduino_port()
        if port is None:
            messagebox.showerror("Erro", "Arduino não encontrado!\n\nVerifique a conexão USB.")
            return False
        
        try:
            self.ser = serial.Serial(port, 9600, timeout=1)
            time.sleep(2)  # Aguardar Arduino reiniciar
            self.connected = True
            self.port_label.config(text=f"✓ Conectado: {port}", foreground="lime")
            self.status_label.config(text="Status: CONECTADO", foreground="lime")
            return True
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao conectar: {str(e)}")
            self.port_label.config(text="✗ Desconectado", foreground="red")
            return False
    
    def disconnect_arduino(self):
        """Desconecta do Arduino"""
        if self.ser and self.ser.is_open:
            self.ser.close()
        self.connected = False
        self.port_label.config(text="✗ Desconectado", foreground="red")
        self.status_label.config(text="Status: DESCONECTADO", foreground="red")
    
    def send_command(self, command):
        """Envia comando ao Arduino"""
        if self.ser and self.ser.is_open:
            try:
                self.ser.write(f"{command}\n".encode())
            except:
                pass
    
    def read_arduino(self):
        """Lê dados do Arduino em thread separada"""
        while self.connected and self.ser and self.ser.is_open:
            try:
                if self.ser.in_waiting:
                    line = self.ser.readline().decode().strip()
                    if line:
                        self.process_arduino_message(line)
            except:
                pass
            time.sleep(0.1)
    
    def process_arduino_message(self, message):
        """Processa mensagens do Arduino"""
        if "CAR_STATE:GREEN" in message:
            self.car_state = "green"
            self.leds[self.CAR_GREEN] = True
            self.leds[self.CAR_YELLOW] = False
            self.leds[self.CAR_RED] = False
        elif "CAR_STATE:YELLOW" in message:
            self.car_state = "yellow"
            self.leds[self.CAR_GREEN] = False
            self.leds[self.CAR_YELLOW] = True
            self.leds[self.CAR_RED] = False
        elif "CAR_STATE:RED" in message:
            self.car_state = "red"
            self.leds[self.CAR_GREEN] = False
            self.leds[self.CAR_YELLOW] = False
            self.leds[self.CAR_RED] = True
        elif "PED_STATE:GREEN" in message:
            self.leds[self.PEDESTRIAN_GREEN] = True
            self.leds[self.PEDESTRIAN_RED] = False
        elif "PED_STATE:RED" in message:
            self.leds[self.PEDESTRIAN_GREEN] = False
            self.leds[self.PEDESTRIAN_RED] = True
        
        self.update_display()
    
    def create_widgets(self):
        """Cria os widgets da interface"""
        # Header
        header_frame = tk.Frame(self.master, bg="#2a2a2a", height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        title = tk.Label(header_frame, text="🚦 CONTROLE DE SEMÁFORO 🚦", 
                        font=("Helvetica", 20, "bold"), fg="#00ff00", bg="#2a2a2a")
        title.pack(pady=10)
        
        # Info de conexão
        info_frame = tk.Frame(header_frame, bg="#2a2a2a")
        info_frame.pack()
        
        self.port_label = tk.Label(info_frame, text="✗ Desconectado", 
                                   font=("Helvetica", 10), fg="red", bg="#2a2a2a")
        self.port_label.pack(side=tk.LEFT, padx=10)
        
        self.status_label = tk.Label(info_frame, text="Status: DESCONECTADO", 
                                    font=("Helvetica", 10), fg="red", bg="#2a2a2a")
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        # Main content
        content = tk.Frame(self.master, bg="#1a1a1a")
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # === SEMÁFORO PARA CARROS ===
        cars_label = tk.Label(content, text="🚗 SEMÁFORO PARA CARROS", 
                             font=("Helvetica", 14, "bold"), fg="#ffff00", bg="#1a1a1a")
        cars_label.pack(pady=(0, 15))
        
        # Container para LEDs dos carros
        cars_container = tk.Frame(content, bg="#1a1a1a")
        cars_container.pack()
        
        # LED Verde (pino 4)
        green_frame = tk.Frame(cars_container, bg="#1a1a1a")
        green_frame.grid(row=0, column=0, padx=15)
        self.car_green_canvas = tk.Canvas(green_frame, width=90, height=90, bg="#0a0a0a", 
                                         relief=tk.SUNKEN, highlightthickness=2, highlightbackground="#333")
        self.car_green_canvas.pack()
        self.car_green_circle = self.car_green_canvas.create_oval(10, 10, 80, 80, 
                                                                  fill="#333333", outline="#00aa00", width=3)
        tk.Label(green_frame, text="VERDE\n(Pino 4)", font=("Helvetica", 10, "bold"), 
                fg="#00ff00", bg="#1a1a1a").pack(pady=5)
        
        # LED Amarelo (pino 5)
        yellow_frame = tk.Frame(cars_container, bg="#1a1a1a")
        yellow_frame.grid(row=0, column=1, padx=15)
        self.car_yellow_canvas = tk.Canvas(yellow_frame, width=90, height=90, bg="#0a0a0a", 
                                          relief=tk.SUNKEN, highlightthickness=2, highlightbackground="#333")
        self.car_yellow_canvas.pack()
        self.car_yellow_circle = self.car_yellow_canvas.create_oval(10, 10, 80, 80, 
                                                                    fill="#333333", outline="#aaaa00", width=3)
        tk.Label(yellow_frame, text="AMARELO\n(Pino 5)", font=("Helvetica", 10, "bold"), 
                fg="#ffff00", bg="#1a1a1a").pack(pady=5)
        
        # LED Vermelho (pino 6)
        red_frame = tk.Frame(cars_container, bg="#1a1a1a")
        red_frame.grid(row=0, column=2, padx=15)
        self.car_red_canvas = tk.Canvas(red_frame, width=90, height=90, bg="#0a0a0a", 
                                       relief=tk.SUNKEN, highlightthickness=2, highlightbackground="#333")
        self.car_red_canvas.pack()
        self.car_red_circle = self.car_red_canvas.create_oval(10, 10, 80, 80, 
                                                              fill="#333333", outline="#aa0000", width=3)
        tk.Label(red_frame, text="VERMELHO\n(Pino 6)", font=("Helvetica", 10, "bold"), 
                fg="#ff0000", bg="#1a1a1a").pack(pady=5)
        
        # Status do semáforo de carros
        self.car_status_label = tk.Label(content, text="Status: VERDE", 
                                        font=("Helvetica", 12, "bold"), fg="#00ff00", bg="#1a1a1a")
        self.car_status_label.pack(pady=15)
        
        # Separador
        separator1 = tk.Frame(content, height=2, bg="#444444")
        separator1.pack(fill=tk.X, pady=15)
        
        # === SEMÁFORO PARA PEDESTRES ===
        ped_label = tk.Label(content, text="🚶 SEMÁFORO PARA PEDESTRES", 
                            font=("Helvetica", 14, "bold"), fg="#ffff00", bg="#1a1a1a")
        ped_label.pack(pady=(0, 15))
        
        # Container para LEDs dos pedestres
        ped_container = tk.Frame(content, bg="#1a1a1a")
        ped_container.pack()
        
        # LED Verde (pino 2)
        ped_green_frame = tk.Frame(ped_container, bg="#1a1a1a")
        ped_green_frame.grid(row=0, column=0, padx=30)
        self.ped_green_canvas = tk.Canvas(ped_green_frame, width=90, height=90, bg="#0a0a0a", 
                                         relief=tk.SUNKEN, highlightthickness=2, highlightbackground="#333")
        self.ped_green_canvas.pack()
        self.ped_green_circle = self.ped_green_canvas.create_oval(10, 10, 80, 80, 
                                                                  fill="#333333", outline="#00aa00", width=3)
        tk.Label(ped_green_frame, text="PODE PASSAR\n(Pino 2)", font=("Helvetica", 10, "bold"), 
                fg="#00ff00", bg="#1a1a1a").pack(pady=5)
        
        # LED Vermelho (pino 3)
        ped_red_frame = tk.Frame(ped_container, bg="#1a1a1a")
        ped_red_frame.grid(row=0, column=1, padx=30)
        self.ped_red_canvas = tk.Canvas(ped_red_frame, width=90, height=90, bg="#0a0a0a", 
                                       relief=tk.SUNKEN, highlightthickness=2, highlightbackground="#333")
        self.ped_red_canvas.pack()
        self.ped_red_circle = self.ped_red_canvas.create_oval(10, 10, 80, 80, 
                                                              fill="#333333", outline="#aa0000", width=3)
        tk.Label(ped_red_frame, text="ESPERAR\n(Pino 3)", font=("Helvetica", 10, "bold"), 
                fg="#ff0000", bg="#1a1a1a").pack(pady=5)
        
        # Status do semáforo de pedestres
        self.ped_status_label = tk.Label(content, text="Status: ESPERAR (Vermelho)", 
                                        font=("Helvetica", 12, "bold"), fg="#ff0000", bg="#1a1a1a")
        self.ped_status_label.pack(pady=15)
        
        # Separador
        separator2 = tk.Frame(content, height=2, bg="#444444")
        separator2.pack(fill=tk.X, pady=15)
        
        # === BOTÕES DE CONTROLE ===
        buttons_frame = tk.Frame(content, bg="#1a1a1a")
        buttons_frame.pack(fill=tk.X, pady=10)
        
        # Botão de conexão
        self.connect_button = tk.Button(buttons_frame, text="🔗 Conectar Arduino", 
                                       command=self.connect_arduino_btn, font=("Helvetica", 10, "bold"),
                                       bg="#0066cc", fg="white", padx=15, pady=8, relief=tk.RAISED, bd=2)
        self.connect_button.pack(side=tk.LEFT, padx=5)
        
        # Botão de desconexão
        self.disconnect_button = tk.Button(buttons_frame, text="❌ Desconectar", 
                                          command=self.disconnect_arduino, font=("Helvetica", 10, "bold"),
                                          bg="#cc0000", fg="white", padx=15, pady=8, relief=tk.RAISED, bd=2,
                                          state="disabled")
        self.disconnect_button.pack(side=tk.LEFT, padx=5)
        
        # Botão de pedestres (GRANDE e DESTACADO)
        self.pedestrian_button = tk.Button(buttons_frame, text="🚶 SOLICITAR PASSAGEM", 
                                          command=self.pedestrian_crossing_request, 
                                          font=("Helvetica", 12, "bold"),
                                          bg="#ff6600", fg="white", padx=25, pady=10, relief=tk.RAISED, bd=3,
                                          state="disabled")
        self.pedestrian_button.pack(side=tk.RIGHT, padx=5)
    
    def connect_arduino_btn(self):
        """Conecta ao Arduino e inicia monitoramento"""
        if self.connect_arduino():
            self.running = True
            self.connect_button.config(state="disabled")
            self.disconnect_button.config(state="normal")
            self.pedestrian_button.config(state="normal")
            
            # Inicia thread de leitura
            self.read_thread = threading.Thread(target=self.read_arduino, daemon=True)
            self.read_thread.start()
    
    def pedestrian_crossing_request(self):
        """Botão de pedestres solicitando passagem"""
        if not self.connected:
            return
        
        self.pedestrian_button.config(state="disabled")
        self.send_command("PED")
        
        # Re-habilita o botão após 4 segundos
        def enable_button():
            time.sleep(4)
            if self.connected:
                self.pedestrian_button.config(state="normal")
        
        button_thread = threading.Thread(target=enable_button, daemon=True)
        button_thread.start()
    
    def update_display(self):
        """Atualiza a visualização dos LEDs"""
        # Carros - Verde
        if self.leds[self.CAR_GREEN]:
            self.car_green_canvas.itemconfig(self.car_green_circle, fill="#00ff00")
        else:
            self.car_green_canvas.itemconfig(self.car_green_circle, fill="#333333")
        
        # Carros - Amarelo
        if self.leds[self.CAR_YELLOW]:
            self.car_yellow_canvas.itemconfig(self.car_yellow_circle, fill="#ffff00")
        else:
            self.car_yellow_canvas.itemconfig(self.car_yellow_circle, fill="#333333")
        
        # Carros - Vermelho
        if self.leds[self.CAR_RED]:
            self.car_red_canvas.itemconfig(self.car_red_circle, fill="#ff0000")
        else:
            self.car_red_canvas.itemconfig(self.car_red_circle, fill="#333333")
        
        # Pedestres - Verde
        if self.leds[self.PEDESTRIAN_GREEN]:
            self.ped_green_canvas.itemconfig(self.ped_green_circle, fill="#00ff00")
        else:
            self.ped_green_canvas.itemconfig(self.ped_green_circle, fill="#333333")
        
        # Pedestres - Vermelho
        if self.leds[self.PEDESTRIAN_RED]:
            self.ped_red_canvas.itemconfig(self.ped_red_circle, fill="#ff0000")
        else:
            self.ped_red_canvas.itemconfig(self.ped_red_circle, fill="#333333")
        
        # Status dos carros
        if self.car_state == "green":
            self.car_status_label.config(text="Status: VERDE ✓", foreground="#00ff00")
        elif self.car_state == "yellow":
            self.car_status_label.config(text="Status: AMARELO ⚠", foreground="#ffff00")
        elif self.car_state == "red":
            self.car_status_label.config(text="Status: VERMELHO ✗", foreground="#ff0000")
        
        # Status dos pedestres
        if self.leds[self.PEDESTRIAN_GREEN]:
            self.ped_status_label.config(text="Status: PODE PASSAR ✓", foreground="#00ff00")
        else:
            self.ped_status_label.config(text="Status: ESPERAR (Vermelho)", foreground="#ff0000")
    
    def on_closing(self):
        """Cleanup ao fechar a janela"""
        self.running = False
        self.disconnect_arduino()
        self.master.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    gui = TrafficLightGUI(root)
    root.mainloop()
