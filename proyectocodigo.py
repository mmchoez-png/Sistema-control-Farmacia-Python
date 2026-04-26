import re
from datetime import datetime
import os

def limpiarPantalla():
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")

limpiarPantalla()

Cliente_FILE = 'Cliente.txt'
Productos_FILE = 'Productos.txt'
Proveedores_FILE = 'Proveedores.txt'
Ventas_FILE = 'Ventas.txt'
Facturas_FILE = 'Facturas.txt'  # Nuevo archivo para facturas

def validar_email(email):
    return re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email) is not None

def validar_fecha_dd_mm_aaaa(fecha_str):
    try:
        datetime.strptime(fecha_str, '%d/%m/%Y')
        return True
    except ValueError:
        return False

def validar_solo_letras(texto):
    return re.fullmatch(r'^[a-zA-Z\s]+$', texto) is not None

def validar_solo_numeros(texto):
    return texto.isdigit()

def cargar_productos():
    productos = {}
    if os.path.exists(Productos_FILE) and os.path.getsize(Productos_FILE) > 0:
        with open(Productos_FILE, 'r', encoding='utf-8') as f:
            for linea in f:
                if 'ID Producto:' in linea:
                    try:
                        partes = [x.strip() for x in linea.split(',')]
                        id_producto = partes[0].split(':')[1].strip()
                        nombre = partes[1].split(':')[1].strip()
                        precio = float(partes[2].split(':')[1].strip())
                        stock = int(partes[3].split(':')[1].strip())
                        productos[id_producto] = {
                            'nombre': nombre,
                            'precio': precio,
                            'stock': stock
                        }
                    except (IndexError, ValueError):
                        continue
    return productos

def guardar_productos(productos):
    with open(Productos_FILE, 'w', encoding='utf-8') as f:
        for id_producto, datos in productos.items():
            linea = f"ID Producto: {id_producto}, Nombre: {datos['nombre']}, Precio: {datos['precio']:.2f}, Stock: {datos['stock']}\n"
            f.write(linea)

def cargar_datos_txt(archivo):
    if os.path.exists(archivo) and os.path.getsize(archivo) > 0:
        with open(archivo, 'r', encoding='utf-8') as f:
            return f.readlines()
    return []

def guardar_datos_txt(archivo, linea):
    with open(archivo, 'a', encoding='utf-8') as f:
        f.write(linea + '\n')

def generar_factura(cliente, productos_vendidos, total_sin_iva, total_con_iva):
    fecha = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
    factura = [
        "\n" + "="*50,
        "FACTURA DE VENTA",
        "="*50,
        f"Fecha: {fecha}",
        f"Cliente: {cliente['nombre']} {cliente['apellido']}",
        f"Cédula: {cliente['cedula']}",
        "="*50,
        "PRODUCTOS:",
        "-"*50
    ]
    
    for producto in productos_vendidos:
        factura.append(
            f"{producto['nombre']:20} | "
            f"Cant: {producto['cantidad']:3} | "
            f"P/u: ${producto['precio']:7.2f} | "
            f"Subtotal: ${producto['subtotal']:7.2f}"
        )
    
    factura.extend([
        "-"*50,
        f"TOTAL SIN IVA: ${total_sin_iva:.2f}",
        f"IVA (12%): ${total_sin_iva * 0.12:.2f}",
        f"TOTAL CON IVA: ${total_con_iva:.2f}",
        "="*50,
        "¡GRACIAS POR SU COMPRA!",
        "="*50,
        ""
    ])
    
    # Guardar la factura en archivo
    with open(Facturas_FILE, 'a', encoding='utf-8') as f:
        f.write('\n'.join(factura) + '\n')
    
    return factura

def registrar_Cliente():
    print("\n--- Registrar Nuevo Cliente ---")
    while True:
        cedula = input("Cédula: ")
        if not cedula:
            print("La cédula no puede estar vacía.")
        elif not validar_solo_numeros(cedula):
            print("La cédula debe tener solo números.")
        elif len(cedula) != 10:
            print("La cédula debe tener exactamente 10 dígitos.")
        else:
            break
    while True:
        nombre = input("Nombre: ").strip()
        if not nombre or not validar_solo_letras(nombre):
            print("El nombre debe tener solo letras.")
        else:
            break
    while True:
        apellido = input("Apellido: ").strip()
        if not apellido or not validar_solo_letras(apellido):
            print("El apellido debe tener solo letras.")
        else:
            break
    while True:
        email = input("Email: ").strip()
        if validar_email(email):
            break
        else:
            print("Email inválido.")
    while True:
        fecha_nac = input("Fecha nacimiento (DD/MM/AAAA): ").strip()
        if validar_fecha_dd_mm_aaaa(fecha_nac):
            break
        else:
            print("Formato incorrecto.")
    fecha_registro = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
    linea = f"Cédula: {cedula}, Nombre: {nombre}, Apellido: {apellido}, Email: {email}, Fecha Nac: {fecha_nac}, Registro: {fecha_registro}"
    guardar_datos_txt(Cliente_FILE, linea)
    print("Cliente registrado.")

def buscar_Cliente():
    cedula = input("Ingrese cédula a buscar: ").strip()
    if not validar_solo_numeros(cedula) or len(cedula) != 10:
        print("❌ Cédula inválida. Debe tener exactamente 10 dígitos.")
        return
    lineas = cargar_datos_txt(Cliente_FILE)
    encontrado = False
    for linea in lineas:
        if f"Cédula: {cedula}" in linea:
            print("Cliente encontrado:", linea.strip())
            encontrado = True
            break
    if not encontrado:
        print("Cliente no encontrado.")

def registrar_Productos():
    print("\n--- Registrar Nuevo Producto ---")
    productos = cargar_productos()
    while True:
        id_Productos = input("ID del producto: ").strip()
        if not id_Productos or not validar_solo_numeros(id_Productos):
            print("ID inválido.")
        elif id_Productos in productos:
            print("ID ya existe.")
        else:
            break
    nombre = input("Nombre del producto: ").strip()
    precio = float(input("Precio: "))
    stock = int(input("Stock: "))
    linea = f"\nID Producto: {id_Productos}, \nNombre: {nombre}, \nPrecio: {precio:.2f}, \nStock: {stock}"
    guardar_datos_txt(Productos_FILE, linea)
    print("Producto registrado.")

def eliminar_Producto():
    print("\n--- Eliminar Producto ---")
    productos = cargar_productos()
    if not productos:
        print("❌ No hay productos registrados.")
        return
    id_Productos = input("Ingrese el ID del producto a eliminar: ").strip()
    if id_Productos not in productos:
        print("❌ Producto no encontrado.")
        return
    confirm = input(f"¿Está seguro de eliminar el producto '{productos[id_Productos]['nombre']}'? (s/n): ").strip().lower()
    if confirm == 's':
        productos.pop(id_Productos)
        guardar_productos(productos)
        print("✅ Producto eliminado correctamente.")
    else:
        print("❌ Eliminación cancelada.")

def registrar_Proveedores():
    print("\n--- Registrar Proveedor ---")
    while True:
        nombre = input("Nombre del proveedor: ").strip()
        if not nombre or not validar_solo_letras(nombre):
            print("Nombre inválido.")
        else:
            break
    contacto = input("Contacto (teléfono o email): ").strip()
    fecha_registro = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
    linea = f"Nombre Proveedor: {nombre}, Contacto: {contacto}, Fecha Registro: {fecha_registro}"
    guardar_datos_txt(Proveedores_FILE, linea)
    print("Proveedor registrado.")

def realizar_Ventas():
    print("\n--- Realizar Venta ---")
    cedula = input("Cédula del cliente: ").strip()
    if not validar_solo_numeros(cedula) or len(cedula) != 10:
        print("❌ Cédula inválida. Debe tener exactamente 10 dígitos.")
        return
    
    # Buscar cliente
    lineas_cliente = cargar_datos_txt(Cliente_FILE)
    cliente_encontrado = None
    for linea in lineas_cliente:
        if f"Cédula: {cedula}" in linea:
            partes = [x.strip() for x in linea.split(',')]
            cliente_encontrado = {
                'cedula': cedula,
                'nombre': partes[1].split(':')[1].strip(),
                'apellido': partes[2].split(':')[1].strip(),
                'email': partes[3].split(':')[1].strip()
            }
            break
    
    if not cliente_encontrado:
        print("❌ Cliente no encontrado. Registre al cliente primero.")
        return
    
    productos = cargar_productos()
    productos_vendidos = []
    total_sin_iva = 0.0
    total_con_iva = 0.0
    
    while True:
        print("\nProductos disponibles:")
        for id_prod, prod in productos.items():
            print(f"ID: {id_prod} | {prod['nombre']:20} | Precio: ${prod['precio']:.2f} | Stock: {prod['stock']}")
        
        id_producto = input("\nID producto (o 'fin' finalizar): ").strip()
        if id_producto.lower() == 'fin':
            break
            
        if id_producto not in productos:
            print("❌ Producto no existe.")
            continue
            
        try:
            cantidad = int(input("Cantidad: "))
            if cantidad <= 0:
                print("❌ La cantidad debe ser mayor a cero.")
                continue
                
            if cantidad > productos[id_producto]['stock']:
                print(f"❌ Stock insuficiente. Disponible: {productos[id_producto]['stock']}")
                continue
                
            subtotal = cantidad * productos[id_producto]['precio']
            total_sin_iva += subtotal
            total_con_iva += subtotal * 1.12
            
            productos_vendidos.append({
                'id': id_producto,
                'nombre': productos[id_producto]['nombre'],
                'precio': productos[id_producto]['precio'],
                'cantidad': cantidad,
                'subtotal': subtotal
            })
            
            productos[id_producto]['stock'] -= cantidad
            print(f"✅ Añadido: {productos[id_producto]['nombre']} x {cantidad}")
            
        except ValueError:
            print("❌ Cantidad inválida.")
    
    if not productos_vendidos:
        print("❌ No se agregaron productos. Venta cancelada.")
        return
    
    # Guardar la venta en Ventas.txt
    fecha = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
    linea_venta = f"Venta - Cliente: {cedula}, Total: {total_con_iva:.2f}, Fecha: {fecha}"
    guardar_datos_txt(Ventas_FILE, linea_venta)
    
    # Actualizar stock de productos
    guardar_productos(productos)
    
    # Generar factura
    factura = generar_factura(cliente_encontrado, productos_vendidos, total_sin_iva, total_con_iva)
    
    print("\n" + "="*50)
    print("¡VENTA REGISTRADA CORRECTAMENTE!")
    print(f"Total de la venta: ${total_con_iva:.2f}")
    print(f"Factura guardada en {Facturas_FILE}")
    print("="*50 + "\n")

def mostrar_facturas():
    print("\n--- Facturas Registradas ---")
    if not os.path.exists(Facturas_FILE) or os.path.getsize(Facturas_FILE) == 0:
        print("No hay facturas registradas.")
        return
    
    with open(Facturas_FILE, 'r', encoding='utf-8') as f:
        for linea in f:
            print(linea.strip())

def mostrar_registros_txt(nombre, archivo):
    print(f"\n--- {nombre} Registrados ---")
    lineas = cargar_datos_txt(archivo)
    if not lineas:
        print("Sin registros.")
    for linea in lineas:
        print(linea.strip())

def main():
    while True:
        print("\n" + "="*40)
        print("SISTEMA DE GESTIÓN DE FARMACIA (TXT)")
        print("="*40)
        print("1. Registrar Cliente")
        print("2. Buscar Cliente")
        print("3. Registrar Productos")
        print("4. Registrar Proveedores")
        print("5. Realizar Ventas")
        print("6. Mostrar Clientes")
        print("7. Mostrar Productos")
        print("8. Mostrar Proveedores")
        print("9. Mostrar Ventas")
        print("10. Mostrar Facturas")  # Nueva opción
        print("11. Eliminar Producto")
        print("12. Salir")
        opcion = input("Seleccione una opción: ").strip()
        
        if opcion == '1': registrar_Cliente()
        elif opcion == '2': buscar_Cliente()
        elif opcion == '3': registrar_Productos()
        elif opcion == '4': registrar_Proveedores()
        elif opcion == '5': realizar_Ventas()
        elif opcion == '6': mostrar_registros_txt("Clientes", Cliente_FILE)
        elif opcion == '7': mostrar_registros_txt("Productos", Productos_FILE)
        elif opcion == '8': mostrar_registros_txt("Proveedores", Proveedores_FILE)
        elif opcion == '9': mostrar_registros_txt("Ventas", Ventas_FILE)
        elif opcion == '10': mostrar_facturas()  # Nueva opción
        elif opcion == '11': eliminar_Producto()
        elif opcion == '12':
            print("Gracias por usar el sistema. ¡Hasta luego!")
            break
        else:
            print("Opción inválida.")

if __name__ == "__main__":
    main()