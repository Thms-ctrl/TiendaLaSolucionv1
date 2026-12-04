import sqlite3
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import BOTH
from tkinter import Toplevel
from tkinter import messagebox
from tkinter import ttk
from tkinter import simpledialog
from tkinter import scrolledtext

class caja:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title('Caja')
        self.ventana.geometry('800x600+240+50')
        self.ventana.minsize(width=800, height=600)
        self.ventana.resizable(False, False)
        PATH = Path(__file__).resolve().parent
        iconPath = PATH / 'money.png'
        try:
            self.icono = tk.PhotoImage(file=str(iconPath))
            self.ventana.iconphoto(True, self.icono)
        except Exception:
            pass
        
        def close():
            decision = messagebox.askyesno('Cerrar programa', '¿Estás seguro que deseas cerrar el programa?')
            if decision:
                self.ventana.destroy()

        self.ventana.protocol('WM_DELETE_WINDOW', close)

        #Conexión a base de datos
        self.conexion = sqlite3.connect('datos.db')
        self.cursor = self.conexion.cursor()

        empleados = [
            (1500, 'Thomas', 'ADMIN', 'thomasabdielfunez.az@gmail.com'),
            (1600, 'Nelson', 'ADMIN', 'hhjjhhj0t@gmail.com'),
            (1700, 'Rodolfo', 'EMPLEADO', 'dark749856@gmail.com')
        ]
        
        self.cursor.execute('CREATE TABLE IF NOT EXISTS empleados (id INTEGER PRIMARY KEY, nombre TEXT, rol TEXT, correo TEXT)')
        self.cursor.execute('CREATE TABLE IF NOT EXISTS sesiones (id INTEGER, nombre TEXT, fecha DATETIME)')
        self.cursor.executemany('''
            INSERT OR IGNORE INTO empleados (id, nombre, rol, correo) 
            VALUES (?, ?, ?, ?)''', empleados)
        self.conexion.commit()

        def crearBotonDeAdmin():
            '''Actualiza el panel de administración'''
            self.cursor.execute('SELECT id, nombre, tiempo FROM sesiones ORDER BY tiempo DESC LIMIT 100')
            for row in self.cursor.fetchall():
                self.iniciosDeSesion.insert('', tk.END, values=row)

            self.boton6 = crearBotonMenu(
                        '🔨 Administración', 
                        0.85, 
                        command=lambda: cambioDeFrames('configuraciones')
                    )
            self.iniciosDeSesion.place(relx=0.05, rely=0.22)

        # verificar con base de datos
        def verificacionDeId():
            """Verifica que el inicio de sesión sea correcto y guarda la sesión dentro de la db"""
            entrada = self.idEntry.get()
            self.cursor.execute('SELECT * FROM EMPLEADOS WHERE id = ?', (entrada,))
            resultado = self.cursor.fetchone()
            
            if resultado:
                ahora = datetime.now()
                ahora = ahora.replace(microsecond=0)
                self.cursor.execute('INSERT INTO sesiones VALUES(?, ?, ?)', (resultado[0], resultado[1], ahora))
                self.conexion.commit()
                messagebox.showinfo("Acceso permitido", f'¡Usuario válido, bienvenido {resultado[1]}!')
                self.frameLogin.place_forget()
                self.frames['dashboard'].place(relwidth=1, relx=0.25, relheight=1)
                self.barraDeEstado.lift()
                self.lineaSeparador.lift()
                self.lineaSeparador2.lift()
                self.nombre = resultado[1]
                self.rol = resultado[2]
                self.cajero.config(text=f'Cajero: {self.nombre}')
                self.label2Banda.config(text=f'¡Hola de nuevo, \n {self.nombre}!')
                if self.rol == 'ADMIN':
                    crearBotonDeAdmin()
            else:
                messagebox.showerror('Error', 'Acceso denegado.')
                self.idEntry.delete(0, tk.END)

        # Funciones
        def hover(e):
            '''Es el hover de los botones, edita el borderwidth'''
            e.widget.config(borderwidth=1)

        def hoverAfter(e):
            '''Es el after hover de los botones, edita el borderwidth'''
            e.widget.config(borderwidth=0)

        def hoverAfterNormalButton(e):
            e.widget.config(border=1.5)
            
        def actualizarReloj():
            '''Actualiza el reloj en la barra superior'''
            textoAhora = datetime.now()
            textoAhora = textoAhora.replace(microsecond=0)
            self.reloj.config(text=textoAhora)
            self.reloj.after(1000, actualizarReloj)
        
        def crearBotonMenu(texto, rely, relwid=None,**kwargs):
            '''Crea el botón de la barra de al lado, formato: texto, target, rely, relwid, **kwargs'''
            btn = tk.Button(
                banda,
                text=texto,
                bg='gray20',
                fg='white',
                font=('Segoe UI', 11),
                borderwidth=0,
                pady=0,
                cursor='hand2',
                **kwargs
            )

            btn.bind('<Enter>', hover)
            btn.bind('<Leave>', hoverAfter)
            btn.place(relx=0.25, rely=rely, relwidth=relwid)
            return btn

        def crearBoton(frm, x, y, texto, **kwargs):
            '''Crea un botón personalizado, formato: frm, x, y, text, **kwargs'''
            boton = tk.Button(
                frm,
                text = texto,
                fg = 'white',
                bg = 'gray12',
                cursor='hand2',
                **kwargs
            )

            boton.bind('<Enter>', hover)
            boton.bind('<Leave>', hoverAfterNormalButton)
            boton.place(relx=x, rely=y)
            return boton

        def crearLabels(frm, x, y, texto, **kwargs):
            """Crea labels personalizados usando el formato: frm, x, y, texto, **kwargs"""
            anchor = kwargs.pop('anchor', None)
            label = tk.Label(frm, text=texto, **kwargs)
            label.place(relx=x, rely=y, anchor=anchor)
            return label

        def crearFrames(frm, x, y, w, h, **kwargs):
            '''Creación de frames personalizados (frm, x, y, w, h, bgcol, border)'''
            contenedor = tk.Frame(frm,
                **kwargs
            )
            contenedor.place(relx=x, rely=y, relwidth=w, relheight=h)
            return contenedor

        def añadirSaldo(entrada):
            self.saldo += entrada
            self.saldoDash.config(text=f'L.{self.saldo:.2f}')

        def añadirVentas(entrada):
            self.gananciaVentas += entrada
            self.ventasDash.config(text=f'L.+{self.gananciaVentas:.2f}')

        def añadirCompras(entrada):
            self.gastoCompras += entrada
            self.comprasDash.config(text=f'L.-{self.gastoCompras:.2f}')

        def confirmacion(*args):
            entry = self.añadirEfectivo.get()
            try:
                entry = int(entry)
                if entry < 0:
                    messagebox.showerror('Error', 'No puedes ingresar cantidades menores a 0.')
                    return
                ask = messagebox.askyesno('Añadir efectivo', f'Estás seguro que deseas añadir L.{entry}')
                if ask:
                    messagebox.showinfo('Éxito', f'Se añadieron L.{entry} exitosamente.')
                    añadirSaldo(entry)
                    self.porciento = self.saldo * 0.60
                    actVariables()
                else:
                    messagebox.showwarning('Cancelación', 'No se añadió dinero a la caja.')
                    return
            except ValueError:
                messagebox.showerror('Error', 'No puedes dejar vacío, o ingresar texto en este campo.')
                return

        def onSelect(e, tipo='venta'):
            '''Activa la segunda barra al elegir el cliente o distribuidor'''
            esVenta = (tipo == 'venta')
            comboOrigen = self.tipoCliente if esVenta else self.tipoDistribuidor
            comboDestino = self.objeto if esVenta else self.objetoCompra
            catalogo = self.productos if esVenta else self.comprasDist
            valor = comboOrigen.get()
            comboDestino.config(state='enabled')
            comboDestino['values'] = list(catalogo.get(valor, []))

        self.gasto = 0
        self.productosCompras = {}
        self.listVenta = []

        def añadirObjeto(tipo='venta'):
            '''Define los diferentes items que se usarán más a futuro, y también lo añade al treeview'''
            esVenta = (tipo == 'venta')
            comboEntidad = self.tipoCliente if esVenta else self.tipoDistribuidor
            comboObjeto = self.objeto if esVenta else self.objetoCompra
            item = comboObjeto.get()
            entidad = comboEntidad.get()

            if not item.isalpha():
                messagebox.showerror('Error', 'Solo puedes ingresar texto en este campo')
                return

            if item not in self.ventaProductos:
                messagebox.showerror('Error', 'Este producto no existe.')
                return

            if esVenta and item in self.listVenta:
                messagebox.showerror('Error', 'Ya está añadido a la lista de pedidos, intenta eliminarlo y elegir otra cantidad.')
                return
            elif not esVenta and item in self.productosCompras:
                messagebox.showerror('Error', 'Ya está añadido a la lista de pedidos, intenta eliminarlo y elegir otra cantidad.')
                return

            cantidad = simpledialog.askinteger('Cantidad', 'Ingresa la cantidad (Kg) que desea')
            if cantidad <= 0:
                messagebox.showerror('Error', 'No puedes ingresar números negativos o dejar vacío este campo')
                return

            comboEntidad.config(state='disabled')


            if esVenta:
                if stock[item] < 0:
                    messagebox.showerror('Error', 'El stock de este producto se encuentra vacío.')
                    return
                elif stock[item] < cantidad:
                    messagebox.showerror('Error', 'No hay suficiente producto en stock, ¿comprar a un proveedor?')
                    return
                self.cantidad = cantidad
                self.item = item
                self.precio = self.ventaProductos.get(item, 0)
                self.listVenta.append(item)
                self.totalFac = self.precio * self.cantidad
                self.cuenta += self.totalFac
                pedido = f"     {self.item:<18}L.{self.precio:<15}{self.cantidad:<15}L.{self.totalFac}"
                self.ventasFac.append(pedido)
                listaProductos.insert('', tk.END, values=(self.item, 'L.' + str(self.precio), str(self.cantidad)+'kg', 'L.' + str(self.totalFac)))
            else:
                
                self.cantidadCompra = cantidad
                self.itemCompra = item
                preciosDistribuidor = self.comprasPrec.get(item, {})
                self.precioCompra = preciosDistribuidor.get(entidad, 0)
                self.totalCompra = self.precioCompra * self.cantidadCompra
                self.gasto += self.totalCompra
                self.productosCompras[item] = cantidad
                tablaCompras = getattr(self, 'listaProductosCompras', None)
                if tablaCompras:
                    tablaCompras.insert('', tk.END, values=(self.itemCompra, 'L.' + str(self.precioCompra), str(self.cantidadCompra)+'kg', 'L.' + str(self.totalCompra)))

        def factura(esventa):
            '''Factura, literalmente, factura, pero en caso de ser falso, hace una compra, lógica conjunta claro que sí'''
            if esventa:
                if self.ventasFac:
                    if self.cuenta >= 5000:
                        descuento = self.cuenta * 0.10
                    elif self.cuenta >= 1000:
                        descuento = self.cuenta * 0.05
                    else:
                        descuento = 0

                    impuesto = self.cuenta * 0.07

                    total = self.cuenta + impuesto - descuento
                    stock[self.item] -= self.cantidad
                    kgVendidos[self.item] +=self.cantidad
                    self.listVenta.clear()
                    self.ventas += 1
                    self.volVentas += total
                    if total > self.ventaMax:
                        self.ventaMax = total
                    self.productoEstrella = max(kgVendidos, key=kgVendidos.get, default=None)
                    self.porciento = self.saldo * 0.60
                    añadirSaldo(total)
                    añadirVentas(total)
                    actVariables()
                    fact = Toplevel(self.ventana)
                    facturado = scrolledtext.ScrolledText(fact, width=65, height=10, wrap=tk.WORD, font=("Consolas", 12))
                    texto = """
================================================================
                        FACTURA
===============================================================
|   Producto    |     Precio    |   Kilogramos    |   Total   |
---------------------------------------------------------------
"""
                    texto2 = f'''
================================================================
Cajero                                 : {self.nombre}
================================================================
Descuento                              : L. {descuento:.2f}
================================================================
Impuesto (7%)                          : L. {impuesto:.2f}
================================================================
Total                                  : L. {total:.2f}
================================================================
                ¡GRACIAS POR PREFERIRNOS!
================================================================
                    '''
                    facturado.insert(tk.END, texto)
                    facturado.insert(tk.END, '\n'.join(self.ventasFac))
                    facturado.insert(tk.END, texto2)
                    
                    self.ventasFac.clear()
                    self.cuenta = 0 
                    listaProductos.delete(*listaProductos.get_children())
                    self.tipoCliente.config(state='enabled')
                    facturado.pack(fill=BOTH, expand=True)


                else:
                    messagebox.showerror('Error', 'No has ingresado ningún producto.')
            else:
                ask = messagebox.askyesno('Confirmación', '¿Estás seguro que deseas realizar esta acción?')
                if ask:
                    if self.saldo >= self.gasto: 
                        if self.totalCompra:
                            for item, precio in self.productosCompras.items():
                                stock[item] += precio
                            self.compras += 1
                            self.volCompras += self.gasto
                            if self.gasto > self.compraMax:
                                self.compraMax = self.gasto
                            self.porciento = self.saldo * 0.60
                            añadirSaldo(-self.gasto)
                            añadirCompras(self.gasto)
                            actVariables()
                            self.gasto = 0 
                            self.productosCompras.clear()
                            self.listaProductosCompras.delete(*self.listaProductosCompras.get_children())
                            messagebox.showinfo('Éxito', 'El producto ahora se encuentra en stock')
                        else:
                            messagebox.showerror('Error', 'No has ingresado ningún valor')
                            return
                    else:
                        messagebox.showerror('Error', 'El saldo de la caja no es suficiente para realizar la compra.')
                else:
                    messagebox.showwarning('Advertencia', 'No se realizó la operación.')
                
            
        def menu(e):
            '''Hace aparecer el men[u al clickar un objeto para eliminar]'''
            clicked = listaProductos.identify_row(e.y)
            if clicked:
                listaProductos.selection_set(clicked)
                menuP.tk_popup(e.x_root, e.y_root)

        def eliminar():
            '''elimina el objeto seleccionado, es el comando del menú '''
            elegido = listaProductos.selection()
            eleccion = listaProductos.selection_get()
            listaProductos.delete(elegido)
            del self.productosVenta[eleccion]

        def actVariables():
            '''Actualiza los labels en los reportes y al cerrar la caja'''
            saldoDisplay.config(text=f'A. SALDO EN CAJA: L.{self.saldo:.2f}')
            ventasDisplay.config(text=f'B. VENTAS REALIZADAS EN EL DÍA: {self.ventas}')
            comprasDisplay.config(text=f'C. COMPRAS REALIZADAS EN EL DÍA: {self.compras}')
            volVentasDisplay.config(text=f'D. VOLUMEN DE VENTAS: L.{self.volVentas:.2f}')
            volComprasDisplay.config(text=f'E. VOLUMEN DE COMPRAS: L.{self.volCompras:.2f}')
            maxVentaDisplay.config(text=f'F. VENTA MÁXIMA DEL DÍA: L.{self.ventaMax:.2f}')
            maxCompraDisplay.config(text=f'G. COMPRA MÁXIMA DEL DÍA: L.{self.compraMax:.2f}')
            productoEstrella.config(text=f'H. PRODUCTO ESTRELLA DEL DÍA: {self.productoEstrella}')

            self.ventasDash.config(text=f'L.+{self.gananciaVentas:.2f}')
            self.comprasDash.config(text=f'L.-{self.gastoCompras:.2f}')
            
            self.porciento = self.saldo * 0.60
            porcentaje.config(text=f'Solo puedes ingresar L.{self.porciento:.2f}')

        def afterClose():
            '''Hace que si clickas un boton que no sea dashboard, te tire al dashboard'''
            frame = self.frameActivo.get()
            if frame != 'dashboard':
                self.frames[frame].place_forget()
                self.frames['dashboard'].place(relwidth=1, relx=0.25, relheight=1)

        def cajaCerrada(*args):
            '''Cierra la caja directamente al terminar el depósito, *args para aceptar el argumento del bind'''
            dinero = deposito.get()
            try:
                dinero = float(dinero)
                if not dinero:
                    messagebox.showerror('Error', 'No puedes dejar esta campo vacío.')
                    return
                if dinero > self.porciento:
                    messagebox.showerror("Error", f"No puedes ingresar más que el 60% del dinero (L.{self.porciento}).")
                    return
                if dinero < 0:
                    messagebox.showerror('Error', 'No puedes ingresar cantidades negativas.')
                    return       
            except ValueError:
                messagebox.showerror('Error', 'No puedes ingresar texto en este campo.')
                return
            ask = messagebox.askyesno('Confirmación', f'¿Estás seguro que deseas depositar L.{dinero}?')
            if not ask:
                return
            messagebox.showinfo('Éxito', f'Se ha cerrado la caja efectivamente. Depositó L.{dinero} en el banco.')
            añadirSaldo(-dinero)
            actVariables()
            cierreYApertura(False)
        
        def cierreYApertura(esApertura):
            if esApertura:
                self.gastoCompras = 0
                self.gananciaVentas = 0
                self.totalCompra = 0
                self.ventas = 0 
                self.compras = 0
                self.volVentas = 0
                self.volCompras = 0 
                self.ventaMax = 0
                self.compraMax = 0
                self.productoEstrella = None
                for key in kgVendidos:
                    kgVendidos[key] = 0.00
                actVariables()
                cajaCerradaDash.place_forget()
                self.seccionDash.place(relx=0, rely=0, relwidth=1, relheight=1)
                self.boton1.config(command=lambda: cambioDeFrames('dashboard'))
                self.boton2.config(command=lambda: cambioDeFrames('ventas'))
                self.boton3.config(command=lambda: cambioDeFrames('compras'))
                self.boton5.config(command=lambda: cambioDeFrames('cerrar'))
                messagebox.showinfo('Éxito', f'¡Bienvenido de nuevo!, {self.nombre}')
            else:
                frame = self.frameActivo.get()
                self.frames[frame].place_forget()
                self.frames['dashboard'].place(relwidth=1, relx=0.25, relheight=1)
                self.boton1.config(command=afterClose)
                self.boton2.config(command=afterClose)
                self.boton3.config(command=afterClose)
                self.boton5.config(command=afterClose)
                self.seccionDash.place_forget()
                cajaCerradaDash.place(relx=0, rely=0, relwidth=1, relheight=1)
             
        # Banda de al lado
        banda = tk.Frame(self.ventana, 
            bg='gray20', 
            width=50)

        labelBanda = tk.Label(
            banda, 
            text='Tienda \nLa Solución',
            bg='gray20', 
            fg='white', 
            font=('Segoe UI', 18,'bold')
        )
        labelBanda.place(relx=0.15, rely=0.06)

        self.label2Banda = tk.Label(banda, 
            text=f'¡Hola de nuevo!', 
            bg='gray20', 
            fg='gray88', 
            font=('Segoe UI', 12, 'italic'))
        self.label2Banda.place(relx=0.2, rely=0.18)

        # Barra de estado
        self.barraDeEstado = crearFrames(self.ventana, 
            0.25, 0, 0.75, 0.07, 
            bg = 'gray20', 
            border = 10
        )
        
        self.cajero = crearLabels(
            self.barraDeEstado, 
            0.01, 0, 
            'Cajero:', 
            fg='white', 
            bg='gray20', 
            font=('Segoe UI', 12)
        )

        self.reloj = crearLabels(
            self.barraDeEstado, 
            0.72, 0, 
            '', 
            fg='white', 
            bg='gray20', 
            font=('Segoe UI', 12)
        )

        actualizarReloj()

        self.lineaSeparador = tk.Frame(self.ventana, bg='black')
        self.lineaSeparador.place(
            relx=0.25, 
            rely=0, 
            width=2, 
            relheight=1
        )
        self.lineaSeparador2 = crearFrames(self.ventana, 
            0.25, 0.07, 1, 0.004, 
            bg = 'black'
        )

        # Frames
        self.frameActivo = tk.StringVar(value='dashboard')
        self.frames = {}
        self.frames['dashboard'] = tk.Frame(self.ventana, bg='gray12')
        self.frames['ventas'] = tk.Frame(self.ventana, bg='gray12')
        self.frames['compras'] = tk.Frame(self.ventana, bg='gray12')
        self.frames['reportes'] = tk.Frame(self.ventana, bg='gray12')
        self.frames['cerrar'] = tk.Frame(self.ventana, bg='gray12')
        self.frames['configuraciones'] = tk.Frame(self.ventana, bg='gray12')

        #Variables globales y diccionarios
        self.saldo = 0.0
        self.totalCompra = 0
        self.ventas = 0 
        self.compras = 0
        self.volVentas = 0
        self.volCompras = 0 
        self.ventaMax = 0
        self.compraMax = 0
        self.productoEstrella = None
        self.gastoCompras = 0.0
        self.gananciaVentas = 0.0
        kgVendidos = {'Azúcar': 0.0, 'Avena': 0.0, 'Trigo': 0.0, 'Maíz': 0.0}
        stock = {
            'Azúcar': 50,
            'Avena': 50,
            'Trigo': 50,
            'Maíz': 50
        }

        self.productos = {
            'A': {'Azúcar', 'Avena', 'Trigo', 'Maíz'},
            'B': {'Azúcar', 'Avena', 'Trigo'},
            'C': {'Maíz'}
        }

        self.ventaProductos = {
            'Azúcar': 30,
            'Avena': 25,
            'Trigo': 32,
            'Maíz': 20
        }

        self.comprasDist = {
            'A': {'Azúcar', 'Maíz' },
            'B': {'Avena', 'Trigo'},
            'C': {'Maíz'}
        }

        self.comprasPrec = {
            'Azúcar': {'A': 25},
            'Avena': {'B': 20, 'C': 22},
            'Trigo': {'B': 30},
            'Maíz': {'A': 18, 'C': 19}
        }


        # Dashboard
        #### Caja cerrada ####
        cajaCerradaDash = crearFrames(
            self.frames['dashboard'], 
            0, 0, 1, 1, 
            bg = 'gray12'
        )

        crearLabels(
            cajaCerradaDash,
            0.215, 0.3,
            'CAJA CERRADA',
            fg='white',
            bg='gray12',
            font=('Segoe UI', 26, 'bold') 
        )

        crearLabels(
            cajaCerradaDash,
            0.18, 0.38,
            '¿Listo para para un nuevo día?',
            fg='white',
            bg='gray12',
            font=('Segoe UI', 18) 
        )

        crearLabels(
            cajaCerradaDash,
            0.1, 0.45,
            'Ya no puedes realizar más operaciones, solo acceder a reportes.',
            fg='white',
            bg='gray12',
            font=('Segoe UI', 12, 'italic') 
        )

        crearBoton(
            cajaCerradaDash,
            0.32, 0.53,
            'Apertura',
            font=('Segoe UI', 12),
            command=lambda: cierreYApertura(True)
        )

        #### Caja abierta ####
        self.seccionDash = crearFrames(self.frames['dashboard'], 
            0, 0, 1, 1, 
            bg='gray12'
        )

        crearLabels(
            self.seccionDash, 
            0.36, 0.11, 
            'Especificaciones Generales', 
            bg='gray12', 
            fg='white', 
            font=('Segoe UI', 16), 
            anchor='center'
        )

        crearLabels(
            self.seccionDash, 
            0.10, 0.14, 
            'Aquí podrás ingresar el efectivo a la caja y ver las transacciones', 
            bg='gray12', 
            fg='white', 
            font=('Segoe UI', 12)
        )

        contenedor1 = crearFrames(
            self.seccionDash, 
            0.02, 0.23, 0.22, 0.18,
            bg='white'
        )

        crearLabels(
            contenedor1, 
            0.02, 0.05, 
            'Saldo en Caja', 
            fg='gray25', 
            bg='white', 
            font=('Segoe UI', 14, 'bold')
        )
        self.saldoDash = crearLabels(
            contenedor1, 
            0.5, 0.8, 
            f'L.{self.saldo:.2f}', 
            fg='gray20', 
            bg='white', 
            font=('Segoe UI', 30, 'normal'), 
            anchor='center'
        )

        contenedor2 = crearFrames(
            self.seccionDash, 
            0.26, 0.23, 0.22, 0.18,
            bg='white'
        )
        crearLabels(
            contenedor2, 
            0.02, 0.05, 
            'Gasto en Compras', 
            fg='gray20', 
            bg='white', 
            font=('Segoe UI', 14, 'bold')
        )
        self.comprasDash = crearLabels(
            contenedor2, 
            0.5, 0.8, 
            f'L.-{self.gastoCompras:.2f}', 
            fg='red2', 
            bg='white', 
            font=('Segoe UI', 30, 'normal'), 
            anchor='center'
        )

        contenedor3 = crearFrames(
            self.seccionDash, 
            0.5, 0.23, 0.22, 0.18,
            bg='white'    
        )

        crearLabels(
            contenedor3, 
            0.02, 0.05, 
            'Ganancias totales', 
            fg='gray25', 
            bg='white', 
            font=('Segoe UI', 14, 'bold')
        )

        self.ventasDash = crearLabels(
            contenedor3, 
            0.5, 0.8, 
            f'L.+{self.gananciaVentas:.2f}', 
            fg='green4', 
            bg='white', 
            font=('Segoe UI', 30, 'normal'),
            anchor='center'
        )

        crearLabels(
            self.seccionDash, 
            0.02, 0.43, 
            'Ingreso de efectivo', 
            fg='white', 
            bg='gray12', 
            font=('Segoe UI', 18, 'bold')
        )
        descripcionDinero = tk.Label(
            self.seccionDash, 
            text='Aquí tienes la capacidad de añadir efectivo a la caja',
            font=('Segoe UI', 12, 'italic'), 
            fg='white', 
            bg='gray12')
        descripcionDinero.place(relx=0.02, rely=0.49)
        self.añadirEfectivo = tk.Entry(
            self.seccionDash, 
            width=20, 
            font=('Segoe UI', 16), 
            border=4)
        self.añadirEfectivo.place(relx=0.02, rely=0.545)
        self.añadirEfectivo.bind('<Return>', confirmacion)
        
        crearBoton(
            self.seccionDash, 
            0.02, 0.63, 
            'Añadir efectivo',
            font=('Segoe UI', 14),
            command = confirmacion
        )

        ##### VENTASSS #####

        crearLabels(
            self.frames['ventas'], 
            0.25, 0.08, 
            'Ventas y facturación', 
            fg='white', 
            bg='gray12', 
            font=('Segoe UI', 16)
        )
        crearLabels(
            self.frames['ventas'], 
            0.145, 0.15, 
            'Aquí podrás vender al cliente el producto en stock.', 
            fg='white', 
            bg='gray12', 
            font=('Segoe UI', 12)
        )

        crearLabels(
            self.frames['ventas'],
            0.03, 0.22,
            'Tipo de Cliente',
            fg='white',
            bg='gray12',
            font=('Segoe UI', 14, 'bold')
        )

        crearLabels(
            self.frames['ventas'],
            0.03, 0.27,
            'Seleccione el tipo de cliente',
            fg='white',
            bg='gray12',
            font=('Segoe UI', 12, 'italic')
        )

        self.tipoCliente = ttk.Combobox(
            self.frames['ventas'], 
            foreground='black'
        )

        self.tipoCliente.place(relx=0.03, rely=0.32)
        self.clientes = ['A', 'B', 'C']
        self.tipoCliente['values'] = self.clientes
        self.tipoCliente.bind('<<ComboboxSelected>>', lambda e: onSelect(e, 'venta'))

        crearLabels(
            self.frames['ventas'],
            0.48, 0.22,
            'Producto a vender',
            fg='white',
            bg='gray12',
            font=('Segoe UI', 14, 'bold')
        )

        self.objeto = ttk.Combobox(
            self.frames['ventas'], 
            foreground='black',
            state='disabled'
        )

        crearLabels(
            self.frames['ventas'], 
            0.48, 0.27, 
            'Seleccione el producto',
            bg='gray12',
            fg='white',
            font=('Segoe UI', 12, 'italic')            
        )

        self.objeto.place(relx=0.485, rely=0.32)

        self.ventasFac = []
        self.cuenta = 0

        crearBoton(
            self.frames['ventas'],
            0.286, 0.40,
            'Añadir producto',
            font=('Segoe UI', 12),
            command = lambda: añadirObjeto('venta')
        )

        columnas = ('Producto', 'Precio', 'Cantidad', 'Total')
        listaProductos = ttk.Treeview(self.frames['ventas'], columns=columnas, show='headings')
        listaProductos.heading('Producto', text='Producto')
        listaProductos.heading('Precio', text='Precio')
        listaProductos.heading('Cantidad', text='Cantidad (Kg)')
        listaProductos.heading('Total', text='Total')

        listaProductos.column('Producto', width=200)
        listaProductos.column('Precio', width=120)
        listaProductos.column('Cantidad', width=120)
        listaProductos.column('Total', width=100)


        crearBoton(
            self.frames['ventas'], 
            0.3, 0.85, 
            'Facturar', 
            font=('Segoe UI', 14),
            command = lambda: factura(True)
        )
        
        menuP = tk.Menu(self.frames['ventas'], tearoff=0, cursor='hand2')
        menuP.add_command(label='Eliminar producto', command=eliminar)
        listaProductos.bind('<Button-3>', menu)
        listaProductos.place(rely=0.47, relx=0.039)

        ###### COMPRASSSS ######

        crearLabels(
            self.frames['compras'], 
            0.23, 0.08, 
            'Compra a proveedores', 
            fg='white', 
            bg='gray12', 
            font=('Segoe UI', 16)
        )
        crearLabels(
            self.frames['compras'], 
            0.05, 0.15, 
            'Aquí podrás comprar producto a los proveedores para reabastecer el stock.', 
            fg='white', 
            bg='gray12', 
            font=('Segoe UI', 12)
        )

        crearLabels(
            self.frames['compras'],
            0.03, 0.22,
            'Tipo de proveedor',
            fg='white',
            bg='gray12',
            font=('Segoe UI', 14, 'bold')
        )

        crearLabels(
            self.frames['compras'],
            0.03, 0.27,
            'Seleccione el tipo de proveedor',
            fg='white',
            bg='gray12',
            font=('Segoe UI', 12, 'italic')
        )

        self.tipoDistribuidor = ttk.Combobox(
            self.frames['compras'], 
            foreground='black'
        )

        self.tipoDistribuidor.place(relx=0.03, rely=0.32)
        self.dist = ['A', 'B', 'C']
        self.tipoDistribuidor['values'] = self.dist
        self.tipoDistribuidor.bind('<<ComboboxSelected>>', lambda e: onSelect(e, 'compra'))

        crearLabels(
            self.frames['compras'],
            0.48, 0.22,
            'Producto a comprar',
            fg='white',
            bg='gray12',
            font=('Segoe UI', 14, 'bold')
        )

        self.objetoCompra = ttk.Combobox(
            self.frames['compras'], 
            foreground='black',
            state='disabled'
        )

        crearLabels(
            self.frames['compras'], 
            0.48, 0.27, 
            'Seleccione el producto',
            bg='gray12',
            fg='white',
            font=('Segoe UI', 12, 'italic')            
        )

        self.objetoCompra.place(relx=0.485, rely=0.32)

        crearBoton(
            self.frames['compras'],
            0.286, 0.40,
            'Añadir producto',
            font=('Segoe UI', 12),
            command = lambda: añadirObjeto('compra')
        )

        columnasCompras = ('Producto', 'Precio', 'Cantidad', 'Total')
        self.listaProductosCompras = ttk.Treeview(self.frames['compras'], columns=columnasCompras, show='headings')
        self.listaProductosCompras.heading('Producto', text='Producto')
        self.listaProductosCompras.heading('Precio', text='Precio')
        self.listaProductosCompras.heading('Cantidad', text='Cantidad (Kg)')
        self.listaProductosCompras.heading('Total', text='Total')

        self.listaProductosCompras.column('Producto', width=200)
        self.listaProductosCompras.column('Precio', width=120)
        self.listaProductosCompras.column('Cantidad', width=120)
        self.listaProductosCompras.column('Total', width=100)

        menuCompras = tk.Menu(self.frames['compras'], tearoff=0, cursor='hand2')
        def eliminarCompra():
            elegido = self.listaProductosCompras.selection()
            eleccion = self.listaProductosCompras.selection_get()
            self.listaProductosCompras.delete(elegido)
            del self.productosCompras[eleccion]
            
        menuCompras.add_command(label='Eliminar producto', command=eliminarCompra)

        def menuC(e):
            clicked = self.listaProductosCompras.identify_row(e.y)
            if clicked:
                self.listaProductosCompras.selection_set(clicked)
                menuCompras.tk_popup(e.x_root, e.y_root)

        self.listaProductosCompras.bind('<Button-3>', menuC)
        self.listaProductosCompras.place(rely=0.47, relx=0.039)

        crearBoton(
            self.frames['compras'], 
            0.3, 0.85, 
            'Comprar', 
            font=('Segoe UI', 14),
            command = lambda: factura(False)
        )

        ########              ########
        ######## REPORTESSSSS ########
        ########              ########

        crearLabels(
            self.frames['reportes'], 
            0.32, 0.08, 
            'Reportes', 
            fg='white', 
            bg='gray12', 
            font=('Segoe UI', 16, 'bold')
        )
        crearLabels(
            self.frames['reportes'], 
            0.15, 0.14, 
            'Aquí podrás ver un resumen de las actividades diarias.', 
            fg='white', 
            bg='gray12', 
            font=('Segoe UI', 12)
        )

        saldoDisplay = crearLabels(
            self.frames['reportes'],
            0.03, 0.23,
            f'A. SALDO EN CAJA: L.{self.saldo}',
            fg='white',
            bg='gray12',
            font=('Segoe UI', 12, 'bold')
        )

        ventasDisplay = crearLabels(
            self.frames['reportes'],
            0.03, 0.3,
            f'B. VENTAS REALIZADAS EN EL DÍA: {self.ventas}',
            fg='white',
            bg='gray12',
            font=('Segoe UI', 12, 'bold')
        )

        comprasDisplay = crearLabels(
            self.frames['reportes'],
            0.03, 0.37,
            f'C. COMPRAS REALIZADAS EN EL DÍA: {self.compras}',
            fg='white',
            bg='gray12',
            font=('Segoe UI', 12, 'bold')
        )
        
        volVentasDisplay = crearLabels(
            self.frames["reportes"],
            0.03, 0.45,
            f'D. VOLUMEN DE VENTAS: L.{self.volVentas:.2f}',
            fg="white",
            bg="gray12",
            font=("Segoe UI", 12, "bold")
        )

        volComprasDisplay = crearLabels(
            self.frames["reportes"],
            0.03, 0.53,
            f'E. VOLUMEN DE COMPRAS: L.{self.volCompras:.2f}',
            fg="white",
            bg="gray12",
            font=("Segoe UI", 12, "bold")
        )

        maxVentaDisplay = crearLabels(
            self.frames["reportes"],
            0.03, 0.62,
            f'F. VENTA MÁXIMA DEL DÍA: L.{self.ventaMax:.2f}',
            fg="white",
            bg="gray12",
            font=("Segoe UI", 12, "bold")
        )
        

        maxCompraDisplay = crearLabels(
            self.frames["reportes"],
            0.03, 0.70,
            f'G. COMPRA MÁXIMA DEL DÍA: L.{self.compraMax:.2f}',
            fg="white",
            bg="gray12",
            font=("Segoe UI", 12, "bold")
        )

        productoEstrella = crearLabels(
            self.frames["reportes"],
            0.03, 0.78,
            f'H. PRODUCTO ESTRELLA DEL DÍA: {self.productoEstrella}',
            fg="white",
            bg="gray12",
            font=("Segoe UI", 12, "bold")
        )

        #######                #######
        ####### CIERRE DE CAJA #######
        #######                #######

        crearLabels(
            self.frames['cerrar'],
            0.24, 0.20,
            'Depósito final',
            fg='white', 
            bg='gray12', 
            font=('Segoe UI', 20, "bold")
        )

        crearLabels(
            self.frames['cerrar'],
            0.1, 0.27,
            'Realiza el depósito al banco, y termina las actividades del día.',
            fg='white', 
            bg='gray12', 
            font=('Segoe UI', 12)
        )

        self.porciento = self.saldo * 0.60

        porcentaje = crearLabels(
            self.frames['cerrar'],
            0.25, 0.32,
            f'Solo puedes ingresar L.{self.porciento}',
            fg='white', 
            bg='gray12', 
            font=('Segoe UI', 10, 'italic')
        )

        deposito = tk.Entry(
            self.frames['cerrar'], 
            border=4, 
            width=20, 
            font=('Segoe UI', 16)
        )

        deposito.bind('<Return>', cajaCerrada)
        deposito.place(relx=0.2, rely=0.38)

        crearBoton(
            self.frames["cerrar"], 
            0.29, 0.47, 
            "Cerrar Caja",
            font=('Segoe UI', 12),  
            command = cajaCerrada
        )

        #######         ########
        ####### Configs ########
        #######         ########

        crearLabels(
            self.frames['configuraciones'], 
            0.23, 0.08,
            'Panel de Administración', 
            bg='gray12', 
            fg='white',
            font=('Segoe UI', 16)
        )

        crearLabels(
            self.frames['configuraciones'],
            0.2, 0.14,
            'Aquí verás los inicios de sesión realizados', 
            bg='gray12', 
            fg='white', 
            font=('Segoe UI', 12)
        )

        columnasAdmin = ('ID', 'Nombre', 'Fecha')
        self.iniciosDeSesion = ttk.Treeview(self.frames['configuraciones'], columns=columnasAdmin, show='headings', height=25)
        self.iniciosDeSesion.heading('ID', text='ID')
        self.iniciosDeSesion.heading('Nombre', text='Cajero')
        self.iniciosDeSesion.heading('Fecha', text='Fecha')

        self.iniciosDeSesion.column('ID', width=100)
        self.iniciosDeSesion.column('Nombre', width=210)
        self.iniciosDeSesion.column('Fecha', width=210)

        #Inicializamos
        self.frameLogin= crearFrames(
            self.ventana, 
            0, 0, 1, 1, 
            bg='gray20'
        )

        crearLabels(
            self.frameLogin, 
            0.4, 0.3, 
            'Inicio de Sesión', 
            fg='white', 
            bg='gray20', 
            font=('Segoe UI', 18, 'bold')
        )

        crearLabels(
            self.frameLogin, 
            0.33, 0.38, 
            'Bienvenido de nuevo, por favor ingresa tu ID', 
            fg='white', 
            bg='gray20', 
            font=('Segoe UI', 12)
        )

        # Inicializar
        self.idEntry = tk.Entry(self.frameLogin, font=('Segoe UI', 12))
        self.idEntry.place(relx=0.4, rely=0.45)
        self.idVerifi = tk.Button(self.frameLogin, text='Verificar', bg='gray20', fg='white', cursor='hand2',command=verificacionDeId)
        self.idVerifi.place(relx=0.489, rely=0.51)

        # Menús        
        self.boton1 = crearBotonMenu(
        '🛒 Caja/Dashboard', 
        0.30, 
        command=lambda: cambioDeFrames('dashboard')
        )

        self.boton2 = crearBotonMenu(
        '💵 Ventas', 
        0.38, 0.7, 
        anchor='e', 
        command=lambda: cambioDeFrames('ventas')
        )

        self.boton3 = crearBotonMenu(
        '💳 Compras', 
        0.47, 0.7, 
        anchor='e', 
        command=lambda: cambioDeFrames('compras')
        )

        self.boton4 = crearBotonMenu(
        '📃 Reportes', 
        0.56, 0.7, 
        anchor='e', 
        command=lambda: cambioDeFrames('reportes')
        )

        self.boton5 = crearBotonMenu(
        '🔒 Cierre de caja', 
        0.65, 0.7, 
        anchor='e', 
        command=lambda: cambioDeFrames('cerrar')
        )

        def cambioDeFrames(target):
            '''Con esta funcion cambiaremos de secciones (frames) en el programa.'''
            actual = self.frameActivo.get()
            self.frames[actual].place_forget()
            self.frames[target].place(relwidth=1, relx=0.25, relheight=1)
            self.frameActivo.set(target)

        banda.place(relwidth=0.25, relheight=1)



if __name__ == '__main__':
    ventanaApp = tk.Tk()

    app = caja(ventanaApp)

    ventanaApp.mainloop()