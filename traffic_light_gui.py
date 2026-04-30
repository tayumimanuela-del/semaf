import tkinter as tk

from semaforo_interface import SemaforoInterface


TrafficLightGUI = SemaforoInterface


if __name__ == "__main__":
    root = tk.Tk()
    app = TrafficLightGUI(root)
    root.mainloop()
