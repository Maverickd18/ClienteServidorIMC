import socket
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

class ClienteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Cliente IMC")
        self.root.geometry("450x300")
        self.root.resizable(False, False)

        self.cliente_socket = None
        self.conectado = False

        self._crear_interfaz()

    def _crear_interfaz(self):
        # Título
        lbl_titulo = tk.Label(self.root, text="CLIENTE IMC", font=("Arial", 16, "bold"))
        lbl_titulo.pack(pady=5)

        # Pestañas
        self.notebook = ttk.Notebook(self.root)
        self.tab_conexion = ttk.Frame(self.notebook)
        self.tab_calculo = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_conexion, text="CONEXION")
        self.notebook.add(self.tab_calculo, text="CALCULAR IMC")
        self.notebook.pack(expand=True, fill="both", padx=10, pady=5)

        # Tab Conexión
        tk.Label(self.tab_conexion, text="DIRECCION IP:").place(x=20, y=20)
        self.txt_ip = tk.Entry(self.tab_conexion, width=20)
        self.txt_ip.insert(0, "localhost")
        self.txt_ip.place(x=150, y=20)

        tk.Label(self.tab_conexion, text="PUERTO DE RED:").place(x=20, y=60)
        self.txt_puerto = tk.Entry(self.tab_conexion, width=20)
        self.txt_puerto.insert(0, "9007")
        self.txt_puerto.place(x=150, y=60)

        tk.Label(self.tab_conexion, text="ESTADO:").place(x=20, y=100)
        self.lbl_estado = tk.Label(self.tab_conexion, text="Desconectado", fg="red", font=("Arial", 10, "bold"))
        self.lbl_estado.place(x=150, y=100)

        self.btn_conectar = tk.Button(self.tab_conexion, text="Conectar", fg="green", font=("Arial", 10, "bold"),
                                      width=15, command=self.toggle_conexion)
        self.btn_conectar.place(x=140, y=140)

        # Tab Calcular IMC
        tk.Label(self.tab_calculo, text="PESO:").place(x=20, y=20)
        self.txt_peso = tk.Entry(self.tab_calculo, width=15)
        self.txt_peso.place(x=90, y=20)

        tk.Label(self.tab_calculo, text="ALTURA:").place(x=20, y=60)
        self.txt_altura = tk.Entry(self.tab_calculo, width=15)
        self.txt_altura.place(x=90, y=60)

        self.btn_calcular = tk.Button(self.tab_calculo, text="CALCULAR", fg="green", font=("Arial", 10, "bold"),
                                      width=12, height=3, command=self.solicitar_calculo)
        self.btn_calcular.place(x=250, y=20)

        tk.Label(self.tab_calculo, text="IMC:").place(x=20, y=110)
        self.lbl_imc = tk.Label(self.tab_calculo, text="0.0", fg="red", font=("Arial", 10, "bold"))
        self.lbl_imc.place(x=60, y=110)

        self.lbl_mensaje = tk.Label(self.tab_calculo, text="", font=("Arial", 9), relief="groove", width=38, anchor="w")
        self.lbl_mensaje.place(x=130, y=110)

    def toggle_conexion(self):
        if not self.conectado:
            self.conectar()
        else:
            self.desconectar()

    def conectar(self):
        try:
            ip = self.txt_ip.get()
            puerto = int(self.txt_puerto.get())
            self.cliente_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.cliente_socket.connect((ip, puerto))
            self.conectado = True

            self.btn_conectar.config(text="Desconectar", fg="red")
            self.lbl_estado.config(text="Conectado", fg="green")
        except Exception as e:
            messagebox.showerror("Error de Conexión", f"No se pudo conectar al servidor: {e}")

    def desconectar(self):
        self.conectado = False
        if self.cliente_socket:
            try:
                self.cliente_socket.close()
            except Exception:
                pass
        self.btn_conectar.config(text="Conectar", fg="green")
        self.lbl_estado.config(text="Desconectado", fg="red")

    def solicitar_calculo(self):
        if not self.conectado:
            messagebox.showwarning("Advertencia", "Cliente Offline, Conecte con el Servidor")
            return

        try:
            peso = float(self.txt_peso.get())
            altura = float(self.txt_altura.get())
        except ValueError:
            messagebox.showerror("Error", "Ingrese valores numéricos válidos para peso y altura")
            return

        threading.Thread(target=self._enviar_y_recibir, args=(peso, altura), daemon=True).start()

    def _enviar_y_recibir(self, peso, altura):
        try:
            self.cliente_socket.sendall(str(peso).encode('utf-8'))
            time.sleep(0.05)
            self.cliente_socket.sendall(str(altura).encode('utf-8'))

            respuesta = self.cliente_socket.recv(1024).decode('utf-8')
            if respuesta:
                imc_str, msj = respuesta.split("|")
                self.lbl_imc.config(text=imc_str)
                self.lbl_mensaje.config(text=msj)
        except Exception as e:
            messagebox.showerror("Error", f"Error de comunicación con el servidor: {e}")
            self.desconectar()

if __name__ == "__main__":
    root = tk.Tk()
    app = ClienteApp(root)
    root.mainloop() 