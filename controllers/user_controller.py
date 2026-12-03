import hashlib
import secrets
from datetime import datetime

from db import get_db_connection
from werkzeug.security import generate_password_hash


def buscar_usuario_por_correo(correo):
    db = get_db_connection()
    if not db:
        return None

    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        correo = (correo or '').strip().lower()
        cursor.execute(
            """
            SELECT u.*, r.nombre AS nombre_rol
            FROM usuarios u
            INNER JOIN roles r ON r.id_rol = u.id_rol
            WHERE u.correo = %s AND u.estado = 'activo'
            LIMIT 1
            """,
            (correo,)
        )
        return cursor.fetchone()
    except Exception as error:
        print(f'Error al consultar el usuario por correo: {error}')
        return None
    finally:
        if cursor:
            cursor.close()
        db.close()


def crear_nuevo_usuario(nombre, apellido1, apellido2, correo, contrasena_plana, telefono, id_rol):
    db = get_db_connection()
    if not db:
        return False

    cursor = None
    try:
        cursor = db.cursor()
        contrasena_hash = generate_password_hash(contrasena_plana)
        cursor.execute(
            """
            INSERT INTO usuarios
                (nombre, apellido1, apellido2, correo, contrasena_hash, telefono, id_rol, estado)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'activo')
            """,
            (nombre, apellido1, apellido2, correo, contrasena_hash, telefono, id_rol)
        )
        db.commit()
        return True
    except Exception as error:
        db.rollback()
        print(f'Error al registrar usuario: {error}')
        return False
    finally:
        if cursor:
            cursor.close()
        db.close()


def registrar_token_real(correo):
    db = get_db_connection()
    if not db:
        return None

    cursor = None
    try:
        correo = (correo or '').strip().lower()
        if not correo:
            return None

        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT id_usuario
            FROM usuarios
            WHERE correo = %s AND estado = 'activo'
            LIMIT 1
            """,
            (correo,)
        )
        usuario = cursor.fetchone()
        if not usuario:
            return None

        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode('utf-8')).hexdigest()

        cursor.execute(
            """
            UPDATE recuperacion_contrasena
            SET utilizado = 1
            WHERE id_usuario = %s AND utilizado = 0
            """,
            (usuario['id_usuario'],)
        )
        cursor.execute(
            """
            INSERT INTO recuperacion_contrasena
                (id_usuario, token, fecha_expira, utilizado)
            VALUES (%s, %s, DATE_ADD(NOW(), INTERVAL 30 MINUTE), 0)
            """,
            (usuario['id_usuario'], token_hash)
        )
        db.commit()
        return token
    except Exception as error:
        db.rollback()
        print(f'Error al registrar el token de recuperación: {error}')
        return None
    finally:
        if cursor:
            cursor.close()
        db.close()


def obtener_usuario_por_token(token):
    if not token:
        return None

    db = get_db_connection()
    if not db:
        return None

    cursor = None
    try:
        token_hash = hashlib.sha256(token.encode('utf-8')).hexdigest()
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT
                u.id_usuario,
                u.nombre,
                u.apellido1,
                u.correo,
                r.id_recuperacion
            FROM recuperacion_contrasena r
            INNER JOIN usuarios u ON u.id_usuario = r.id_usuario
            WHERE r.token = %s
                AND r.utilizado = 0
                AND r.fecha_expira > NOW()
                AND u.estado = 'activo'
            LIMIT 1
            """,
            (token_hash,)
        )
        return cursor.fetchone()
    except Exception as error:
        print(f'Error al validar el token de recuperación: {error}')
        return None
    finally:
        if cursor:
            cursor.close()
        db.close()


def validar_token_recuperacion(token):
    return obtener_usuario_por_token(token) is not None


def actualizar_contrasena_real(token, nueva_clave_plana):
    if not token or not nueva_clave_plana or len(nueva_clave_plana) < 8 or len(nueva_clave_plana) > 128:
        return False

    db = get_db_connection()
    if not db:
        return False

    cursor = None
    try:
        token_hash = hashlib.sha256(token.encode('utf-8')).hexdigest()
        cursor = db.cursor(dictionary=True)
        db.start_transaction()
        cursor.execute(
            """
            SELECT r.id_recuperacion, r.id_usuario
            FROM recuperacion_contrasena r
            INNER JOIN usuarios u ON u.id_usuario = r.id_usuario
            WHERE r.token = %s
                AND r.utilizado = 0
                AND r.fecha_expira > NOW()
                AND u.estado = 'activo'
            LIMIT 1
            FOR UPDATE
            """,
            (token_hash,)
        )
        registro = cursor.fetchone()
        if not registro:
            db.rollback()
            return False

        nuevo_hash = generate_password_hash(nueva_clave_plana)
        cursor.execute(
            'UPDATE usuarios SET contrasena_hash = %s WHERE id_usuario = %s',
            (nuevo_hash, registro['id_usuario'])
        )
        cursor.execute(
            """
            UPDATE recuperacion_contrasena
            SET utilizado = 1
            WHERE id_usuario = %s AND utilizado = 0
            """,
            (registro['id_usuario'],)
        )
        db.commit()
        return True
    except Exception as error:
        db.rollback()
        print(f'Error al actualizar la contraseña: {error}')
        return False
    finally:
        if cursor:
            cursor.close()
        db.close()


def registrar_usuario_por_admin(nombre, apellido1, apellido2, correo, contrasena_plana, telefono, id_rol):
    db = get_db_connection()
    if not db:
        return False

    cursor = None
    try:
        cursor = db.cursor()
        contrasena_hash = generate_password_hash(contrasena_plana)
        cursor.execute(
            """
            INSERT INTO usuarios
                (nombre, apellido1, apellido2, correo, contrasena_hash, telefono, id_rol, estado)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'activo')
            """,
            (nombre, apellido1, apellido2, correo, contrasena_hash, telefono, id_rol)
        )
        db.commit()
        return True
    except Exception as error:
        db.rollback()
        print(f'Error al registrar usuario desde el panel: {error}')
        return False
    finally:
        if cursor:
            cursor.close()
        db.close()
