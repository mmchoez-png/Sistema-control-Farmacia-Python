import re
from datetime import datetime
import os

# Importar las librerías de terceros (asegúrate de tenerlas instaladas con 'pip install numpy pandas scikit-learn')
import numpy as np
import pandas as pd
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics.pairwise import cosine_similarity

def limpiarPantalla():
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")

# limpiamos pantalla al inicio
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

# MODIFICACIÓN: cargar_productos para incluir categoría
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
                        # Nuevo: Cargar categoría. Si no existe, usar "General"
                        categoria = partes[4].split(':')[1].strip() if len(partes) > 4 else "General" 
                        
                        productos[id_producto] = {
                            'nombre': nombre,
                            'precio': precio,
                            'stock': stock,
                            'categoria': categoria 
                        }
                    except (IndexError, ValueError) as e:
                        print(f"Error al cargar producto de línea: '{linea.strip()}' - {e}. Asegúrese que el formato sea correcto (ID, Nombre, Precio, Stock, Categoria).")
                        continue
    return productos

# MODIFICACIÓN: guardar_productos para incluir categoría
def guardar_productos(productos):
    with open(Productos_FILE, 'w', encoding='utf-8') as f:
        for id_producto, datos in productos.items():
            # Asegurarse de que 'categoria' exista, si no, usa un valor predeterminado
            categoria_str = datos.get('categoria', 'General')
            linea = f"ID Producto: {id_producto}, Nombre: {datos['nombre']}, Precio: {datos['precio']:.2f}, Stock: {datos['stock']}, Categoria: {categoria_str}\n"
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

# MODIFICACIÓN: registrar_Productos para pedir categoría
def registrar_Productos():
    print("\n--- Registrar Nuevo Producto ---")
    productos = cargar_productos()
    while True:
        id_producto = input("ID del producto: ").strip()
        if not id_producto or not validar_solo_numeros(id_producto):
            print("ID inválido. Debe contener solo números.")
        elif id_producto in productos:
            print("ID ya existe. Por favor, ingrese un ID diferente.")
        else:
            break
    while True:
        nombre = input("Nombre del producto: ").strip()
        if not nombre:
            print("El nombre del producto no puede estar vacío.")
        else:
            break
    while True:
        try:
            precio = float(input("Precio: "))
            if precio <= 0:
                print("El precio debe ser un número positivo.")
            else:
                break
        except ValueError:
            print("Entrada inválida para precio. Ingrese un número.")
    while True:
        try:
            stock = int(input("Stock: "))
            if stock < 0:
                print("El stock no puede ser negativo.")
            else:
                break
        except ValueError:
            print("Entrada inválida para stock. Ingrese un número entero.")
    while True:
        categoria = input("Categoría (Ej: Analgesico, Vitaminas, Cuidado Personal): ").strip()
        if not categoria:
            print("La categoría no puede estar vacía.")
        # Podrías agregar una validación más robusta si las categorías son predefinidas
        else:
            break
            
    # Agrega el producto al diccionario en memoria
    productos[id_producto] = {
        'nombre': nombre,
        'precio': precio,
        'stock': stock,
        'categoria': categoria
    }
    # Guarda todo el diccionario de productos en el archivo
    guardar_productos(productos)
    print("✅ Producto registrado correctamente.")


def eliminar_Producto():
    print("\n--- Eliminar Producto ---")
    productos = cargar_productos()
    if not productos:
        print("❌ No hay productos registrados.")
        return
    id_producto = input("Ingrese el ID del producto a eliminar: ").strip()
    if id_producto not in productos:
        print("❌ Producto no encontrado.")
        return
    confirm = input(f"¿Está seguro de eliminar el producto '{productos[id_producto]['nombre']}'? (s/n): ").strip().lower()
    if confirm == 's':
        productos.pop(id_producto)
        guardar_productos(productos)
        print("✅ Producto eliminado correctamente.")
    else:
        print("❌ Eliminación cancelada.")

def registrar_Proveedores():
    print("\n--- Registrar Proveedor ---")
    while True:
        nombre = input("Nombre del proveedor: ").strip()
        if not nombre or not validar_solo_letras(nombre):
            print("Nombre inválido. Solo letras y espacios.")
        else:
            break
    contacto = input("Contacto (teléfono o email): ").strip() # Podrías agregar validación de email/teléfono si lo deseas
    fecha_registro = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
    linea = f"Nombre Proveedor: {nombre}, Contacto: {contacto}, Fecha Registro: {fecha_registro}"
    guardar_datos_txt(Proveedores_FILE, linea)
    print("✅ Proveedor registrado.")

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
            # Asegúrate de que todas las partes esperadas existan antes de acceder
            try:
                cliente_encontrado = {
                    'cedula': cedula,
                    'nombre': partes[1].split(':')[1].strip(),
                    'apellido': partes[2].split(':')[1].strip(),
                    'email': partes[3].split(':')[1].strip()
                }
            except IndexError:
                print(f"Error al parsear datos del cliente en línea: {linea.strip()}")
                continue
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
        if not productos:
            print("No hay productos registrados para la venta.")
            break
        # Mostrar productos con su categoría
        for id_prod, prod in productos.items():
            print(f"ID: {id_prod} | {prod['nombre']:20} | Precio: ${prod['precio']:.2f} | Stock: {prod['stock']} | Categoría: {prod.get('categoria', 'N/A')}")

        id_producto = input("\nID producto (o 'fin' para finalizar la venta): ").strip()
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
                
            if productos[id_producto]['stock'] == 0:
                print(f"❌ El producto '{productos[id_producto]['nombre']}' está agotado.")
                continue

            if cantidad > productos[id_producto]['stock']:
                print(f"❌ Stock insuficiente. Disponible: {productos[id_producto]['stock']}")
                continue

            subtotal = cantidad * productos[id_producto]['precio']
            total_sin_iva += subtotal
            
            # El IVA en Ecuador es 12% (0.12)
            total_con_iva = total_sin_iva * 1.12 
            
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
            print("❌ Cantidad inválida. Ingrese un número entero.")

    if not productos_vendidos:
        print("❌ No se agregaron productos a la venta. Venta cancelada.")
        return

    # Guardar la venta en Ventas.txt
    fecha = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
    linea_venta = f"Venta - Cliente: {cedula}, Total: {total_con_iva:.2f}, Fecha: {fecha}, Productos: {[p['nombre'] for p in productos_vendidos]}"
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
    
    # Aquí podríamos mejorar la lectura para mostrar cada factura por separado
    # Por ahora, solo imprime el contenido crudo del archivo
    with open(Facturas_FILE, 'r', encoding='utf-8') as f:
        print(f.read()) # Leer todo el contenido y mostrar

def mostrar_registros_txt(nombre, archivo):
    print(f"\n--- {nombre} Registrados ---")
    lineas = cargar_datos_txt(archivo)
    if not lineas:
        print("Sin registros.")
    for linea in lineas:
        print(linea.strip())

# NUEVA FUNCIÓN: Recomendador de Productos con IA (Scikit-learn)
def recomendar_productos_ia():
    print("\n--- Recomendador de Productos (IA) ---")
    productos = cargar_productos()
    
    if not productos:
        print("❌ No hay productos registrados para hacer recomendaciones. Registre al menos dos productos con la misma categoría para ver recomendaciones.")
        return
        
    print("\nProductos disponibles para referencia:")
    for id_prod, prod in productos.items():
        print(f"ID: {id_prod} | {prod['nombre']:20} | Categoría: {prod.get('categoria', 'N/A')}")
        
    id_referencia = input("\nIngrese el ID del producto que le interesa (o 'cancelar'): ").strip()
    
    if id_referencia.lower() == 'cancelar':
        print("Recomendación cancelada.")
        return
        
    if id_referencia not in productos:
        print("❌ ID de producto no encontrado.")
        return
        
    producto_referencia = productos[id_referencia]
    
    # 1. Preparar los datos para scikit-learn
    # Vamos a usar la categoría como la característica principal para la similitud.
    # Convertimos el diccionario de productos a un DataFrame de Pandas para manejar los datos fácilmente.
    df_productos = pd.DataFrame.from_dict(productos, orient='index')
    df_productos.index.name = 'id'
    df_productos = df_productos.reset_index() # Para que 'id' sea una columna

    # 2. Codificación One-Hot de las categorías
    # Esto convierte las categorías de texto (ej: "Analgesico") en un formato numérico (vectores binarios)
    # que scikit-learn puede entender para calcular similitudes.
    # Ej: Analgesico -> [1, 0, 0], Vitaminas -> [0, 1, 0]
    encoder = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
    # Ajustamos el codificador a todas las categorías únicas y transformamos
    categorias_encoded = encoder.fit_transform(df_productos[['categoria']])
    
    # Convertir las categorías codificadas en un DataFrame para facilitar la unión
    df_categorias_encoded = pd.DataFrame(categorias_encoded, columns=encoder.get_feature_names_out(['categoria']))
    
    # Concatenar las características codificadas con los IDs de producto
    df_productos_features = pd.concat([df_productos[['id']], df_categorias_encoded], axis=1)

    # 3. Calcular la similitud del coseno
    # La similitud del coseno mide qué tan "similares" son dos vectores (en este caso, las categorías codificadas).
    # Valores cercanos a 1 significan muy similares, cercanos a 0 significan diferentes.
    
    # Encontrar las características (el vector codificado) del producto de referencia
    features_referencia = df_productos_features[df_productos_features['id'] == id_referencia].drop('id', axis=1)
    
    # Calcular la similitud entre el producto de referencia y todos los demás productos
    # Usamos todas las características codificadas, excluyendo el ID
    similitudes = cosine_similarity(features_referencia, df_productos_features.drop('id', axis=1))[0]
    
    # 4. Ordenar y seleccionar recomendaciones
    # Agrega las similitudes de vuelta al DataFrame original de productos
    df_productos['similitud'] = similitudes
    
    # Excluye el producto de referencia y ordena por similitud de forma descendente
    # Filtrar solo productos con stock disponible y que no sean el producto de referencia
    df_recomendaciones = df_productos[
        (df_productos['id'] != id_referencia) & 
        (df_productos['stock'] > 0)
    ].sort_values(by='similitud', ascending=False)
    
    print(f"\nRecomendaciones de productos similares a '{producto_referencia['nombre']}' ({producto_referencia['categoria']}):")
    
    recomendaciones_encontradas = False
    # Mostrar solo las recomendaciones con alta similitud (ej. similitud > 0.9, que en OneHotEncoder significa la misma categoría)
    # Y mostrar solo las 3 primeras, para no saturar.
    
    for _, row in df_recomendaciones.head(3).iterrows(): # Mostrar top 3 recomendaciones
        if row['similitud'] > 0.9: # Esto generalmente significa que son de la misma categoría
            print(f"  - {row['nombre']} (ID: {row['id']}) - Categoría: {row['categoria']}")
            recomendaciones_encontradas = True
            
    if not recomendaciones_encontradas:
        print("No se encontraron productos similares en la misma categoría con stock disponible.")
        print("Intente registrar más productos con diferentes categorías o verifique el stock.")
        
    print("-" * 50)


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
        print("10. Mostrar Facturas")
        print("11. Eliminar Producto")
        print("12. Recomendar Productos (IA)") # Nueva opción de IA
        print("13. Salir")
        opcion = input("Seleccione una opción: ").strip()

        if opcion == '1': registrar_Cliente()
        elif opcion == '2': buscar_Cliente()
        elif opcion == '3': registrar_Productos()
        elif opcion == '4': registrar_Proveedores()