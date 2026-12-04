# Tienda la Solución
Este es un sistema de caja registradora para la tienda 'La Solución', hecha en Python con la utilización de SQLite3. ¡No es una tienda real!, ¡por si acaso ja, ja!... por lo menos no en mi zona. Este es parte de un proyecto realizado en la UNITEC.

## Enunciado del problema
El proyecto originalmente propuesto requiere lo siguiente:

![Descripción de Proyecto1](assets/proyecto1.png)

![Descripción de Proyecto2](assets/proyecto2.png)

![Descripción de Proyecto3](assets/proyecto3.png)

Si bien, el proyecto se describe meramente para su uso en la terminal, consideré propio adaptarlo a la tecnología de Python usando Tkinter como el medio para hacer un sistema a medida; además de añadir cosas adicionales que no se describen en el proyecto.

## Tecnologías usadas
+ Python
+ Tkinter
+ SQLite3

## Overview del programa
El sistema está compuesto por las siguientes secciones:
+ Inicio de sesión
+ Barra de estado
+ Dashboard
+ Ventas
+ Compras a distribuidores
+ Reportes
+ Cierre de caja
+ Dashboard de caja cerrada
+ Panel de administración (admin only)

### Inicio de sesión
Verifica las credenciales del usuario contra los registros almacenados en la base de datos SQLite. Si las credenciales son válidas, permite el acceso al sistema principal; de lo contrario, muestra un mensaje de error.

![Login UI](assets/login.png)

### Barra de estado y banda de menú
La **barra de estado** se encuentra en la parte superior al desplazarse por las secciones del programa en todo momento. Esta muestra la hora y el cajero que se encuentra a cargo.

![Status bar UI](assets/barra.png)

La **banda de menú** es el lugar donde está el nombre de la tienda, teniendo un mensaje dinámico para recibir al usuario dependiendo de la información obtenida en el inicio de sesión. Además, es el lugar donde se ubican los botones para acceder a las siguientes secciones.

![Band UI](assets/banda.png)

### Dashboard
Da una vista general de las ganancias realizadas en el día, y da la oportunidad al usuario de ingresar dinero externo a la caja

![Project Dasboard UI](assets/dashboard.png)

### Ventas
Permite al usuario **VENDER** un producto del stock a un cliente; permite agregar múltiples productos y emite una factura al realizar la venta (de haber producto en el stock), añadiendo claro, el efectivo a la caja y muestra la operación realizada en el Dashboard.

![Sell UI](assets/ventas.png)

### Compras
Permite al usuario **COMPRAR** a distribuidores para reabastecer el stock dentro de la caja. Su configuración es similar a la de ventas, sin embargo, si no hay efectivo en la caja, no se realizará la operación.

![Buy UI](assets/compras.png)

### Reportes
Aquí podrás ver todas las operaciones realizadas durante el día y detalles adicionales como el producto estrella del día.

![Reports UI](assets/reportes.png)

### Cierre de caja
Al terminar el día, se llega a esta sección; permite realizar un depósito final (máx. 60% del efectivo en caja), descontándolo del saldo de la caja.  **Prohibe** al usuario realizar más acciones como ventas y compras, dejando solo la posibilidad de acceder a los reportes y el panel de administración (en caso de ser administrador).

![Close button UI](assets/cierre.png)

### Dashboard de caja cerrada
Esta pantalla aparece al cerrar la caja, aparecerá cuando el usuario intente ingresar tanto al dashboard general, realizar ventas o comprar a un distribuidor. Al presionar abrir caja, todas las variables se restablecen con excepción del efectivo que quedó del anterior día.

![Closed dashboard UI](assets/dashboardC.png)

### Panel de administración
Este solo se encuentra disponible para los administradores; permite ver los inicios de sesión realizados (límite de 100 registros), incluyendo el id, nombre y fecha en la que el usuario ingresó al sistema.

![Admin UI](assets/admin.png)

## Afiche técnico
⚠️ El proyecto fue probado en Python 3.14.7, el tipo de variable datetime utilizado en la base de datos está obsoleta. 

❔ No se necesitan paquetes externos para la instalación.

❔ Cuando el programa se ejecuta por primera vez se crea la base de datos con las tablas de usuarios (contiene valores prestablecidos) e inicios de sesión.

## Uso del programa
1. Verifica que tengas Python instalado
2. Clona o descarga los archivos del repositorio
3. Verifica que el ícono y caja.py se encuentren en el mismo repositorio (si quieres que tenga el ícono la ventana)
4. Ejecuta el programa:
```bash
# Verifica que estés en la ubicación del archivo!
python caja.py
```
5. ¡Disfruta y compárteme tu opinión para futuras actualizaciones!


## Nota del desarrollador
Este es el que fue mi primer y más prolongado proyecto de programación, estuve cerca de 2 semanas trabajando en él. En mis tiempos parecía impecable, pero ahora estaré aplicando ciertos parches para dejarlo realmente bien. Además, este proyecto tiene especialmente grabado el nombre de Nelson Zúniga, quien fue mi profesor de Programación I y quien nos dejó este proyecto, ¡Gracias profe!