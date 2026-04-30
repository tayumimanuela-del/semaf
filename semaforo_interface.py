import queue
import re
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk
import serial
import serial.tools.list_ports

# Regex para capturar os dados
STATE_RE = re.compile(
    r"STATE\s+CAR:(?P<car>\w+)\s+PED:(?P<ped>\w+)\s+GATE:(?P<gate>\w+)\s+REQUEST:(?P<request>\w+)\s+REMAIN:(?P<remain>\d+)",
    re.IGNORECASE,
)

class SemaforoModerno:
    def __init__(self, root):
        self.root = root
        self.root.title("Traffic Control System v2.0")
        self.root.geometry("700x600")
        self.root.configure(bg="#F5F7FA") # Fundo Cinza Azulado bem claro

        self.serial_conn = None
        self.msg_queue = queue.Queue()
        self.running = True

        self._setup_styles()
        self._setup_ui()
        self._start_threads()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TCombobox", fieldbackground="white", background="#F5F7FA")
        
    def _setup_ui(self):
        # Header / Barra Superior
        header = tk.Frame(self.root, bg="#FFFFFF", padx=20, pady=15, highlightbackground="#E1E8ED", highlightthickness=1)
        header.pack(fill=tk.X)
        
        tk.Label(header, text="Traffic System", font=("Segoe UI", 16, "bold"), bg="white", fg="#2D3748").pack(side=tk.LEFT)
        
        self.btn_connect = tk.Button(header, text="CONECTAR", command=self.toggle_connect, 
                                   bg="#4299E1", fg="white", font=("Segoe UI", 9, "bold"), 
                                   relief=tk.FLAT, padx=15, pady=5, cursor="hand2")
        self.btn_connect.pack(side=tk.RIGHT)
        
        self.port_combo = ttk.Combobox(header, values=[p.device for p in serial.tools.list_ports.comports()], width=15)
        self.port_combo.pack(side=tk.RIGHT, padx=10)

        # Container Principal
        main_content = tk.Frame(self.root, bg="#F5F7FA", padx=20, pady=20)
        main_content.pack(expand=True, fill=tk.BOTH)

        # Card do Semáforo (Branco Arredondado)
        display_card = tk.Frame(main_content, bg="white", padx=20, pady=20, highlightbackground="#E1E8ED", highlightthickness=1)
        display_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(display_card, width=320, height=280, bg="white", highlightthickness=0)
        self.canvas.pack()
        
        # Semáforo Carro (Design moderno - cinza fosco)
        self.canvas.create_rectangle(40, 10, 110, 210, fill="#2D3748", outline="", width=0)
        self.car_red = self.canvas.create_oval(50, 20, 100, 70, fill="#4A5568")
        self.car_yellow = self.canvas.create_oval(50, 80, 100, 130, fill="#4A5568")
        self.car_green = self.canvas.create_oval(50, 140, 100, 190, fill="#4A5568")
        tk.Label(display_card, text="VEÍCULOS", font=("Segoe UI", 8, "bold"), bg="white", fg="#718096").place(x=45, y=235)

        # Semáforo Pedestre
        self.canvas.create_rectangle(190, 45, 260, 175, fill="#2D3748", outline="", width=0)
        self.ped_red = self.canvas.create_oval(200, 55, 250, 105, fill="#4A5568")
        self.ped_green = self.canvas.create_oval(200, 115, 250, 165, fill="#4A5568")
        tk.Label(display_card, text="PEDESTRES", font=("Segoe UI", 8, "bold"), bg="white", fg="#718096").place(x=192, y=200)

        # Card de Controles (Direita)
        controls_card = tk.Frame(main_content, bg="#F5F7FA", padx=20)
        controls_card.pack(side=tk.RIGHT, fill=tk.BOTH)
        
        self.lbl_gate_status = tk.Label(controls_card, text="CANCELA FECHADA", font=("Segoe UI", 11, "bold"), 
                                      bg="#F5F7FA", fg="#E53E3E")
        self.lbl_gate_status.pack(pady=(0, 20))

        btn_ped = tk.Button(controls_card, text="SOLICITAR TRAVESSIA", command=lambda: self.send_cmd("PED"),
                           bg="#48BB78", fg="white", font=("Segoe UI", 9, "bold"), 
                           relief=tk.FLAT, pady=12, width=20, cursor="hand2")
        btn_ped.pack(pady=5)
        
        btn_sensor = tk.Button(controls_card, text="SIMULAR SENSOR", command=lambda: self.send_cmd("SENSOR"),
                              bg="#718096", fg="white", font=("Segoe UI", 9, "bold"), 
                              relief=tk.FLAT, pady=12, width=20, cursor="hand2")
        btn_sensor.pack(pady=5)

        # Log / Console (Estilo papel)
        log_frame = tk.Frame(self.root, bg="white", padx=10, pady=10)
        log_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        tk.Label(log_frame, text="LOG DE EVENTOS", font=("Segoe UI", 7, "bold"), bg="white", fg="#A0AEC0").pack(anchor=tk.W)
        self.log = tk.Text(log_frame, height=5, bg="white", fg="#4A5568", 
                          font=("Consolas", 9), relief=tk.FLAT, highlightthickness=0)
        self.log.pack(fill=tk.X)

    def toggle_connect(self):
        if not self.serial_conn:
            try:
                port = self.port_combo.get()
                if not port: return
                self.serial_conn = serial.Serial(port, 9600, timeout=0.1)
                self.btn_connect.config(text="DESCONECTAR", bg="#E53E3E")
                self.log_msg(f"Sincronizado com {port}")
            except Exception as e:
                messagebox.showerror("Erro", f"Conexão falhou: {e}")
        else:
            self.serial_conn.close()
            self.serial_conn = None
            self.btn_connect.config(text="CONECTAR", bg="#4299E1")
            self.log_msg("Conexão encerrada.")

    def send_cmd(self, cmd):
        if self.serial_conn and self.serial_conn.is_open:
            self.serial_conn.write(f"{cmd}\n".encode())
        else:
            self.log_msg("Aviso: Conecte o cabo USB.")

    def log_msg(self, msg):
        self.log.insert(tk.END, f"[{time.strftime('%H:%M:%S')}] {msg}\n")
        self.log.see(tk.END)

    def _start_threads(self):
        threading.Thread(target=self._read_serial, daemon=True).start()
        self._process_queue()

    def _read_serial(self):
        while self.running:
            if self.serial_conn and self.serial_conn.is_open:
                try:
                    line = self.serial_conn.readline().decode('utf-8', errors='ignore').strip()
                    if line: self.msg_queue.put(line)
                except: pass
            time.sleep(0.01)

    def _process_queue(self):
        while not self.msg_queue.empty():
            line = self.msg_queue.get()
            if "STATE" in line:
                self._update_display(line)
            else:
                self.log_msg(line)
        self.root.after(100, self._process_queue)

    def _update_display(self, data):
        match = STATE_RE.search(data)
        if match:
            # Cores Modernas (Vibrantes mas suaves)
            c = match.group('car').upper()
            self.canvas.itemconfig(self.car_red, fill="#F56565" if c == "RED" else "#2D3748")
            self.canvas.itemconfig(self.car_yellow, fill="#ECC94B" if c == "YELLOW" else "#2D3748")
            self.canvas.itemconfig(self.car_green, fill="#48BB78" if c == "GREEN" else "#2D3748")
            
            p = match.group('ped').upper()
            self.canvas.itemconfig(self.ped_red, fill="#F56565" if p == "RED" else "#2D3748")
            self.canvas.itemconfig(self.ped_green, fill="#48BB78" if p == "GREEN" else "#2D3748")
            
            g = match.group('gate').upper()
            txt = "CANCELA ABERTA" if g == "OPEN" else "CANCELA FECHADA"
            cor = "#48BB78" if g == "OPEN" else "#E53E3E"
            self.lbl_gate_status.config(text=txt, fg=cor)

    def on_close(self):
        self.running = False
        if self.serial_conn: self.serial_conn.close()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = SemaforoModerno(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()