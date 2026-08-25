import socket
import threading
import datetime
import tkinter as tk
from tkinter import ttk, messagebox

# --- LÓGICA DE NEGOCIO ---
class CalculoImc:
    @staticmethod
    def procesar(peso: float, altura: float):
        if peso <= 0 or altura <= 0:
            return 0.0, "ERROR: El peso y la altura deben ser mayores que 0"
        
        imc = peso / (altura * altura)
        
        if imc < 18.5:
            msj = "Debes consultar un Medico, tu peso es muy bajo"
        elif 18.5 <= imc <= 24.9:
            msj = "Estas bien de peso"
        elif 24.9 < imc <= 29.9:
            msj = "Debes bajar un poco de peso"
        else:
            msj = "Debes consultar un Medico, tu peso es muy alto"
            
        return imc, msj

# --- INTERFAZ Y SERVIDOR TCP ---
class ServidorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Servidor IMC")
        self.root.geometry("450x320")
        self.root.resizable(False, False)

        self.servidor_socket = None
        self.activo = False
        self.clientes = []

        self._crear_interfaz()

    def _crear_interfaz(self):
        # Título
        lbl_titulo = tk.Label(self.root, text="SERVIDOR IMC", font=("Arial", 16, "bold"))
        lbl_titulo.pack(pady=5)

        # Pestañas
        self.notebook = ttk.Notebook(self.root)
        self.tab_conexion = ttk.Frame(self.notebook)
        self.tab_log = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_conexion, text="CONEXIÓN")
        self.notebook.add(self.tab_log, text="LOG DE CONEXIONES")
        self.notebook.pack(expand=True, fill="both", padx=10, pady=5)

        # Tab Conexión
        tk.Label(self.tab_conexion, text="DIRECCIÓN IP:").place(x=20, y=20)
        self.txt_ip = tk.Entry(self.tab_conexion, width=20)
        self.txt_ip.insert(0, self._obtener_ip_local())
        self.txt_ip.config(state="readonly")
        self.txt_ip.place(x=150, y=20)

        tk.Label(self.tab_conexion, text="PUERTO DE RED:").place(x=20, y=60)
        self.txt_puerto = tk.Entry(self.tab_conexion, width=20)
        self.txt_puerto.insert(0, "9007")
        self.txt_puerto.place(x=150, y=60)

        tk.Label(self.tab_conexion, text="ESTADO:").place(x=20, y=100)
        self.lbl_estado = tk.Label(self.tab_conexion, text="DETENIDO", fg="red", font=("Arial", 10, "bold"))
        self.lbl_estado.place(x=150, y=100)

        self.btn_iniciar = tk.Button(self.tab_conexion, text="INICIAR", fg="green", font=("Arial", 10, "bold"),
                                     width=15, command=self.toggle_servicio)
        self.btn_iniciar.place(x=140, y=140)

        # Tab Log
        self.caja_log = tk.Text(self.tab_log, height=9, width=50, state="disabled")
        self.caja_log.pack(padx=10, pady=5)
        
        self.btn_limpiar = tk.Button(self.tab_log, text="LIMPIAR", command=self.limpiar_log)
        self.btn_limpiar.pack(anchor="e", padx=10, pady=2)

    def _obtener_ip_local(self):
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "127.0.0.1"

    def log(self, mensaje, ip=None):
        ahora = datetime.datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")
        linea = f"{ip} -> {ahora} - {mensaje}\n" if ip else f"{ahora} - {mensaje}\n"
        
        self.caja_log.config(state="normal")
        self.caja_log.insert(tk.END, linea)
        self.caja_log.see(tk.END)
        self.caja_log.config(state="disabled")

    def limpiar_log(self):
        self.caja_log.config(state="normal")
        self.caja_log.delete("1.0", tk.END)
        self.caja_log.config(state="disabled")

    def toggle_servicio(self):
        if not self.activo:
            self.iniciar_servicio()
        else:
            self.detener_servicio()

    def iniciar_servicio(self):
        try:
            puerto = int(self.txt_puerto.get())
            self.servidor_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.servidor_socket.bind(("0.0.0.0", puerto))
            self.servidor_socket.listen(5)
            self.activo = True

            self.btn_iniciar.config(text="DETENER", fg="red")
            self.lbl_estado.config(text="ONLINE", fg="green")
            self.log(f"Servidor disponible en el Puerto {puerto}")

            threading.Thread(target=self._esperar_conexiones, daemon=True).start()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar el servidor: {e}")

    def _esperar_conexiones(self):
        while self.activo:
            try:
                cliente_sock, direccion = self.servidor_socket.accept()
                ip_cliente = direccion[0]
                self.clientes.append(cliente_sock)
                self.log(f"Cliente {ip_cliente} conectado")
                threading.Thread(target=self._atender_cliente, args=(cliente_sock, ip_cliente), daemon=True).start()
            except Exception:
                break

    def _atender_cliente(self, cliente_sock, ip):
        try:
            while self.activo:
                self.log("Esperando el PESO:", ip)
                data_peso = cliente_sock.recv(1024).decode('utf-8')
                if not data_peso:
                    break
                peso = float(data_peso)
                self.log(f"PESO: {peso}", ip)

                self.log("Esperando La Altura:", ip)
                data_altura = cliente_sock.recv(1024).decode('utf-8')
                if not data_altura:
                    break
                altura = float(data_altura)
                self.log(f"ALTURA: {altura}", ip)

                imc, msj = CalculoImc.procesar(peso, altura)
                self.log(f"IMC: {imc:.6f}", ip)
                self.log(f"MENSAJE: {msj}", ip)

                respuesta = f"{imc:.6f}|{msj}"
                cliente_sock.sendall(respuesta.encode('utf-8'))
        except Exception:
            pass
        finally:
            self.log(f"Cliente {ip} Desconectado")
            if cliente_sock in self.clientes:
                self.clientes.remove(cliente_sock)
            cliente_sock.close()

    def detener_servicio(self):
        self.activo = False
        if self.servidor_socket:
            self.servidor_socket.close()
        for c in self.clientes:
            try:
                c.close()
            except Exception:
                pass
        self.clientes.clear()
        self.btn_iniciar.config(text="INICIAR", fg="green")
        self.lbl_estado.config(text="OFF LINE", fg="red")
        self.log("Servidor detenido")

if __name__ == "__main__":
    root = tk.Tk()
    app = ServidorApp(root)
    root.mainloop()