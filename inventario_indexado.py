import os
from datetime import datetime

ARCHIVO = "componentes.dat"
TAM_REGISTRO = 120  # tamaño estimado por línea (en bytes)
indice_categoria = {}  # diccionario {categoria: [posiciones en bytes]}


def inicializar_archivo():
    """Crea el archivo si no existe."""
    if not os.path.exists(ARCHIVO):
        with open(ARCHIVO, "w", encoding="utf-8") as f:
            pass


def formatear_registro(id_, nombre, fabricante, categoria, cantidad, proveedor, ultima_entrada):
    """Devuelve una línea formateada con longitud fija."""
    return f"{id_:03d}|{nombre:<20}|{fabricante:<20}|{categoria:<15}|{cantidad:04d}|{proveedor:<20}|{ultima_entrada}\n"


def contar_registros():
    """Cuenta la cantidad total de registros."""
    if not os.path.exists(ARCHIVO):
        return 0
    with open(ARCHIVO, "r", encoding="utf-8") as f:
        return sum(1 for _ in f)


def agregar_componente():
    """Permite ingresar un nuevo componente."""
    nombre = input("Nombre del componente: ")
    fabricante = input("Fabricante: ")
    categoria = input("Categoría: ")
    cantidad = int(input("Cantidad en stock: "))
    proveedor = input("Proveedor o fuente: ")
    fecha_actual = datetime.now().strftime("%Y-%m-%d")

    nuevo_id = contar_registros() + 1
    registro = formatear_registro(nuevo_id, nombre, fabricante, categoria, cantidad, proveedor, fecha_actual)

    with open(ARCHIVO, "a", encoding="utf-8") as f:
        pos = f.tell()  # posición inicial del registro
        f.write(registro)

    print(f"\n✅ Componente '{nombre}' agregado correctamente con ID {nuevo_id}.\n")

    # actualizar índice en memoria
    agregar_a_indice(categoria.strip(), pos)


def mostrar_detalle(linea):
    """Muestra los datos de un componente formateados."""
    datos = linea.strip().split("|")
    if len(datos) < 7:
        return
    print(f"ID: {datos[0]} | Nombre: {datos[1].strip()} | Fabricante: {datos[2].strip()} | "
          f"Categoría: {datos[3].strip()} | Cantidad: {datos[4]} | "
          f"Proveedor: {datos[5].strip()} | Última entrada: {datos[6]}")


def lectura_secuencial():
    """Muestra todo el contenido del archivo."""
    if os.path.getsize(ARCHIVO) == 0:
        print("⚠️ No hay componentes registrados.")
        return

    print("\n📋 CONTENIDO COMPLETO DEL ARCHIVO:")
    print("-" * 100)
    with open(ARCHIVO, "r", encoding="utf-8") as f:
        for linea in f:
            mostrar_detalle(linea)
    print("-" * 100)


def busqueda_por_acceso_directo():
    """Busca un componente por ID usando seek()."""
    if os.path.getsize(ARCHIVO) == 0:
        print("⚠️ No hay componentes registrados.")
        return

    try:
        id_buscar = int(input("Ingrese el ID del componente a buscar: "))
    except ValueError:
        print("❌ ID inválido.")
        return

    with open(ARCHIVO, "r", encoding="utf-8") as f:
        posicion = (id_buscar - 1) * TAM_REGISTRO
        f.seek(posicion)
        linea = f.readline()
        if not linea.strip():
            print(f"❌ No existe un componente con ID {id_buscar}.")
            return
        print("\n🔍 Resultado de la búsqueda:")
        print("-" * 100)
        mostrar_detalle(linea)
        print("-" * 100)


# ================================================================
# 🔹 NUEVA FUNCIÓN: ÍNDICE BASADO EN CATEGORÍA
# ================================================================

def construir_indice():
    """Construye un índice basado en la categoría de cada componente."""
    global indice_categoria
    indice_categoria = {}

    with open(ARCHIVO, "r", encoding="utf-8") as f:
        pos = 0
        for linea in f:
            datos = linea.strip().split("|")
            if len(datos) < 7:
                continue
            categoria = datos[3].strip()
            if categoria not in indice_categoria:
                indice_categoria[categoria] = []
            indice_categoria[categoria].append(pos)
            pos = f.tell()  # siguiente posición en bytes


def agregar_a_indice(categoria, posicion):
    """Agrega un nuevo registro al índice actual."""
    if categoria not in indice_categoria:
        indice_categoria[categoria] = []
    indice_categoria[categoria].append(posicion)


def buscar_por_categoria():
    """Permite buscar y listar todos los componentes de una categoría usando el índice."""
    if not indice_categoria:
        print("⚠️ El índice está vacío. Se reconstruirá automáticamente...")
        construir_indice()

    categoria = input("Ingrese la categoría a buscar: ").strip()
    if categoria not in indice_categoria:
        print(f"❌ No hay componentes registrados en la categoría '{categoria}'.")
        return

    print(f"\n📦 Componentes en la categoría '{categoria}':")
    print("-" * 100)
    with open(ARCHIVO, "r", encoding="utf-8") as f:
        for pos in indice_categoria[categoria]:
            f.seek(pos)
            linea = f.readline()
            mostrar_detalle(linea)
    print("-" * 100)


# ================================================================
# 🔹 MENÚ PRINCIPAL
# ================================================================

def menu():
    """Menú del sistema."""
    inicializar_archivo()
    if os.path.getsize(ARCHIVO) > 0:
        construir_indice()

    while True:
        print("""
========= SISTEMA DE INVENTARIO ELECTRÓNICO =========
1. Ingresar nuevo componente
2. Lectura secuencial (mostrar todos)
3. Búsqueda por acceso directo (ID)
4. Búsqueda por categoría (índice)
5. Salir
=====================================================
        """)
        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            agregar_componente()
        elif opcion == "2":
            lectura_secuencial()
        elif opcion == "3":
            busqueda_por_acceso_directo()
        elif opcion == "4":
            buscar_por_categoria()
        elif opcion == "5":
            print("👋 Saliendo del sistema...")
            break
        else:
            print("❌ Opción inválida. Intente nuevamente.\n")


if __name__ == "__main__":
    menu()
