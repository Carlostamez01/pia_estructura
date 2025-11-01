import sqlite3
import datetime
import os
import csv
import json


RESERVA_SYS_DB = "reserva_sys.db"


def limpiar_pantalla() -> None:
    """Limpia la pantalla de la consola."""
    os.system('cls' if os.name == 'nt' else 'clear')

def mostrar_menu() -> None:
    """Muestra el menú principal de opciones al usuario."""
    print("*" * 51)
    print("**   SISTEMA DE RESERVA DE SALAS DE REUNIONES    **")
    print("*" * 51)
    print("\n-- MENÚ PRINCIPAL --")
    print("1. Registrar una Reservación")
    print("2. Editar el nombre del evento de una reservación")
    print("3. Consultar las reservaciones para una fecha")
    print("4. Registrar un nuevo cliente")
    print("5. Registrar una nueva sala")
    print("6. Salir")
    print("-" * 51)


def inicializar_db() -> None:
    """
    Crea el archivo de la base de datos y las tablas necesarias
    si es que no existen.
    """
    try: 
        with sqlite3.connect(RESERVA_SYS_DB) as conexion:
            cursor = conexion.cursor()
            cursor.executescript("""
                CREATE TABLE IF NOT EXISTS Clientes(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    apellidos TEXT NOT NULL
                );
                
                CREATE TABLE IF NOT EXISTS Salas(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL UNIQUE,
                    cupo INTEGER NOT NULL               
                );

                CREATE TABLE IF NOT EXISTS Reservaciones(
                    folio INTEGER PRIMARY KEY AUTOINCREMENT,
                    cliente_id INTEGER NOT NULL,
                    sala_id INTEGER NOT NULL,
                    fecha TEXT NOT NULL,
                    turno TEXT NOT NULL,
                    evento TEXT NOT NULL,
                    FOREIGN KEY (cliente_id) REFERENCES Clientes(id),
                    FOREIGN KEY (sala_id) REFERENCES Salas(id)
                );                 
            """)
            print("¡Base de datos iniciada con éxito!")
            conexion.commit()
    except sqlite3.Error as error_bd:
        print(f"Error al iniciar la base de datos: {error_bd}")


def agregar_cliente_db(nombre: str, apellidos: str) -> int:
    """
    Agrega un nuevo cliente a la base de datos.
    Retorna el ID del nuevo cliente registrado o None si falla.
    """
    try:
        with sqlite3.connect(RESERVA_SYS_DB) as conexion:
            cursor = conexion.cursor()
            cursor.execute("INSERT INTO Clientes (nombre, apellidos) VALUES (?, ?)", (nombre, apellidos))
            nuevo_id = cursor.lastrowid
            conexion.commit()
            return nuevo_id
    except sqlite3.Error as error_bd:
        print(f"Error al agregar cliente: {error_bd}")
        return None
    

def obtener_clientes_db() -> list:
    """
    Obtiene todos los clientes de la base de datos, ordenados por apellidos y nombre.
    Retorna una lista de tuplas [(id, nombre, apellidos), ...] o una lista vacía si falla.
    """
    try:
        with sqlite3.connect(RESERVA_SYS_DB) as conexion:
            cursor = conexion.cursor()
            cursor.execute("SELECT id, nombre, apellidos FROM Clientes ORDER BY apellidos, nombre")
            clientes = cursor.fetchall()
            return clientes
    except sqlite3.Error as error_bd:
        print(f"Error al obtener clientes: {error_bd}")
        return []
    

def agregar_sala_db(nombre: str, cupo: int) -> int:
    """
    Agrega una nueva sala a la base de datos.
    Retorna el ID de la nueva sala registrada o None si falla.
    """
    try:
        with sqlite3.connect(RESERVA_SYS_DB) as conexion:
            cursor = conexion.cursor()
            cursor.execute("INSERT INTO Salas (nombre, cupo) VALUES (?, ?)", (nombre, cupo))
            nuevo_id = cursor.lastrowid
            conexion.commit()
            return nuevo_id
    except sqlite3.Error as error_bd:
        print(f"Error al agregar sala: {error_bd}")
        return None
    

def obtener_salas_db() -> list:
    """
    Obtiene todas las salas de la base de datos, ordenadas por id.
    Retorna una lista de tuplas [(id, nombre, cupo), ...] o una lista vacía si falla.
    """
    try:
        with sqlite3.connect(RESERVA_SYS_DB) as conexion:
            cursor = conexion.cursor()
            cursor.execute("SELECT id, nombre, cupo FROM Salas ORDER BY id")
            salas = cursor.fetchall()
            return salas
    except sqlite3.Error as error_bd:
        print(f"Error al obtener salas: {error_bd}")
        return []
    

def agregar_reservacion_db(cliente_id: int, sala_id: int, fecha: datetime.date, turno: str, evento: str) -> int:
    """
    Agrega una nueva reservación a la base de datos.
    Retorna el folio de la nueva reservación o None si falla.
    """
    try:
        with sqlite3.connect(RESERVA_SYS_DB) as conexion:
            cursor = conexion.cursor()
            fecha_texto = fecha.isoformat()
            cursor.execute(
                "INSERT INTO Reservaciones (cliente_id, sala_id, fecha, turno, evento) VALUES (?, ?, ?, ?, ?)",
                (cliente_id, sala_id, fecha_texto, turno, evento)
            )
            nuevo_folio = cursor.lastrowid
            conexion.commit()
            return nuevo_folio
    except sqlite3.Error as error_bd:
        print(f"Error al agregar reservacion: {error_bd}")
        return None
    

def obtener_reservaciones_por_fecha_db(fecha: datetime.date) -> list:
    """
    Obtiene todas las reservaciones para una fecha específica.
    Retorna una lista de diccionarios [{}, {}, ...] o una lista vacía si falla.
    """
    try:
        with sqlite3.connect(RESERVA_SYS_DB) as conexion:
            conexion.row_factory = sqlite3.Row
            cursor = conexion.cursor()
            fecha_texto = fecha.isoformat()
            cursor.execute("SELECT * FROM Reservaciones WHERE fecha = ?", (fecha_texto,))
            reservaciones_encontradas = [dict(fila) for fila in cursor.fetchall()]
            return reservaciones_encontradas
    except sqlite3.Error as error_bd:
        print(f"Error al obtener reservación: {error_bd}")
        return []


def actualizar_evento_db(folio: int, nuevo_evento: str) -> bool:
    """
    Actualiza el nombre del evento de una reservación específica por su folio.
    Retorna True si la actualización fue exitosa, False en caso contrario.
    """
    try:
        with sqlite3.connect(RESERVA_SYS_DB) as conexion:
            cursor = conexion.cursor()
            cursor.execute("UPDATE Reservaciones SET evento = ? WHERE folio = ?", (nuevo_evento, folio))
            completado = cursor.rowcount > 0
            conexion.commit()
            return completado
    except sqlite3.Error as error_bd:
        print(f"Error al actualizar el evento: {error_bd}")
        return False


def obtener_reservaciones_por_rango_db(fecha_inicio: datetime.date, fecha_fin: datetime.date) -> list:
    """
    Obtiene todas las reservaciones dentro de un rango de fechas.
    Retorna una lista de diccionarios [{}, {}, ...] o una lista vacía si falla.
    """
    try:
        with sqlite3.connect(RESERVA_SYS_DB) as conexion:
            conexion.row_factory = sqlite3.Row
            cursor = conexion.cursor()
            fecha_inicio_texto = fecha_inicio.isoformat()
            fecha_fin_texto = fecha_fin.isoformat()
            cursor.execute("SELECT * FROM Reservaciones WHERE fecha BETWEEN ? AND ?", (fecha_inicio_texto, fecha_fin_texto))
            reservaciones_en_rango = [dict(fila) for fila in cursor.fetchall()]
            return reservaciones_en_rango
    except sqlite3.Error as error_bd:
        print(f"Error al obtener reservaciones por rango: {error_bd}")
        return []


def obtener_horarios_disponibles_db(fecha: datetime.date) -> list:
    """
    Calcula los horarios (sala y turno) disponibles para una fecha específica.
    Compara todas las combinaciones posibles contra las reservaciones existentes en la BD.
    Retorna una lista de diccionarios con las opciones disponibles [{}, {}, ...] o una lista vacía si falla.
    """
    try:
        reservaciones_en_fecha = obtener_reservaciones_por_fecha_db(fecha)
        horarios_ocupados = {(reservacion['sala_id'], reservacion['turno']) for reservacion in reservaciones_en_fecha}

        todas_las_salas = obtener_salas_db()
        todos_los_turnos = ["MATUTINO", "VESPERTINO", "NOCTURNO"]

        opciones = []
        opcion_num = 1
        for sala in todas_las_salas:
            sala_id = sala[0]
            sala_nombre = sala[1]
            sala_cupo = sala[2]
            for turno in todos_los_turnos:
                if (sala_id, turno) not in horarios_ocupados:
                    opciones.append({
                        'num': opcion_num,
                        'id_sala': sala_id,
                        'nombre_sala': sala_nombre,
                        'cupo': sala_cupo,
                        'turno': turno
                    })
                    opcion_num += 1
        return opciones
    except sqlite3.Error as error_bd:
        print(f"Error al calcular horarios disponibles: {error_bd}")
        return []


def hay_reservaciones_db() -> bool:
    """Verifica si existe al menos una reservación en la base de datos."""
    try:
        with sqlite3.connect(RESERVA_SYS_DB) as conexion:
            cursor = conexion.cursor()
            cursor.execute("SELECT 1 FROM Reservaciones LIMIT 1")
            existe = cursor.fetchone() is not None
            return existe
    except sqlite3.Error as error_bd:
        print(f"Error al verificar existencia de reservaciones: {error_bd}")
        return False


def registrar_cliente() -> None:
    """
    Pide al usuario el nombre y apellidos, los valida y llama a la función
    de base de datos para registrar al nuevo cliente.
    """
    limpiar_pantalla()
    print("*"*28)
    print("REGISTRO DE UN NUEVO CLIENTE")
    print("*"*28)

    while True:
        nombre = input("Nombre del cliente: ")
        if nombre.strip():
            break
        else:
            print("El nombre no puede estar vacío.")

    while True:
        apellidos = input("Apellidos del cliente: ")
        if apellidos.strip():
            break
        else:
            print("Los apellidos no pueden estar vacíos.")

    print("\nRegistrando nuevo cliente...")
    nuevo_id = agregar_cliente_db(nombre, apellidos)
    
    if nuevo_id is not None:
        input(f"\n¡El cliente '{nombre} {apellidos}' ha sido registrado con éxito!\nSu ID único asignado es: {nuevo_id}\n\n   -->ENTER para continuar.")
    else:
        input("\nERROR: No se pudo completar el registro del cliente.\n\n   -->ENTER para continuar.")


def registrar_sala() -> None:
    """
    Pide al usuario el nombre y cupo de una sala, los valida y llama a
    la función de base de datos para registrar la nueva sala.
    """
    limpiar_pantalla()
    print("*"*28)
    print("    REGISTRO DE LA SALA")
    print("*"*28)

    while True:
        nombre = input("Ingrese el nombre de la sala: ")
        if nombre.strip():
            break
        else:
            print("El nombre de la sala no puede estar vacío. Por favor, inténtelo de nuevo.")

    while True:
        try:
            cupo = int(input("Ingrese el cupo de la sala: "))
            if cupo > 0:
                break
            else:
                print("La sala debe tener un cupo mayor a 0")
        except ValueError:
            print("Error: Ingrese únicamente números para el cupo.")
    
    print("\nRegistrando nueva sala...")
    nuevo_id = agregar_sala_db(nombre, cupo)

    if nuevo_id is not None:
        input(f"\n¡Sala '{nombre}' registrada exitosamente!\nEl ID asignado a su sala es: {nuevo_id}.\n\n   -->ENTER para continuar.")
    else:
        input("\nERROR: No se pudo completar el registro de la sala.\n\n   -->ENTER para continuar.")


def consultar_reservaciones() -> None:
    """
    Pide una fecha al usuario o si no usa la actual, consulta la BD y muestra
    un reporte tabular con las reservaciones encontradas.
    """
    limpiar_pantalla()
    print("*"*46)
    print("**        CONSULTA DE RESERVACIONES         **")
    print("*"*46)

    if not hay_reservaciones_db():
        input("\nERROR: No hay reservaciones registradas en el sistema.\n\n    -->ENTER para continuar...")
        return

    while True:
        fecha_str = input("Ingrese la fecha a consultar (mm-dd-aaaa) o presione Enter para usar la fecha de hoy: ")

        if not fecha_str:
            fecha_consulta = datetime.date.today()
            print(f"Usando fecha actual: {fecha_consulta.strftime('%m-%d-%Y')}")
            break

        try:
            fecha_consulta = datetime.datetime.strptime(fecha_str, "%m-%d-%Y").date()
            break
        except ValueError:
            print("ERROR: Formato de fecha incorrecto. Por favor, use el formato (mm-dd-aaaa) o presione Enter.")

    reservaciones_encontradas = obtener_reservaciones_por_fecha_db(fecha_consulta)

    limpiar_pantalla()
    print("*"*95)
    print(f"**                      REPORTE DE RESERVACIONES PARA EL DÍA {fecha_consulta.strftime('%m-%d-%Y')}                      **")
    print("*"*95)

    if not reservaciones_encontradas:
        print("\n         No se encontraron reservaciones para la fecha proporcionada.         ")
    else:
        clientes_dict = {cliente[0]: {'nombre': cliente[1], 'apellidos': cliente[2]} for cliente in obtener_clientes_db()}
        salas_dict = {sala[0]: {'nombre': sala[1], 'cupo': sala[2]} for sala in obtener_salas_db()}
        
        print(f"\n{'SALA':<20} | {'CLIENTE':<25} | {'EVENTO':<30} | {'TURNO'}")
        print("-" * 90)
        for reservacion in reservaciones_encontradas:
            nombre_sala = salas_dict[reservacion['sala_id']]['nombre']
            cliente_info = clientes_dict[reservacion['cliente_id']]
            nombre_cliente = f"{cliente_info['nombre']} {cliente_info['apellidos']}"
            
            print(f"{nombre_sala:<20} | {nombre_cliente:<25} | {reservacion['evento']:<30} | {reservacion['turno']}")

    print("\n")
    print("*"*95)
    print("**                                  FIN DEL REPORTE                                          **")
    print("*"*95)

    if reservaciones_encontradas:
        while True:
            print("\n¿Desea exportar el reporte?")
            print("1. Exportar a CSV")
            print("2. Exportar a JSON")
            print("3. Exportar a Excel")
            print("4. No exportar (Volver al menú)")
            
            opcion_exportar = input("Seleccione una opción: ")

            if opcion_exportar == "1":
                try:
                    with open("reporte_reservaciones.csv", "w", newline="", encoding="utf-8") as archivo_csv:
                        escritor_csv = csv.writer(archivo_csv)
                        escritor_csv.writerow(["SALA", "CLIENTE", "EVENTO", "TURNO"])
                        for reservacion in reservaciones_encontradas:
                            nombre_sala = salas_dict[reservacion['sala_id']]['nombre']
                            cliente_info = clientes_dict[reservacion['cliente_id']]
                            nombre_cliente = f"{cliente_info['nombre']} {cliente_info['apellidos']}"
                            escritor_csv.writerow([nombre_sala, nombre_cliente, reservacion['evento'], reservacion['turno']])
                    print("\n-> Reporte exportado exitosamente al archivo 'reporte_reservaciones'.csv")
                    break 
                except Exception as e:
                    print(f"\nError al exportar a CSV: {e}")
            
            elif opcion_exportar == "2":
                try:
                    datos_para_json = []
                    for reservacion in reservaciones_encontradas:
                        res_export = dict(reservacion)
                        res_export['nombre_sala'] = salas_dict[reservacion['sala_id']]['nombre']
                        res_export['nombre_cliente'] = f"{clientes_dict[reservacion['cliente_id']]['nombre']} {clientes_dict[reservacion['cliente_id']]['apellidos']}"
                        datos_para_json.append(res_export)

                    with open("reporte_reservaciones.json", "w", encoding="utf-8") as archivo_json:
                        json.dump(datos_para_json, archivo_json, ensure_ascii=False, indent=4)
                    print("\n-> Reporte exportado exitosamente a reporte_reservaciones.json")
                    break
                except Exception as e:
                    print(f"\nError al exportar a JSON: {e}")

            elif opcion_exportar == "3":
                try:
                    from openpyxl import Workbook
                    from openpyxl.styles import Font, Alignment, Border, Side

                    libro = Workbook()
                    hoja = libro.active
                    hoja.title = f"Reservas {fecha_consulta.strftime('%m-%d-%Y')}"
                    
                    hoja.merge_cells('A1:D1')
                    titulo_celda = hoja['A1']
                    titulo_celda.value = f"REPORTE DE RESERVACIONES PARA EL DÍA {fecha_consulta.strftime('%m-%d-%Y')}"
                    titulo_celda.font = Font(bold=True, size=14)
                    titulo_celda.alignment = Alignment(horizontal="center")
                    hoja.row_dimensions[1].height = 20

                    encabezados = ["SALA", "CLIENTE", "EVENTO", "TURNO"]
                    for col_num, encabezado in enumerate(encabezados, 1):
                        celda = hoja.cell(row=2, column=col_num, value=encabezado)
                        celda.font = Font(bold=True)
                        celda.alignment = Alignment(horizontal="center")
                        celda.border = Border(bottom=Side(style="thick"))

                    fila_actual = 3
                    for reservacion in reservaciones_encontradas:
                        nombre_sala = salas_dict[reservacion['sala_id']]['nombre']
                        cliente_info = clientes_dict[reservacion['cliente_id']]
                        nombre_cliente = f"{cliente_info['nombre']} {cliente_info['apellidos']}"
                        
                        hoja.cell(row=fila_actual, column=1, value=nombre_sala).alignment = Alignment(horizontal="center")
                        hoja.cell(row=fila_actual, column=2, value=nombre_cliente).alignment = Alignment(horizontal="center")
                        hoja.cell(row=fila_actual, column=3, value=reservacion['evento']).alignment = Alignment(horizontal="center")
                        hoja.cell(row=fila_actual, column=4, value=reservacion['turno']).alignment = Alignment(horizontal="center")
                        fila_actual += 1

                    for col in hoja.columns:
                        max_length = 0
                        column_letter = col[1].column_letter

                        for cell in col:
                            try:
                                if len(str(cell.value)) > max_length:
                                    max_length = len(str(cell.value))
                            except:
                                pass
                        adjusted_width = (max_length + 2)
                        hoja.column_dimensions[column_letter].width = adjusted_width

                    libro.save("reporte_reservaciones.xlsx")
                    print("\n-> Reporte exportado exitosamente a reporte_reservaciones.xlsx")
                    break
                except ImportError:
                     print("\nError: Para exportar a Excel. Es necesario instalar la librería openpyxl.")
                     print("Ejecute: pip install openpyxl")
                except Exception as e:
                    print(f"\nError al exportar a Excel: {e}")

            elif opcion_exportar == "4":
                print("\nNo se exportará el reporte.")
                break
            
            else:
                print("Opción no válida. Por favor, intente de nuevo.")

    input("\n\n                   -->ENTER para continuar...")


def editar_nombre_evento() -> None:
    """
    Permite al usuario modificar el nombre de un evento existente,
    buscándolo en un rango de fechas y actualizándolo en la base de datos.
    """
    limpiar_pantalla()
    print("*"*61)
    print("**           EDICIÓN DE EVENTO DE RESERVACIÓN              **")
    print("*"*61)

    if not hay_reservaciones_db():
        input("\nERROR: No hay reservaciones registradas para editar.\n\n    -->ENTER para continuar...")
        return

    while True:
        try:
            fecha_inicio_str = input("Ingrese la fecha de inicio del rango usando el siguiente formato: (mm-dd-aaaa): ")
            fecha_inicio = datetime.datetime.strptime(fecha_inicio_str, "%m-%d-%Y").date()
            break
        except ValueError:
            print("ERROR. Formato de fecha incorrecto. Escríbalo como el siguiente ejemplo: mm-dd-aaaa.")

    while True:
        try:
            fecha_fin_str = input("Ingrese la fecha de fin del rango (mm-dd-aaaa): ")
            fecha_fin = datetime.datetime.strptime(fecha_fin_str, "%m-%d-%Y").date()
            if fecha_fin >= fecha_inicio:
                break
            else:
                print("La fecha de fin no puede ser anterior a la fecha de inicio.")
        except ValueError:
            print("ERROR. Formato de fecha incorrecto. Escríbalo como el siguiente ejemplo: mm-dd-aaaa.")

    reservaciones_en_rango = obtener_reservaciones_por_rango_db(fecha_inicio, fecha_fin)

    if not reservaciones_en_rango:
        input("\nNo se encontraron reservaciones en el rango de fechas especificado.\n\n   -->ENTER para continuar...")
        return

    salas_dict = {sala[0]: {'nombre': sala[1], 'cupo': sala[2]} for sala in obtener_salas_db()}

    print("\n             --- Reservaciones Encontradas ---")
    print(f"{'FOLIO':<8} | {'FECHA':<12} | {'SALA':<20} | {'EVENTO'}")
    print("-" * 60)
    for reservacion in reservaciones_en_rango:
        nombre_sala = salas_dict.get(reservacion['sala_id'], {}).get('nombre', 'Sala Desconocida')
        print(f"{reservacion['folio']:<8} | {datetime.date.fromisoformat(reservacion['fecha']).strftime('%m-%d-%Y'):<12} | {nombre_sala:<20} | {reservacion['evento']}")

    while True:
        folio_str = input("\nIngrese el folio a editar (o escribe 'C' para cancelar): ")
        if folio_str.upper() == 'C':
            print("\nOperación de edición cancelada.")
            return
        try:
            folio_a_editar = int(folio_str)
            reservacion_a_modificar = None
            for reservacion in reservaciones_en_rango:
                if reservacion['folio'] == folio_a_editar:
                    reservacion_a_modificar = reservacion
                    break
            if reservacion_a_modificar:
                break
            else:
                print("ERROR. Folio no encontrado en la lista. Por favor, inténtelo de nuevo.")
        except ValueError:
            print("Error: Ingrese únicamente números para el folio (o 'C' para cancelar).")
    
    while True:
        nuevo_nombre = input(f"\nIngrese el nuevo nombre para el evento '{reservacion_a_modificar['evento']}': ")
        if nuevo_nombre.strip():
            exito = actualizar_evento_db(reservacion_a_modificar['folio'], nuevo_nombre)
            if exito:
                print("\n¡El nombre del evento ha sido actualizado con éxito!")
            else:
                print("\nError: No se pudo actualizar el evento en la base de datos.")
            break
        else:
            print("ERROR. El nombre del evento no puede estar vacío.")

    input("\n\n    -->ENTER para continuar...")


def registrar_reservacion() -> None:
    """
    Se realiza el proceso completo de registro de una reservación,
    interactuando con el usuario y la base de datos.
    """
    limpiar_pantalla()
    print("*"*47)
    print("**         REGISTRO DE RESERVACIÓN           **")
    print("*"*47)

    lista_clientes = obtener_clientes_db()
    if not lista_clientes:
        input("ERROR: No hay clientes registrados. Registra un cliente primero.\n\n    -->ENTER para continuar...")
        return

    print("--- Clientes Registrados ---")
    for id_cliente, nombre, apellidos in lista_clientes:
        print(f"  ID: {id_cliente} -> {apellidos}, {nombre}")

    clientes_validos_ids = {cliente[0] for cliente in lista_clientes}
    while True:
        id_str = input("\nSeleccione el ID del cliente (o escribe 'C' para cancelar): ")
        if id_str.upper() == 'C':
            print("\nOperación cancelada.")
            return
        try:
            cliente_seleccionado_id = int(id_str)
            if cliente_seleccionado_id in clientes_validos_ids:
                break
            else:
                print("ID no válido. Por favor, elija un ID de la lista.")
        except ValueError:
            print("Error: Ingrese solo el número del ID.")


    print("\n--- Selección de Fecha ---")
    fecha_actual = datetime.date.today()

    while True:
        fecha_str = input(f"Ingrese la fecha de la reservación (formato mm-dd-aaaa): ")
        try:
            fecha_reservacion = datetime.datetime.strptime(fecha_str, "%m-%d-%Y").date()

            if fecha_reservacion < fecha_actual + datetime.timedelta(days=2):
                    print("Error: La fecha proporcionada debe contar con al menos dos días de anticipación.")
                    continue

            if fecha_reservacion.weekday() == 6:
                print(f"\n¡Atención! El día {fecha_reservacion.strftime('%m-%d-%Y')} es Domingo. No se pueden hacer reservaciones en domingo.")
                lunes_siguiente = fecha_reservacion + datetime.timedelta(days=1)
                
                while True:
                    respuesta = input(f"¿Desea usar la fecha propuesta del Lunes siguiente ({lunes_siguiente.strftime('%m-%d-%Y')})? (S/N): ").upper()
                    if respuesta in ('S', 'N'):
                        break
                    else:
                        print("Opción no válida. Por favor, responda 'S' para sí o 'N' para no.")
                
                if respuesta == 'S':
                    fecha_reservacion = lunes_siguiente
                    print(f"Fecha de reservación actualizada a {fecha_reservacion.strftime('%m-%d-%Y')}.")
                    break 
                else:
                    print("Por favor, ingrese una fecha diferente.")
                    continue

            break

        except ValueError:
            print("Formato de fecha incorrecto. Use mm-dd-aaaa.")


    print("\n--- Salas y Turnos Disponibles ---")
    opciones_disponibles = obtener_horarios_disponibles_db(fecha_reservacion)
    
    if not opciones_disponibles:
        input("\nLo sentimos, no hay salas disponibles para la fecha seleccionada.\n\n   -->ENTER para continuar...")
        return
        
    for opcion in opciones_disponibles:
        print(f"{opcion['num']}. Sala: {opcion['nombre_sala']} ({opcion['cupo']} personas) - Turno: {opcion['turno']}")

    while True:
        try:
            opcion_elegida_num = int(input("\nSeleccione el número de la opción deseada: "))
            seleccion_final = None
            for opcion in opciones_disponibles:
                if opcion['num'] == opcion_elegida_num:
                    seleccion_final = opcion
                    break
            if seleccion_final:
                break
            else:
                print("ERROR. Número de opción no válido. Por favor, inténtelo de nuevo.")
        except ValueError:
            print("Error: Ingrese solo un número.")

    while True:
        nombre_evento = input("\nIngrese el nombre del evento: ")
        if nombre_evento.strip():
            break
        else:
            print("ERROR. El nombre del evento no puede estar vacío.")

    nuevo_folio = agregar_reservacion_db(
        cliente_id=cliente_seleccionado_id,
        sala_id=seleccion_final['id_sala'],
        fecha=fecha_reservacion,
        turno=seleccion_final['turno'],
        evento=nombre_evento
    )

    if nuevo_folio is not None:
        print("\n***************************************************")
        print(f"    ¡RESERVACIÓN REGISTRADA CON ÉXITO!")
        print(f"     Su folio es el número: {nuevo_folio}")
        print("***************************************************")
    else:
        print("\nError: No se pudo registrar la reservación en la base de datos.")
    
    input("     -->ENTER para continuar...")


def main() -> None:

    limpiar_pantalla()
    print("Iniciando el sistema de reservaciones...")
    inicializar_db() 
    input("\n--> Presiona Enter para mostrar el menú...")

    while True:
        limpiar_pantalla()
        mostrar_menu()

        opcion = input("   > Seleccione una opción: ")

        if opcion == '1':
            registrar_reservacion()
        elif opcion == '2':
            editar_nombre_evento()
        elif opcion == '3':
            consultar_reservaciones()
        elif opcion == '4':
            registrar_cliente()
        elif opcion == '5':
            registrar_sala()
        elif opcion == '6':
            while True:
                confirmar = input("\n¿Seguro que desea salir? (S/N): ").upper()
                if confirmar in ('S', 'N'):
                    break
                else:
                    print("Opción no válida.")
            
            if confirmar == "S":
                print("\nCerrando el sistema. ¡Hasta pronto!")
                break
        else:
            input("\nOpción no válida. Por favor, intente de nuevo. (ENTER)")


main()