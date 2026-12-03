from datetime import datetime

from db import get_db_connection


def obtener_grupos_para_comunicados():
    conexion = get_db_connection()

    if not conexion:
        return []

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT
                id_grupo,
                nombre,
                nivel,
                seccion,
                anio_lectivo
            FROM grupos
            ORDER BY
                anio_lectivo DESC,
                nivel ASC,
                seccion ASC,
                nombre ASC
            """
        )
        return cursor.fetchall()

    except Exception as error:
        print(f"Error al consultar grupos para comunicados: {error}")
        return []

    finally:
        if cursor:
            cursor.close()
        conexion.close()


def crear_comunicado_administrador(
    id_usuario_emisor,
    titulo,
    contenido,
    alcance,
    id_grupo=None
):
    titulo = (titulo or "").strip()
    contenido = (contenido or "").strip()
    alcance = (alcance or "").strip().lower()

    if not titulo or not contenido:
        return False, "El título y el contenido son obligatorios."

    if len(titulo) > 150:
        return False, "El título no puede superar los 150 caracteres."

    if len(contenido) > 10000:
        return False, "El contenido no puede superar los 10000 caracteres."

    if alcance not in ("institucional", "grupo"):
        return False, "Selecciona un alcance válido para el comunicado."

    try:
        id_usuario_emisor = int(id_usuario_emisor)
    except (TypeError, ValueError):
        return False, "La sesión del administrador no es válida."

    if alcance == "grupo":
        try:
            id_grupo = int(id_grupo)
            if id_grupo <= 0:
                raise ValueError
        except (TypeError, ValueError):
            return False, "Selecciona un grupo válido."
    else:
        id_grupo = None

    conexion = get_db_connection()

    if not conexion:
        return False, "No se pudo conectar con la base de datos."

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                u.id_usuario,
                r.nombre AS rol
            FROM usuarios u
            INNER JOIN roles r
                ON r.id_rol = u.id_rol
            WHERE u.id_usuario = %s
                AND u.estado = 'activo'
            LIMIT 1
            """,
            (id_usuario_emisor,)
        )

        emisor = cursor.fetchone()

        if not emisor or emisor["rol"] != "Administrador":
            return False, "Solo un administrador activo puede enviar comunicados institucionales."

        if alcance == "grupo":
            cursor.execute(
                "SELECT id_grupo FROM grupos WHERE id_grupo = %s LIMIT 1",
                (id_grupo,)
            )

            if not cursor.fetchone():
                return False, "El grupo seleccionado no existe."

        cursor.execute(
            """
            INSERT INTO padres (id_usuario)
            SELECT u.id_usuario
            FROM usuarios u
            INNER JOIN roles r
                ON r.id_rol = u.id_rol
            WHERE r.nombre = 'Padre de Familia'
                AND u.estado = 'activo'
                AND NOT EXISTS (
                    SELECT 1
                    FROM padres p
                    WHERE p.id_usuario = u.id_usuario
                )
            """
        )

        if alcance == "institucional":
            cursor.execute(
                """
                SELECT DISTINCT p.id_padre
                FROM padres p
                INNER JOIN usuarios up
                    ON up.id_usuario = p.id_usuario
                INNER JOIN roles rp
                    ON rp.id_rol = up.id_rol
                WHERE rp.nombre = 'Padre de Familia'
                    AND up.estado = 'activo'
                ORDER BY p.id_padre
                """
            )
        else:
            cursor.execute(
                """
                SELECT DISTINCT p.id_padre
                FROM padres p
                INNER JOIN usuarios up
                    ON up.id_usuario = p.id_usuario
                INNER JOIN roles rp
                    ON rp.id_rol = up.id_rol
                INNER JOIN padre_estudiante pe
                    ON pe.id_padre = p.id_padre
                INNER JOIN estudiantes e
                    ON e.id_estudiante = pe.id_estudiante
                INNER JOIN usuarios ue
                    ON ue.id_usuario = e.id_usuario
                INNER JOIN roles re
                    ON re.id_rol = ue.id_rol
                WHERE rp.nombre = 'Padre de Familia'
                    AND up.estado = 'activo'
                    AND re.nombre = 'Estudiante'
                    AND ue.estado = 'activo'
                    AND e.id_grupo = %s
                ORDER BY p.id_padre
                """,
                (id_grupo,)
            )

        destinatarios = cursor.fetchall()

        if not destinatarios:
            return False, "No hay padres de familia activos vinculados al alcance seleccionado. No se creó el comunicado."

        cursor.execute(
            """
            INSERT INTO comunicados (
                id_usuario_emisor,
                titulo,
                contenido,
                alcance,
                id_grupo
            )
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                id_usuario_emisor,
                titulo,
                contenido,
                alcance,
                id_grupo
            )
        )

        id_comunicado = cursor.lastrowid

        valores_destinatarios = [
            (id_comunicado, destinatario["id_padre"])
            for destinatario in destinatarios
        ]

        cursor.executemany(
            """
            INSERT INTO comunicado_destinatario (
                id_comunicado,
                id_padre
            )
            VALUES (%s, %s)
            """,
            valores_destinatarios
        )

        conexion.commit()

        return True, (
            f"Comunicado enviado correctamente a "
            f"{len(valores_destinatarios)} padre(s) de familia."
        )

    except Exception as error:
        conexion.rollback()
        print(f"Error al crear comunicado: {error}")
        return False, "No fue posible crear y enviar el comunicado."

    finally:
        if cursor:
            cursor.close()
        conexion.close()


def obtener_grupos_docente_comunicados(id_usuario):
    try:
        id_usuario = int(id_usuario)
    except (TypeError, ValueError):
        return []

    if id_usuario <= 0:
        return []

    conexion = get_db_connection()

    if not conexion:
        return []

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT
                g.id_grupo,
                g.nombre,
                g.nivel,
                g.seccion,
                g.anio_lectivo,
                (
                    SELECT COUNT(DISTINCT e.id_estudiante)
                    FROM estudiantes e
                    INNER JOIN usuarios ue
                        ON ue.id_usuario = e.id_usuario
                    INNER JOIN roles re
                        ON re.id_rol = ue.id_rol
                    WHERE e.id_grupo = g.id_grupo
                        AND ue.estado = 'activo'
                        AND re.nombre = 'Estudiante'
                ) AS total_estudiantes,
                (
                    SELECT COUNT(DISTINCT pe.id_padre)
                    FROM padre_estudiante pe
                    INNER JOIN padres p
                        ON p.id_padre = pe.id_padre
                    INNER JOIN usuarios up
                        ON up.id_usuario = p.id_usuario
                    INNER JOIN roles rp
                        ON rp.id_rol = up.id_rol
                    INNER JOIN estudiantes e
                        ON e.id_estudiante = pe.id_estudiante
                    INNER JOIN usuarios ue
                        ON ue.id_usuario = e.id_usuario
                    INNER JOIN roles re
                        ON re.id_rol = ue.id_rol
                    WHERE e.id_grupo = g.id_grupo
                        AND up.estado = 'activo'
                        AND rp.nombre = 'Padre de Familia'
                        AND ue.estado = 'activo'
                        AND re.nombre = 'Estudiante'
                ) AS total_padres
            FROM docente_materia_grupo dmg
            INNER JOIN docentes d
                ON d.id_docente = dmg.id_docente
            INNER JOIN usuarios ud
                ON ud.id_usuario = d.id_usuario
            INNER JOIN grupos g
                ON g.id_grupo = dmg.id_grupo
            WHERE d.id_usuario = %s
                AND ud.estado = 'activo'
            GROUP BY
                g.id_grupo,
                g.nombre,
                g.nivel,
                g.seccion,
                g.anio_lectivo
            ORDER BY
                g.anio_lectivo DESC,
                g.nivel,
                g.seccion,
                g.nombre
            """,
            (id_usuario,)
        )
        return cursor.fetchall()

    except Exception as error:
        print(f"Error al consultar grupos del docente para comunicados: {error}")
        return []

    finally:
        if cursor:
            cursor.close()
        conexion.close()


def crear_comunicado_docente(
    id_usuario_emisor,
    titulo,
    contenido,
    id_grupo
):
    titulo = (titulo or "").strip()
    contenido = (contenido or "").strip()

    if not titulo or not contenido:
        return False, "El título y el contenido son obligatorios."

    if len(titulo) > 150:
        return False, "El título no puede superar los 150 caracteres."

    if len(contenido) > 10000:
        return False, "El contenido no puede superar los 10000 caracteres."

    try:
        id_usuario_emisor = int(id_usuario_emisor)
        id_grupo = int(id_grupo)
    except (TypeError, ValueError):
        return False, "Selecciona un grupo válido."

    if id_usuario_emisor <= 0 or id_grupo <= 0:
        return False, "Los datos del docente o del grupo no son válidos."

    conexion = get_db_connection()

    if not conexion:
        return False, "No se pudo conectar con la base de datos."

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT d.id_docente
            FROM docentes d
            INNER JOIN usuarios u
                ON u.id_usuario = d.id_usuario
            INNER JOIN roles r
                ON r.id_rol = u.id_rol
            WHERE d.id_usuario = %s
                AND r.nombre = 'Docente'
                AND u.estado = 'activo'
            LIMIT 1
            """,
            (id_usuario_emisor,)
        )

        docente = cursor.fetchone()

        if not docente:
            return False, "La cuenta activa de docente no fue encontrada."

        cursor.execute(
            """
            SELECT dmg.id_asignacion
            FROM docente_materia_grupo dmg
            WHERE dmg.id_docente = %s
                AND dmg.id_grupo = %s
            LIMIT 1
            """,
            (docente["id_docente"], id_grupo)
        )

        if not cursor.fetchone():
            return False, "No puedes enviar comunicados a un grupo que no tienes asignado."

        cursor.execute(
            """
            INSERT INTO padres (id_usuario)
            SELECT u.id_usuario
            FROM usuarios u
            INNER JOIN roles r
                ON r.id_rol = u.id_rol
            WHERE r.nombre = 'Padre de Familia'
                AND u.estado = 'activo'
                AND NOT EXISTS (
                    SELECT 1
                    FROM padres p
                    WHERE p.id_usuario = u.id_usuario
                )
            """
        )

        cursor.execute(
            """
            SELECT DISTINCT p.id_padre
            FROM padre_estudiante pe
            INNER JOIN padres p
                ON p.id_padre = pe.id_padre
            INNER JOIN usuarios up
                ON up.id_usuario = p.id_usuario
            INNER JOIN roles rp
                ON rp.id_rol = up.id_rol
            INNER JOIN estudiantes e
                ON e.id_estudiante = pe.id_estudiante
            INNER JOIN usuarios ue
                ON ue.id_usuario = e.id_usuario
            INNER JOIN roles re
                ON re.id_rol = ue.id_rol
            WHERE e.id_grupo = %s
                AND up.estado = 'activo'
                AND rp.nombre = 'Padre de Familia'
                AND ue.estado = 'activo'
                AND re.nombre = 'Estudiante'
            ORDER BY p.id_padre
            """,
            (id_grupo,)
        )

        destinatarios = cursor.fetchall()

        if not destinatarios:
            return False, "El grupo no tiene padres de familia activos vinculados a sus estudiantes."

        cursor.execute(
            """
            INSERT INTO comunicados (
                id_usuario_emisor,
                titulo,
                contenido,
                alcance,
                id_grupo
            )
            VALUES (%s, %s, %s, 'grupo', %s)
            """,
            (
                id_usuario_emisor,
                titulo,
                contenido,
                id_grupo
            )
        )

        id_comunicado = cursor.lastrowid

        valores_destinatarios = [
            (id_comunicado, destinatario["id_padre"])
            for destinatario in destinatarios
        ]

        cursor.executemany(
            """
            INSERT INTO comunicado_destinatario (
                id_comunicado,
                id_padre
            )
            VALUES (%s, %s)
            """,
            valores_destinatarios
        )

        conexion.commit()

        return True, (
            f"Comunicado enviado correctamente a {len(valores_destinatarios)} "
            "padre(s) de familia del grupo asignado."
        )

    except Exception as error:
        conexion.rollback()
        print(f"Error al enviar comunicado del docente: {error}")
        return False, "No fue posible enviar el comunicado."

    finally:
        if cursor:
            cursor.close()
        conexion.close()


def obtener_comunicados_recibidos(id_usuario):
    try:
        id_usuario = int(id_usuario)
    except (TypeError, ValueError):
        return []

    if id_usuario <= 0:
        return []

    conexion = get_db_connection()

    if not conexion:
        return []

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT
                c.id_comunicado,
                c.titulo,
                c.alcance,
                c.id_grupo,
                c.fecha_envio,
                cd.leido,
                cd.fecha_lectura,
                CONCAT_WS(
                    ' ',
                    ue.nombre,
                    ue.apellido1,
                    ue.apellido2
                ) AS emisor,
                re.nombre AS rol_emisor,
                g.nombre AS nombre_grupo,
                g.nivel,
                g.seccion,
                g.anio_lectivo
            FROM comunicado_destinatario cd
            INNER JOIN comunicados c
                ON c.id_comunicado = cd.id_comunicado
            INNER JOIN padres p
                ON p.id_padre = cd.id_padre
            INNER JOIN usuarios up
                ON up.id_usuario = p.id_usuario
            INNER JOIN roles rp
                ON rp.id_rol = up.id_rol
            INNER JOIN usuarios ue
                ON ue.id_usuario = c.id_usuario_emisor
            INNER JOIN roles re
                ON re.id_rol = ue.id_rol
            LEFT JOIN grupos g
                ON g.id_grupo = c.id_grupo
            WHERE p.id_usuario = %s
                AND rp.nombre = 'Padre de Familia'
                AND up.estado = 'activo'
            ORDER BY
                c.fecha_envio DESC,
                c.id_comunicado DESC
            """,
            (id_usuario,)
        )

        return cursor.fetchall()

    except Exception as error:
        print(f"Error al consultar comunicados recibidos: {error}")
        return []

    finally:
        if cursor:
            cursor.close()

        conexion.close()


def obtener_comunicado_recibido(id_usuario, id_comunicado):
    try:
        id_usuario = int(id_usuario)
        id_comunicado = int(id_comunicado)
    except (TypeError, ValueError):
        return None

    if id_usuario <= 0 or id_comunicado <= 0:
        return None

    conexion = get_db_connection()

    if not conexion:
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                cd.id_destinatario,
                cd.leido
            FROM comunicado_destinatario cd
            INNER JOIN padres p
                ON p.id_padre = cd.id_padre
            INNER JOIN usuarios up
                ON up.id_usuario = p.id_usuario
            INNER JOIN roles rp
                ON rp.id_rol = up.id_rol
            WHERE cd.id_comunicado = %s
                AND p.id_usuario = %s
                AND rp.nombre = 'Padre de Familia'
                AND up.estado = 'activo'
            LIMIT 1
            """,
            (id_comunicado, id_usuario)
        )

        destinatario = cursor.fetchone()

        if not destinatario:
            return None

        if not destinatario["leido"]:
            cursor.execute(
                """
                UPDATE comunicado_destinatario
                SET leido = 1,
                    fecha_lectura = COALESCE(
                        fecha_lectura,
                        CURRENT_TIMESTAMP
                    )
                WHERE id_destinatario = %s
                """,
                (destinatario["id_destinatario"],)
            )

            conexion.commit()

        cursor.execute(
            """
            SELECT
                c.id_comunicado,
                c.titulo,
                c.contenido,
                c.alcance,
                c.fecha_envio,
                cd.leido,
                cd.fecha_lectura,
                CONCAT_WS(
                    ' ',
                    ue.nombre,
                    ue.apellido1,
                    ue.apellido2
                ) AS emisor,
                re.nombre AS rol_emisor,
                g.nombre AS nombre_grupo,
                g.nivel,
                g.seccion,
                g.anio_lectivo
            FROM comunicado_destinatario cd
            INNER JOIN comunicados c
                ON c.id_comunicado = cd.id_comunicado
            INNER JOIN padres p
                ON p.id_padre = cd.id_padre
            INNER JOIN usuarios up
                ON up.id_usuario = p.id_usuario
            INNER JOIN roles rp
                ON rp.id_rol = up.id_rol
            INNER JOIN usuarios ue
                ON ue.id_usuario = c.id_usuario_emisor
            INNER JOIN roles re
                ON re.id_rol = ue.id_rol
            LEFT JOIN grupos g
                ON g.id_grupo = c.id_grupo
            WHERE c.id_comunicado = %s
                AND p.id_usuario = %s
                AND rp.nombre = 'Padre de Familia'
                AND up.estado = 'activo'
            LIMIT 1
            """,
            (id_comunicado, id_usuario)
        )

        return cursor.fetchone()

    except Exception as error:
        conexion.rollback()
        print(f"Error al consultar el comunicado recibido: {error}")
        return None

    finally:
        if cursor:
            cursor.close()

        conexion.close()



def obtener_historial_comunicados(filtros=None):
    filtros = filtros or {}

    busqueda = (filtros.get("buscar") or "").strip()
    alcance = (filtros.get("alcance") or "").strip().lower()
    desde = (filtros.get("desde") or "").strip()
    hasta = (filtros.get("hasta") or "").strip()

    if alcance not in ("", "institucional", "grupo"):
        return False, "El alcance seleccionado no es válido.", []

    fecha_desde = None
    fecha_hasta = None

    if desde:
        try:
            fecha_desde = datetime.strptime(desde, "%Y-%m-%d").date()
        except ValueError:
            return False, "La fecha inicial no es válida.", []

    if hasta:
        try:
            fecha_hasta = datetime.strptime(hasta, "%Y-%m-%d").date()
        except ValueError:
            return False, "La fecha final no es válida.", []

    if fecha_desde and fecha_hasta and fecha_desde > fecha_hasta:
        return False, "La fecha inicial no puede ser posterior a la fecha final.", []

    conexion = get_db_connection()

    if not conexion:
        return False, "No se pudo conectar con la base de datos.", []

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        query = """
            SELECT
                c.id_comunicado,
                c.titulo,
                c.contenido,
                c.alcance,
                c.id_grupo,
                c.fecha_envio,
                CONCAT_WS(
                    ' ',
                    ue.nombre,
                    ue.apellido1,
                    ue.apellido2
                ) AS emisor,
                r.nombre AS rol_emisor,
                g.nombre AS nombre_grupo,
                g.nivel,
                g.seccion,
                g.anio_lectivo,
                COALESCE(rd.total_destinatarios, 0) AS total_destinatarios,
                COALESCE(rd.total_leidos, 0) AS total_leidos,
                COALESCE(rd.total_pendientes, 0) AS total_pendientes
            FROM comunicados c
            INNER JOIN usuarios ue
                ON ue.id_usuario = c.id_usuario_emisor
            INNER JOIN roles r
                ON r.id_rol = ue.id_rol
            LEFT JOIN grupos g
                ON g.id_grupo = c.id_grupo
            LEFT JOIN (
                SELECT
                    id_comunicado,
                    COUNT(*) AS total_destinatarios,
                    SUM(CASE WHEN leido = 1 THEN 1 ELSE 0 END) AS total_leidos,
                    SUM(CASE WHEN leido = 0 THEN 1 ELSE 0 END) AS total_pendientes
                FROM comunicado_destinatario
                GROUP BY id_comunicado
            ) rd
                ON rd.id_comunicado = c.id_comunicado
            WHERE 1 = 1
        """

        parametros = []

        if busqueda:
            patron = f"%{busqueda}%"
            query += " AND (c.titulo LIKE %s OR c.contenido LIKE %s OR ue.nombre LIKE %s OR ue.apellido1 LIKE %s OR ue.apellido2 LIKE %s)"
            parametros.extend([patron, patron, patron, patron, patron])

        if alcance:
            query += " AND c.alcance = %s"
            parametros.append(alcance)

        if fecha_desde:
            query += " AND c.fecha_envio >= %s"
            parametros.append(fecha_desde)

        if fecha_hasta:
            query += " AND c.fecha_envio < DATE_ADD(%s, INTERVAL 1 DAY)"
            parametros.append(fecha_hasta)

        query += " ORDER BY c.fecha_envio DESC, c.id_comunicado DESC"

        cursor.execute(query, tuple(parametros))
        return True, "", cursor.fetchall()

    except Exception as error:
        print(f"Error al consultar historial de comunicados: {error}")
        return False, "No fue posible consultar el historial de comunicados.", []

    finally:
        if cursor:
            cursor.close()
        conexion.close()


def obtener_detalle_comunicado_enviado(id_comunicado):
    try:
        id_comunicado = int(id_comunicado)
    except (TypeError, ValueError):
        return None, []

    if id_comunicado <= 0:
        return None, []

    conexion = get_db_connection()

    if not conexion:
        return None, []

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                c.id_comunicado,
                c.titulo,
                c.contenido,
                c.alcance,
                c.id_grupo,
                c.fecha_envio,
                CONCAT_WS(
                    ' ',
                    ue.nombre,
                    ue.apellido1,
                    ue.apellido2
                ) AS emisor,
                ue.correo AS correo_emisor,
                r.nombre AS rol_emisor,
                g.nombre AS nombre_grupo,
                g.nivel,
                g.seccion,
                g.anio_lectivo,
                COALESCE(rd.total_destinatarios, 0) AS total_destinatarios,
                COALESCE(rd.total_leidos, 0) AS total_leidos,
                COALESCE(rd.total_pendientes, 0) AS total_pendientes
            FROM comunicados c
            INNER JOIN usuarios ue
                ON ue.id_usuario = c.id_usuario_emisor
            INNER JOIN roles r
                ON r.id_rol = ue.id_rol
            LEFT JOIN grupos g
                ON g.id_grupo = c.id_grupo
            LEFT JOIN (
                SELECT
                    id_comunicado,
                    COUNT(*) AS total_destinatarios,
                    SUM(CASE WHEN leido = 1 THEN 1 ELSE 0 END) AS total_leidos,
                    SUM(CASE WHEN leido = 0 THEN 1 ELSE 0 END) AS total_pendientes
                FROM comunicado_destinatario
                GROUP BY id_comunicado
            ) rd
                ON rd.id_comunicado = c.id_comunicado
            WHERE c.id_comunicado = %s
            LIMIT 1
            """,
            (id_comunicado,)
        )

        comunicado = cursor.fetchone()

        if not comunicado:
            return None, []

        cursor.execute(
            """
            SELECT
                cd.id_destinatario,
                cd.leido,
                cd.fecha_lectura,
                CONCAT_WS(
                    ' ',
                    up.nombre,
                    up.apellido1,
                    up.apellido2
                ) AS padre,
                up.correo,
                up.telefono
            FROM comunicado_destinatario cd
            INNER JOIN padres p
                ON p.id_padre = cd.id_padre
            INNER JOIN usuarios up
                ON up.id_usuario = p.id_usuario
            WHERE cd.id_comunicado = %s
            ORDER BY up.apellido1, up.apellido2, up.nombre
            """,
            (id_comunicado,)
        )

        destinatarios = cursor.fetchall()
        return comunicado, destinatarios

    except Exception as error:
        print(f"Error al consultar detalle del comunicado enviado: {error}")
        return None, []

    finally:
        if cursor:
            cursor.close()
        conexion.close()