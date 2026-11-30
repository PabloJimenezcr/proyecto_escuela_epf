from db import get_db_connection

MESES = ["", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
         "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]


def obtener_anios_calendario():
    """Años que tienen eventos (para el filtro)."""

    connection = get_db_connection()

    if not connection:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT DISTINCT YEAR(fecha) AS anio FROM eventos_calendario ORDER BY anio DESC"
        )
        return [f["anio"] for f in cursor.fetchall()]
    except Exception as e:
        print(f"Error al obtener años del calendario: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        connection.close()


def obtener_calendario_escolar(anio=None, mes=None):
    """
    Eventos institucionales agrupados por mes.
    Devuelve una lista de {'titulo_mes': 'Marzo 2026', 'eventos': [...]}.
    """

    connection = get_db_connection()

    if not connection:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        sql = """
            SELECT e.id_evento, e.titulo, e.descripcion, e.fecha
            FROM eventos_calendario e
            WHERE e.alcance = 'institucional'
        """
        params = []

        if anio:
            sql += " AND YEAR(e.fecha) = %s"
            params.append(anio)
        if mes:
            sql += " AND MONTH(e.fecha) = %s"
            params.append(mes)

        sql += " ORDER BY e.fecha ASC, e.titulo ASC"

        cursor.execute(sql, tuple(params))

        agrupado = {}

        for f in cursor.fetchall():
            clave = (f["fecha"].year, f["fecha"].month)
            bloque = agrupado.setdefault(
                clave,
                {"titulo_mes": f"{MESES[f['fecha'].month]} {f['fecha'].year}", "eventos": []}
            )
            bloque["eventos"].append(f)

        return [agrupado[k] for k in sorted(agrupado)]

    except Exception as e:
        print(f"Error al obtener calendario escolar: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        connection.close()
# ============================================================
# EPF-11-05 - EVENTOS DEL GRUPO
# ============================================================

def obtener_eventos_de_grupos(ids_grupos):
    """
    Eventos institucionales + los de los grupos indicados, ordenados por fecha.
    Cada evento trae 'grupo' (nombre del grupo, o None si es institucional).
    """

    connection = get_db_connection()

    if not connection:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        sql = """
            SELECT e.id_evento, e.titulo, e.descripcion, e.fecha,
                   e.alcance, g.nombre AS grupo
            FROM eventos_calendario e
            LEFT JOIN grupos g ON g.id_grupo = e.id_grupo
            WHERE e.alcance = 'institucional'
        """
        params = []

        if ids_grupos:
            marcadores = ",".join(["%s"] * len(ids_grupos))
            sql += f" OR (e.alcance = 'grupo' AND e.id_grupo IN ({marcadores}))"
            params.extend(ids_grupos)

        sql += " ORDER BY e.fecha ASC, e.titulo ASC"

        cursor.execute(sql, tuple(params))

        return cursor.fetchall()

    except Exception as e:
        print(f"Error al obtener eventos de grupos: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        connection.close()


def obtener_grupo_de_usuario_estudiante(id_usuario):
    """Devuelve {'id_grupo', 'nombre'} del estudiante logueado, o None."""

    connection = get_db_connection()

    if not connection:
        return None

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
                SELECT g.id_grupo, g.nombre
                FROM estudiantes e
                INNER JOIN grupos g ON g.id_grupo = e.id_grupo
                WHERE e.id_usuario = %s
                LIMIT 1
            """,
            (id_usuario,)
        )
        return cursor.fetchone()
    except Exception as e:
        print(f"Error al obtener grupo del estudiante: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        connection.close()


def obtener_grupos_de_hijos(id_usuario):
    """Grupos (sin repetir) de los hijos vinculados al padre logueado."""

    connection = get_db_connection()

    if not connection:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
                SELECT DISTINCT g.id_grupo, g.nombre
                FROM padres p
                INNER JOIN padre_estudiante pe ON pe.id_padre = p.id_padre
                INNER JOIN estudiantes e       ON e.id_estudiante = pe.id_estudiante
                INNER JOIN grupos g            ON g.id_grupo = e.id_grupo
                WHERE p.id_usuario = %s
                ORDER BY g.nombre
            """,
            (id_usuario,)
        )
        return cursor.fetchall()
    except Exception as e:
        print(f"Error al obtener grupos de los hijos: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        connection.close()
# ============================================================
# EPF-11-04 - EVENTOS DE LOS GRUPOS ASIGNADOS (DOCENTE)
# ============================================================

def obtener_grupos_de_docente(id_usuario):
    """Grupos asignados al docente logueado (por materia o como guía)."""

    connection = get_db_connection()

    if not connection:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
                SELECT DISTINCT g.id_grupo, g.nombre
                FROM docentes d
                INNER JOIN grupos g
                    ON g.id_docente_guia = d.id_docente
                    OR g.id_grupo IN (
                        SELECT dmg.id_grupo
                        FROM docente_materia_grupo dmg
                        WHERE dmg.id_docente = d.id_docente
                    )
                WHERE d.id_usuario = %s
                ORDER BY g.nombre
            """,
            (id_usuario,)
        )
        return cursor.fetchall()
    except Exception as e:
        print(f"Error al obtener grupos del docente: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        connection.close()
# ============================================================
# EPF-11-03 - ACTIVIDADES Y FECHAS LIMITE
# ============================================================

from datetime import date


def obtener_grupos_para_actividades(id_usuario, rol):
    """Admin: todos los grupos. Docente: los suyos."""

    if rol == 'Administrador':
        connection = get_db_connection()
        if not connection:
            return []
        cursor = None
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("SELECT id_grupo, nombre FROM grupos ORDER BY anio_lectivo DESC, nombre")
            return cursor.fetchall()
        except Exception as e:
            print(f"Error al obtener grupos: {e}")
            return []
        finally:
            if cursor:
                cursor.close()
            connection.close()

    return obtener_grupos_de_docente(id_usuario)


def obtener_actividades(ids_grupos):
    """Actividades (eventos de grupo con prefijo [Actividad]) de los grupos dados."""

    if not ids_grupos:
        return []

    connection = get_db_connection()

    if not connection:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        marcadores = ",".join(["%s"] * len(ids_grupos))
        cursor.execute(
            f"""
                SELECT e.id_evento, e.titulo, e.descripcion, e.fecha, g.nombre AS grupo
                FROM eventos_calendario e
                INNER JOIN grupos g ON g.id_grupo = e.id_grupo
                WHERE e.alcance = 'grupo'
                  AND e.titulo LIKE '[Actividad]%%'
                  AND e.id_grupo IN ({marcadores})
                ORDER BY e.fecha ASC
            """,
            tuple(ids_grupos)
        )
        return cursor.fetchall()
    except Exception as e:
        print(f"Error al obtener actividades: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        connection.close()


def crear_actividad(id_usuario, titulo, descripcion, fecha, id_grupo, ids_permitidos):
    """Crea una actividad con fecha límite. Devuelve (exito, mensaje)."""

    titulo = (titulo or "").strip()
    descripcion = (descripcion or "").strip() or None

    if not titulo:
        return False, "El título es obligatorio."

    if len(titulo) > 130:
        return False, "El título no puede superar 130 caracteres."

    if descripcion and len(descripcion) > 300:
        return False, "La descripción no puede superar 300 caracteres."

    try:
        fecha_limite = date.fromisoformat((fecha or "").strip())
    except ValueError:
        return False, "La fecha límite no es válida."

    if fecha_limite < date.today():
        return False, "La fecha límite no puede estar en el pasado."

    try:
        id_grupo = int(id_grupo)
    except (TypeError, ValueError):
        return False, "Selecciona un grupo."

    if id_grupo not in ids_permitidos:
        return False, "No tienes permiso para agregar actividades a ese grupo."

    connection = get_db_connection()

    if not connection:
        return False, "No se pudo conectar a la base de datos."

    cursor = None

    try:
        cursor = connection.cursor()
        cursor.execute(
            """
                INSERT INTO eventos_calendario
                    (id_usuario_creador, titulo, descripcion, fecha, alcance, id_grupo)
                VALUES (%s, %s, %s, %s, 'grupo', %s)
            """,
            (id_usuario, f"[Actividad] {titulo}", descripcion, fecha_limite, id_grupo)
        )
        connection.commit()
        return True, "Actividad agregada al calendario."
    except Exception as e:
        connection.rollback()
        print(f"Error al crear actividad: {e}")
        return False, "No fue posible agregar la actividad."
    finally:
        if cursor:
            cursor.close()
        connection.close()