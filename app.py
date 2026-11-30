import os
from flask import send_from_directory

from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import datetime
from flask import send_file

from controllers.teacher_controller import actualizar_docente, obtener_lista_docentes
from controllers.user_controller import (
    actualizar_contrasena_real,
    buscar_usuario_por_correo,
    crear_nuevo_usuario,
    registrar_token_real,
    registrar_usuario_por_admin
)

from db import get_db_connection

from controllers.admin_required import admin_required
from controllers.permission_required import permission_required

from controllers.role_controller import (
    obtener_roles,
    crear_rol,
    editar_rol,
    eliminar_rol,
    obtener_permisos,
    obtener_permisos_por_rol,
    guardar_permisos_rol,
    usuario_tiene_permiso
)

from controllers.group_controller import (
    obtener_estudiantes_por_grupo,
    obtener_grupos,
    obtener_docentes,
    obtener_materias,
    obtener_grupo_por_id,
    obtener_detalle_grupo,
    obtener_estudiantes_disponibles,
    crear_grupo,
    editar_grupo,
    eliminar_grupo,
    asignar_estudiante_a_grupo,
    asignar_docente_a_grupo,
    quitar_docente_de_grupo
)

from controllers.report_controller import (
    TIPOS,
    obtener_periodos,
    generar_reporte,
    exportar_csv
)

from controllers.teacher_controller import (
    obtener_lista_docentes,
    actualizar_docente,
    registrar_docente
)

from controllers.parent_controller import (
    PARENTESCOS,
    obtener_padres,
    obtener_estudiantes_activos,
    obtener_vinculos,
    registrar_padre_familia,
    crear_vinculo,
    eliminar_vinculo
)

from controllers.student_controller import (
    registrar_estudiante,
    obtener_estudiantes_registrados,
    obtener_grupos_para_estudiantes,
    actualizar_estudiante
)

from controllers.attendance_controller import (
    ESTADOS_ASISTENCIA,
    obtener_grupos_asistencia,
    obtener_estudiantes_grupo,
    guardar_asistencia_diaria,
    obtener_estudiantes_para_historial,
    obtener_historial_asistencia_estudiante,
    obtener_asistencia_por_id,
    actualizar_registro_asistencia,
    obtener_estudiante_por_usuario,
    consultar_reporte_asistencia
)

from controllers.grade_controller import (
    obtener_hijos_de_usuario,
    obtener_id_estudiante_por_usuario,
    obtener_materias_catalogo,
    obtener_periodos_catalogo,
    obtener_notas_grupo,
    guardar_notas
)
from controllers.grade_controller import (
    obtener_materias_catalogo,
    obtener_periodos_catalogo,
    obtener_notas_grupo,
    guardar_notas,
    obtener_calificaciones_periodo,
    obtener_estudiantes_con_grupo,
    obtener_historial_calificaciones,
    generar_reporte_calificaciones,
    exportar_calificaciones_csv
)

from controllers.task_controller import tasks_view
from controllers.teacher_required import teacher_required

from controllers.student_task_controller import student_tasks_view, student_view_task_logic, student_submit_task_logic, student_delete_submission_logic

from controllers.task_controller import tasks_view, edit_task_logic, delete_task_logic, view_submissions_view, save_grade_logic

from controllers.parent_task_controller import parent_tasks_view

from controllers.attendance_controller import (
    obtener_historial_asistencia_estudiante,
    obtener_hijos_por_padre_usuario
)
from controllers.grade_controller import (
    obtener_hijos_de_usuario,
    obtener_historial_calificaciones
)
from controllers.grade_controller import (
    obtener_resumen_academico_hijo
)

from controllers.calendar_controller import (
    obtener_grupos_activos,
    crear_evento_calendario,
    actualizar_evento_calendario,
    eliminar_evento_calendario,
    obtener_eventos_para_usuario
)
from controllers.calendar_view_controller import (
    MESES,
    crear_actividad,
    obtener_actividades,
    obtener_anios_calendario,
    obtener_calendario_escolar,
    obtener_eventos_de_grupos,
    obtener_grupo_de_usuario_estudiante,
    obtener_grupos_de_docente,
    obtener_grupos_de_hijos,
    obtener_grupos_para_actividades
)
app = Flask(__name__)
# llave de cifrado para proteger la sesion del usuario
app.secret_key = 'clave_secretaEPF'


# pagina de inicio

@app.route('/')
def index():
    return render_template('index.html')


# inicio de sesion

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        if 'recuperar_email' in request.form:

            correo_recuperar = request.form.get('recuperar_email')
            token = registrar_token_real(correo_recuperar)

            if token:
                return redirect(
                    url_for('restablecer', token=token)
                )

            return "<h3>El correo no está registrado o se encuentra inactivo.</h3>"

        correo_usuario = request.form.get('email')
        contrasena_usuario = request.form.get('password')

        usuario = buscar_usuario_por_correo(correo_usuario)

        if usuario:

            hash_bd = usuario['contrasena_hash']

            if isinstance(hash_bd, (bytes, bytearray)):
                hash_bd = hash_bd.decode('utf-8')

            if check_password_hash(hash_bd, contrasena_usuario):

                session['id_usuario'] = usuario['id_usuario']
                session['nombre_usuario'] = usuario['nombre']
                session['rol_usuario'] = usuario['nombre_rol']

                return redirect(url_for('dashboard'))

        return render_template(
            'login.html',
            error_login=True
        )

    return render_template('login.html')


# registro publico de usuarios

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        correo = request.form.get('email', '').strip()

        if not correo.lower().endswith('@escuela.com'):
            flash('El registro está restringido únicamente a correos institucionales (@escuela.com).', 'danger')
            return render_template('register.html')

        nombre = request.form.get('nombre')
        apellido1 = request.form.get('apellido1')
        apellido2 = request.form.get('apellido2')
        contrasena = request.form.get('password')
        telefono = request.form.get('telefono')

        id_rol = 3

        exito = crear_nuevo_usuario(
            nombre,
            apellido1,
            apellido2,
            correo,
            contrasena,
            telefono,
            id_rol
        )

        if exito:
            flash('Cuenta creada correctamente. Ya puedes iniciar sesión.', 'success')
            return redirect(url_for('login'))

        flash('Este correo electrónico ya está registrado en el sistema. Intenta iniciar sesión o usa otro correo.', 'danger')
        return render_template('register.html', error_registro=True)

    return render_template('register.html')


# recuperacion de contraseña

@app.route('/recuperar', methods=['GET', 'POST'])
def recuperar():

    if request.method == 'POST':

        correo = request.form.get('email')
        token = registrar_token_real(correo)

        if token:
            return redirect(
                url_for('restablecer', token=token)
            )

        return (
            "<h3>El correo electrónico ingresado "
            "no existe en el sistema escolar.</h3>"
        )

    return render_template('forgot_password.html')


# restablecer contraseña

@app.route('/restablecer/<token>', methods=['GET', 'POST'])
def restablecer(token):

    if request.method == 'POST':

        nueva_clave = request.form.get('password')

        exito = actualizar_contrasena_real(
            token,
            nueva_clave
        )

        if exito:
            return (
                "<h3>Contraseña restablecida con éxito. "
                "Ya puedes ir a <a href='/login'>Iniciar Sesión</a>.</h3>"
            )

        return (
            "<h3>Error: El enlace de recuperación es inválido "
            "caducó o ya fue utilizado.</h3>"
        )

    return render_template(
        'reset_password.html',
        token=token
    )


# dashboard

@app.route('/dashboard')
def dashboard():

    if 'id_usuario' not in session:
        return redirect(url_for('login'))

    rol_usuario = session.get('rol_usuario')

    if rol_usuario == 'Administrador':

        connection = get_db_connection()

        total_usuarios = 0
        total_estudiantes = 0
        total_docentes = 0
        total_grupos = 0
        cursor = None

        if connection:

            try:

                cursor = connection.cursor(dictionary=True)

                cursor.execute("""
                    SELECT COUNT(*) AS total
                    FROM usuarios
                """)

                total_usuarios = cursor.fetchone()['total']

                cursor.execute("""
                    SELECT COUNT(*) AS total
                    FROM estudiantes
                """)

                total_estudiantes = cursor.fetchone()['total']

                cursor.execute("""
                    SELECT COUNT(*) AS total
                    FROM docentes
                """)

                total_docentes = cursor.fetchone()['total']

                cursor.execute("""
                    SELECT COUNT(*) AS total
                    FROM grupos
                """)

                total_grupos = cursor.fetchone()['total']

            except Exception as e:

                print(
                    f"Error al cargar estadísticas del dashboard: {e}"
                )

            finally:

                if cursor:
                    cursor.close()

                connection.close()

        return render_template(
            'admin/dashboard.html',
            total_usuarios=total_usuarios,
            total_estudiantes=total_estudiantes,
            total_docentes=total_docentes,
            total_grupos=total_grupos
        )

    return render_template(
        'admin/dashboard.html',
        nombre=session.get('nombre_usuario'),
        rol=rol_usuario
    )


# cerrar sesion

@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('login'))


# prueba de conexion

@app.route('/test-db')
def test_db():

    db = get_db_connection()

    if db and db.is_connected():
        db.close()
        return "¡Conexión a MySQL exitosa de forma correcta!"

    return "Error al conectar a la base de datos."


# gestion y consulta de usuarios

@app.route('/admin/users', methods=['GET', 'POST'])
@admin_required
def users():

    if 'id_usuario' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':

        nombre = request.form.get('nombre', '').strip()
        apellido1 = request.form.get('apellido1', '').strip()
        apellido2 = request.form.get('apellido2', '').strip()
        correo = request.form.get('email', '').strip()
        contrasena = request.form.get('password', '')
        telefono = request.form.get('telefono', '').strip()
        id_rol = request.form.get('id_rol', '').strip()

        if not correo or not correo.lower().endswith('@escuela.com'):

            flash(
                'El correo debe pertenecer al dominio @escuela.com',
                'danger'
            )

            return redirect(url_for('users'))

        if not id_rol.isdigit():

            flash(
                'Selecciona un rol válido',
                'danger'
            )

            return redirect(url_for('users'))

        exito = registrar_usuario_por_admin(
            nombre,
            apellido1,
            apellido2,
            correo,
            contrasena,
            telefono,
            int(id_rol)
        )

        if exito:
            flash(
                'Usuario registrado exitosamente',
                'success'
            )
        else:
            flash(
                'No fue posible registrar el usuario',
                'danger'
            )

        return redirect(url_for('users'))

    rol_seleccionado = request.args.get('rol', '').strip()

    if not rol_seleccionado.isdigit():
        rol_seleccionado = ''

    connection = get_db_connection()

    if not connection:

        flash(
            'No se pudo conectar a la base de datos',
            'danger'
        )

        return render_template(
            'admin/usuarios.html',
            users=[],
            roles=obtener_roles(),
            rol_seleccionado=rol_seleccionado
        )

    cursor = None

    try:

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                u.id_usuario,
                u.nombre,
                u.apellido1,
                u.apellido2,
                u.correo,
                u.telefono,
                u.estado,
                u.id_rol,
                r.nombre AS nombre_rol
            FROM usuarios u
            INNER JOIN roles r
                ON u.id_rol = r.id_rol
        """

        parametros = ()

        if rol_seleccionado:

            query += """
                WHERE u.id_rol = %s
            """

            parametros = (
                int(rol_seleccionado),
            )

        query += """
            ORDER BY u.id_usuario DESC
        """

        cursor.execute(
            query,
            parametros
        )

        usuarios_bd = cursor.fetchall()
        roles_disponibles = obtener_roles()

        return render_template(
            'admin/usuarios.html',
            users=usuarios_bd,
            roles=roles_disponibles,
            rol_seleccionado=rol_seleccionado
        )

    except Exception as e:

        print(
            f'Error al consultar usuarios: {e}'
        )

        flash(
            'No fue posible consultar los usuarios',
            'danger'
        )

        return render_template(
            'admin/usuarios.html',
            users=[],
            roles=obtener_roles(),
            rol_seleccionado=rol_seleccionado
        )

    finally:

        if cursor:
            cursor.close()

        connection.close()


# activar o desactivar usuarios

@app.route('/admin/users/toggle/<int:id_usuario>')
@admin_required
def toggle_user(id_usuario):

    if 'id_usuario' not in session:
        return redirect(url_for('login'))

    db = get_db_connection()

    if not db:
        flash(
            'No se pudo conectar a la base de datos',
            'danger'
        )
        return redirect(url_for('users'))

    cursor = None

    try:

        cursor = db.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT estado
            FROM usuarios
            WHERE id_usuario = %s
            """,
            (id_usuario,)
        )

        usuario = cursor.fetchone()

        if usuario:

            nuevo_estado = (
                'inactivo'
                if usuario['estado'] == 'activo'
                else 'activo'
            )

            cursor.execute(
                """
                UPDATE usuarios
                SET estado = %s
                WHERE id_usuario = %s
                """,
                (
                    nuevo_estado,
                    id_usuario
                )
            )

            db.commit()

        return redirect(url_for('users'))

    except Exception as e:

        db.rollback()

        print(f"Error al cambiar estado del usuario: {e}")

        flash(
            'No fue posible cambiar el estado del usuario',
            'danger'
        )

        return redirect(url_for('users'))

    finally:

        if cursor:
            cursor.close()

        db.close()

#editar usuario

@app.route('/admin/users/edit', methods=['POST'])
@admin_required
def edit_user():
    if 'id_usuario' not in session:
        return redirect(url_for('login'))
        
    id_usuario = request.form.get('id_usuario')
    nombre = request.form.get('nombre')
    apellido1 = request.form.get('apellido1')
    apellido2 = request.form.get('apellido2')
    correo = request.form.get('email')
    telefono = request.form.get('telefono')
    id_rol = request.form.get('id_rol')
    
    if not correo or not correo.lower().endswith('@escuela.com'):
        flash('Error: El correo editado debe pertenecer estrictamente al dominio @escuela.com', 'danger')
        return redirect(url_for('users'))
        
    db = get_db_connection()
    cursor = db.cursor()
    
    try:
        # Se realiza el UPDATE en la bd
        cursor.execute("""
            UPDATE usuarios 
            SET nombre = %s, apellido1 = %s, apellido2 = %s, correo = %s, telefono = %s, id_rol = %s 
            WHERE id_usuario = %s
        """, (nombre, apellido1, apellido2, correo, telefono, id_rol, id_usuario))
        db.commit()
        flash('Usuario actualizado correctamente', 'success')
    except Exception as e:
        flash('Hubo un error al actualizar el usuario en la base de datos', 'danger')
    finally:
        cursor.close()
        db.close()
        
    return redirect(url_for('users'))


# gestion de roles

@app.route('/admin/roles', methods=['GET'])
@admin_required
def admin_roles():

    roles = obtener_roles()
    permisos = obtener_permisos()
    permisos_por_rol = obtener_permisos_por_rol()

    return render_template(
        'admin/roles.html',
        roles=roles,
        permisos=permisos,
        permisos_por_rol=permisos_por_rol
    )


@app.route('/admin/roles/crear', methods=['POST'])
@admin_required
def admin_roles_crear():

    nombre = request.form.get('nombre', '').strip()
    descripcion = request.form.get('descripcion', '').strip()

    if not nombre:

        return redirect(
            url_for(
                'admin_roles',
                error='El nombre del rol es obligatorio.'
            )
        )

    if len(nombre) > 100:

        return redirect(
            url_for(
                'admin_roles',
                error='El nombre del rol no puede superar los 100 caracteres.'
            )
        )

    exito, mensaje = crear_rol(
        nombre,
        descripcion
    )

    if exito:

        return redirect(
            url_for(
                'admin_roles',
                success='creado'
            )
        )

    return redirect(
        url_for(
            'admin_roles',
            error=mensaje
        )
    )


@app.route('/admin/roles/editar/<int:id_rol>', methods=['POST'])
@admin_required
def admin_roles_editar(id_rol):

    nombre = request.form.get('nombre', '').strip()
    descripcion = request.form.get('descripcion', '').strip()

    if not nombre:

        return redirect(
            url_for(
                'admin_roles',
                error='El nombre del rol es obligatorio.'
            )
        )

    if len(nombre) > 100:

        return redirect(
            url_for(
                'admin_roles',
                error='El nombre del rol no puede superar los 100 caracteres.'
            )
        )

    exito, mensaje = editar_rol(
        id_rol,
        nombre,
        descripcion
    )

    if exito:

        return redirect(
            url_for(
                'admin_roles',
                success='editado'
            )
        )

    return redirect(
        url_for(
            'admin_roles',
            error=mensaje
        )
    )


@app.route('/admin/roles/eliminar/<int:id_rol>', methods=['POST'])
@admin_required
def admin_roles_eliminar(id_rol):

    exito, mensaje = eliminar_rol(id_rol)

    if exito:

        return redirect(
            url_for(
                'admin_roles',
                success='eliminado'
            )
        )

    return redirect(
        url_for(
            'admin_roles',
            error=mensaje
        )
    )


@app.route(
    '/admin/roles/permisos/<int:id_rol>',
    methods=['POST']
)
@admin_required
def admin_roles_permisos(id_rol):

    permisos = request.form.getlist('permisos')

    exito, mensaje = guardar_permisos_rol(
        id_rol,
        permisos
    )

    if exito:

        return redirect(
            url_for(
                'admin_roles',
                success='permisos'
            )
        )

    return redirect(
        url_for(
            'admin_roles',
            error=mensaje
        )
    )


# gestion de grupos y secciones

@app.route('/admin/grupos', methods=['GET'])
@permission_required('grupos.ver')
def admin_grupos():

    grupos = obtener_grupos()
    docentes = obtener_docentes()

    return render_template(
        'admin/grupos.html',
        grupos=grupos,
        docentes=docentes,
        puede_editar=True,
        puede_eliminar=True
    )


@app.route('/admin/grupos/nuevo', methods=['GET', 'POST'])
@permission_required('grupos.crear')
def admin_grupos_nuevo():

    docentes = obtener_docentes()

    if request.method == 'POST':

        nivel = request.form.get('nivel', '').strip()
        seccion = request.form.get('seccion', '').strip()
        anio_lectivo = request.form.get('anio_lectivo', '').strip()
        id_docente_guia = request.form.get('id_docente_guia', '').strip()

        exito, mensaje = crear_grupo(
            nivel,
            seccion,
            anio_lectivo,
            id_docente_guia
        )

        if exito:

            return redirect(
                url_for(
                    'admin_grupos',
                    success='creado'
                )
            )

        return redirect(
            url_for(
                'admin_grupos',
                error=mensaje
            )
        )

    return render_template(
        'admin/grupo_form.html',
        docentes=docentes
    )


@app.route('/admin/grupos/editar/<int:id_grupo>', methods=['POST'])
@permission_required('grupos.editar')
def admin_grupos_editar(id_grupo):

    nivel = request.form.get('nivel', '').strip()
    seccion = request.form.get('seccion', '').strip()
    anio_lectivo = request.form.get('anio_lectivo', '').strip()
    id_docente_guia = request.form.get('id_docente_guia', '').strip()

    exito, mensaje = editar_grupo(
        id_grupo,
        nivel,
        seccion,
        anio_lectivo,
        id_docente_guia
    )

    if exito:

        return redirect(
            url_for(
                'admin_grupos',
                success='editado'
            )
        )

    return redirect(
        url_for(
            'admin_grupos',
            error=mensaje
        )
    )


@app.route('/admin/grupos/eliminar/<int:id_grupo>', methods=['POST'])
@permission_required('grupos.eliminar')
def admin_grupos_eliminar(id_grupo):

    exito, mensaje = eliminar_grupo(id_grupo)

    if exito:

        return redirect(
            url_for(
                'admin_grupos',
                success='eliminado'
            )
        )

    return redirect(
        url_for(
            'admin_grupos',
            error=mensaje
        )
    )


# detalle del grupo

@app.route('/admin/grupos/<int:id_grupo>', methods=['GET'])
@permission_required('grupos.ver')
def admin_grupos_detalle(id_grupo):

    grupo, estudiantes, docentes = obtener_detalle_grupo(id_grupo)

    if grupo is None:
        return redirect(
            url_for(
                'admin_grupos',
                error='El grupo no existe.'
            )
        )

    disponibles = obtener_estudiantes_disponibles(id_grupo)

    otros_grupos = [
        g for g in obtener_grupos()
        if g['id_grupo'] != id_grupo
        and g['anio_lectivo'] == grupo['anio_lectivo']
    ]

    return render_template(
        'admin/grupo_detalle.html',
        grupo=grupo,
        estudiantes=estudiantes,
        docentes=docentes,
        disponibles=disponibles,
        otros_grupos=otros_grupos,
        docentes_disponibles=obtener_docentes(),
        materias=obtener_materias(),
        puede_editar=True
    )


# asignar y mover estudiantes entre grupos

@app.route(
    '/admin/grupos/<int:id_grupo>/estudiantes/asignar',
    methods=['POST']
)
@permission_required('grupos.editar')
def admin_grupos_asignar_estudiante(id_grupo):

    id_estudiante = request.form.get('id_estudiante', '').strip()

    if not id_estudiante:

        return redirect(
            url_for(
                'admin_grupos_detalle',
                id_grupo=id_grupo,
                error='Selecciona un estudiante.'
            )
        )

    exito, mensaje = asignar_estudiante_a_grupo(
        id_estudiante,
        id_grupo
    )

    clave = 'success' if exito else 'error'

    return redirect(
        url_for(
            'admin_grupos_detalle',
            id_grupo=id_grupo,
            **{clave: mensaje}
        )
    )


@app.route('/admin/estudiantes/<int:id_estudiante>/mover', methods=['POST'])
@permission_required('grupos.editar')
def admin_estudiante_mover(id_estudiante):

    id_origen = request.form.get('id_grupo_origen', '').strip()
    id_destino = request.form.get('id_grupo_destino', '').strip()

    if not id_destino:

        return redirect(
            url_for(
                'admin_grupos_detalle',
                id_grupo=id_origen,
                error='Selecciona el grupo de destino.'
            )
        )

    exito, mensaje = asignar_estudiante_a_grupo(
        id_estudiante,
        id_destino
    )

    clave = 'success' if exito else 'error'

    return redirect(
        url_for(
            'admin_grupos_detalle',
            id_grupo=id_origen,
            **{clave: mensaje}
        )
    )


# asignar y quitar docentes de grupos

@app.route(
    '/admin/grupos/<int:id_grupo>/docentes/asignar',
    methods=['POST']
)
@permission_required('grupos.editar')
def admin_grupos_asignar_docente(id_grupo):

    id_docente = request.form.get('id_docente', '').strip()
    id_materia = request.form.get('id_materia', '').strip()

    if not id_docente or not id_materia:

        return redirect(
            url_for(
                'admin_grupos_detalle',
                id_grupo=id_grupo,
                error='Selecciona un docente y una materia.'
            )
        )

    exito, mensaje = asignar_docente_a_grupo(
        id_docente,
        id_materia,
        id_grupo
    )

    clave = 'success' if exito else 'error'

    return redirect(
        url_for(
            'admin_grupos_detalle',
            id_grupo=id_grupo,
            **{clave: mensaje}
        )
    )


@app.route(
    '/admin/grupos/<int:id_grupo>/docentes/quitar/<int:id_asignacion>',
    methods=['POST']
)
@permission_required('grupos.editar')
def admin_grupos_quitar_docente(id_grupo, id_asignacion):

    exito, mensaje = quitar_docente_de_grupo(
        id_asignacion,
        id_grupo
    )

    clave = 'success' if exito else 'error'

    return redirect(
        url_for(
            'admin_grupos_detalle',
            id_grupo=id_grupo,
            **{clave: mensaje}
        )
    )


# generar reportes

def _filtros_reporte():

    return {
        "tipo": request.args.get("tipo", "asistencia"),
        "id_grupo": request.args.get("grupo") or None,
        "id_periodo": request.args.get("periodo") or None,
        "desde": request.args.get("desde") or None,
        "hasta": request.args.get("hasta") or None,
    }


@app.route('/admin/reportes', methods=['GET'])
@admin_required
def admin_reportes():

    f = _filtros_reporte()

    titulo, columnas, filas = generar_reporte(
        f["tipo"],
        f["id_grupo"],
        f["id_periodo"],
        f["desde"],
        f["hasta"]
    )

    return render_template(
        'admin/reportes.html',
        tipos=TIPOS,
        filtros=f,
        grupos=obtener_grupos(),
        periodos=obtener_periodos(),
        titulo=titulo,
        columnas=columnas,
        filas=filas
    )


# exportar reportes

@app.route('/admin/reportes/exportar/<formato>', methods=['GET'])
@admin_required
def admin_reportes_exportar(formato):

    f = _filtros_reporte()

    titulo, columnas, filas = generar_reporte(
        f["tipo"],
        f["id_grupo"],
        f["id_periodo"],
        f["desde"],
        f["hasta"]
    )

    if not filas:

        return redirect(
            url_for(
                'admin_reportes',
                error='No hay datos para exportar.'
            )
        )

    nombre = f"{f['tipo']}_{datetime.now():%Y%m%d_%H%M}"

    if formato == 'csv':

        return send_file(
            exportar_csv(titulo, columnas, filas),
            as_attachment=True,
            download_name=f"{nombre}.csv",
            mimetype="text/csv"
        )

    return redirect(
        url_for(
            'admin_reportes',
            error='Formato de exportación no válido.'
        )
    )


# lista de estudiantes por grupo

@app.route('/admin/estudiantes-grupo', methods=['GET'])
@admin_required
def admin_estudiantes_grupo():

    grupos = obtener_grupos()

    id_grupo = request.args.get('grupo', '').strip()

    grupo_sel = None
    estudiantes = []

    if id_grupo.isdigit():

        grupo_sel = next(
            (
                g for g in grupos
                if g['id_grupo'] == int(id_grupo)
            ),
            None
        )

        if grupo_sel:
            estudiantes = obtener_estudiantes_por_grupo(
                int(id_grupo)
            )

    return render_template(
        'admin/estudiantes_grupo.html',
        grupos=grupos,
        grupo_sel=grupo_sel,
        estudiantes=estudiantes
    )


# consultar y actualizar docentes

@app.route('/admin/docentes', methods=['GET'])
@admin_required
def admin_docentes():

    return render_template(
        'admin/docentes.html',
        docentes=obtener_lista_docentes(),
        materias=obtener_materias(),
        grupos=obtener_grupos()
    )


@app.route('/admin/docentes/nuevo', methods=['POST'])
@admin_required
def admin_docentes_nuevo():

    exito, mensaje = registrar_docente(
        request.form.get('nombre'),
        request.form.get('apellido1'),
        request.form.get('apellido2'),
        request.form.get('correo'),
        request.form.get('telefono'),
        request.form.get('contrasena'),
        request.form.get('especialidad'),
        request.form.get('id_materia'),
        request.form.get('id_grupo')
    )

    clave = 'success' if exito else 'error'

    return redirect(
        url_for(
            'admin_docentes',
            **{clave: mensaje}
        )
    )


@app.route('/admin/docentes/editar/<int:id_docente>', methods=['POST'])
@admin_required
def admin_docentes_editar(id_docente):

    exito, mensaje = actualizar_docente(
        id_docente,
        request.form.get('nombre'),
        request.form.get('apellido1'),
        request.form.get('apellido2'),
        request.form.get('telefono'),
        request.form.get('especialidad')
    )

    clave = 'success' if exito else 'error'

    return redirect(
        url_for(
            'admin_docentes',
            **{clave: mensaje}
        )
    )


# epf-04-01 epf-04-02 registro y consulta de estudiantes

@app.route('/admin/estudiantes/registro', methods=['GET', 'POST'])
@admin_required
def admin_estudiantes_registro():

    if request.method == 'POST':

        exito, mensaje = registrar_estudiante(
            request.form.get('nombre'),
            request.form.get('apellido1'),
            request.form.get('apellido2'),
            request.form.get('correo'),
            request.form.get('telefono'),
            request.form.get('contrasena'),
            request.form.get('fecha_nacimiento'),
            request.form.get('id_grupo')
        )

        flash(
            mensaje,
            'success' if exito else 'danger'
        )

        return redirect(
            url_for('admin_estudiantes_registro')
        )

    return render_template(
        'admin/estudiantes.html',
        estudiantes=obtener_estudiantes_registrados(),
        grupos=obtener_grupos_para_estudiantes(),
        hoy=datetime.now().date().isoformat()
    )


@app.route(
    '/admin/estudiantes/<int:id_estudiante>/actualizar',
    methods=['POST']
)
@admin_required
def admin_estudiante_actualizar(id_estudiante):

    exito, mensaje = actualizar_estudiante(
        id_estudiante,
        request.form.get('nombre'),
        request.form.get('apellido1'),
        request.form.get('apellido2'),
        request.form.get('correo'),
        request.form.get('telefono'),
        request.form.get('fecha_nacimiento')
    )

    flash(
        mensaje,
        'success' if exito else 'danger'
    )

    return redirect(
        url_for('admin_estudiantes_registro')
    )


# vincular padres con estudiantes

@app.route('/admin/vinculos', methods=['GET'])
@admin_required
def admin_vinculos():

    return render_template(
        'admin/vinculos.html',
        padres=obtener_padres(),
        estudiantes=obtener_estudiantes_activos(),
        vinculos=obtener_vinculos(),
        parentescos=PARENTESCOS
    )


@app.route('/admin/padres/nuevo', methods=['POST'])
@admin_required
def admin_padres_nuevo():

    exito, mensaje = registrar_padre_familia(
        request.form.get('nombre'),
        request.form.get('apellido1'),
        request.form.get('apellido2'),
        request.form.get('correo'),
        request.form.get('telefono'),
        request.form.get('contrasena')
    )

    clave = 'success' if exito else 'error'

    return redirect(
        url_for(
            'admin_vinculos',
            **{clave: mensaje}
        )
    )


@app.route('/admin/vinculos/nuevo', methods=['POST'])
@admin_required
def admin_vinculos_nuevo():

    exito, mensaje = crear_vinculo(
        request.form.get('id_padre'),
        request.form.get('id_estudiante'),
        request.form.get('parentesco')
    )

    clave = 'success' if exito else 'error'

    return redirect(
        url_for(
            'admin_vinculos',
            **{clave: mensaje}
        )
    )


@app.route('/admin/vinculos/eliminar/<int:id_vinculo>', methods=['POST'])
@admin_required
def admin_vinculos_eliminar(id_vinculo):

    exito, mensaje = eliminar_vinculo(id_vinculo)

    clave = 'success' if exito else 'error'

    return redirect(
        url_for(
            'admin_vinculos',
            **{clave: mensaje}
        )
    )


@app.route('/admin/asistencia', methods=['GET', 'POST'])
@permission_required('asistencia.registrar')
def admin_asistencia():

    if request.method == 'POST':
        id_grupo = request.form.get('id_grupo', '')
        fecha = request.form.get('fecha', '')

        exito, mensaje = guardar_asistencia_diaria(
            id_grupo,
            fecha,
            session.get('id_usuario'),
            request.form
        )

        flash(
            mensaje,
            'success' if exito else 'danger'
        )

        return redirect(
            url_for(
                'admin_asistencia',
                grupo=id_grupo,
                fecha=fecha
            )
        )

    fecha = (
        request.args.get('fecha')
        or datetime.now().date().isoformat()
    )

    try:
        datetime.strptime(fecha, '%Y-%m-%d')
    except ValueError:
        fecha = datetime.now().date().isoformat()

    id_grupo = request.args.get('grupo', type=int)

    estudiantes = []

    if id_grupo:
        estudiantes = obtener_estudiantes_grupo(
            id_grupo,
            fecha
        )

    return render_template(
        'admin/asistencia.html',
        grupos=obtener_grupos_asistencia(),
        id_grupo=id_grupo,
        fecha_seleccionada=fecha,
        hoy=datetime.now().date().isoformat(),
        estudiantes=estudiantes,
        estados=ESTADOS_ASISTENCIA
    )

@app.route('/admin/asistencia/historial', methods=['GET'])
@permission_required('asistencia.consultar')
def admin_asistencia_historial():

    estudiantes = obtener_estudiantes_para_historial()

    id_estudiante_param = request.args.get(
        'estudiante',
        ''
    ).strip()

    estudiante_seleccionado = None
    historial = []

    if id_estudiante_param:

        if id_estudiante_param.isdigit():

            id_estudiante = int(id_estudiante_param)

            estudiante_seleccionado = next(
                (
                    estudiante
                    for estudiante in estudiantes
                    if estudiante['id_estudiante'] == id_estudiante
                ),
                None
            )

            if estudiante_seleccionado:
                historial = obtener_historial_asistencia_estudiante(
                    id_estudiante
                )
            else:
                flash(
                    'El estudiante seleccionado no existe.',
                    'danger'
                )

        else:
            flash(
                'Selecciona un estudiante válido.',
                'danger'
            )

    return render_template(
        'admin/asistencia_historial.html',
        estudiantes=estudiantes,
        id_estudiante_seleccionado=id_estudiante_param,
        estudiante_seleccionado=estudiante_seleccionado,
        historial=historial,
        puede_editar_asistencia=usuario_tiene_permiso(
            session.get('id_usuario'),
            'asistencia.editar'
        )
    )

@app.route(
    '/admin/asistencia/editar/<int:id_asistencia>',
    methods=['GET', 'POST']
)
@permission_required('asistencia.editar')
def admin_asistencia_editar(id_asistencia):

    registro = obtener_asistencia_por_id(id_asistencia)

    if not registro:
        flash(
            'El registro de asistencia no existe.',
            'danger'
        )

        return redirect(
            url_for('admin_asistencia_historial')
        )

    fecha_formulario = None
    estado_formulario = None
    observacion_formulario = None

    if request.method == 'POST':

        fecha_formulario = request.form.get('fecha', '')
        estado_formulario = request.form.get('estado', '')
        observacion_formulario = request.form.get(
            'observacion',
            ''
        )

        exito, mensaje = actualizar_registro_asistencia(
            id_asistencia,
            fecha_formulario,
            estado_formulario,
            observacion_formulario
        )

        if exito:
            flash(mensaje, 'success')

            return redirect(
                url_for(
                    'admin_asistencia_historial',
                    estudiante=registro['id_estudiante']
                )
            )

        flash(mensaje, 'danger')

    return render_template(
        'admin/asistencia_editar.html',
        registro=registro,
        estados=ESTADOS_ASISTENCIA,
        hoy=datetime.now().date().isoformat(),
        fecha_formulario=fecha_formulario,
        estado_formulario=estado_formulario,
        observacion_formulario=observacion_formulario
    )

@app.route('/mi-asistencia', methods=['GET'])
def estudiante_mi_asistencia():

    if 'id_usuario' not in session:
        return redirect(url_for('login'))

    if session.get('rol_usuario') != 'Estudiante':
        flash(
            'Esta pantalla está disponible para estudiantes.',
            'danger'
        )
        return redirect(url_for('dashboard'))

    estudiante = obtener_estudiante_por_usuario(
        session.get('id_usuario')
    )

    if not estudiante:
        flash(
            'No se encontró un expediente de estudiante activo.',
            'danger'
        )

        return render_template(
            'admin/mi_asistencia.html',
            estudiante=None,
            historial=[],
            resumen={
                'total': 0,
                'presente': 0,
                'ausente': 0,
                'tardanza': 0,
                'justificado': 0
            }
        )

    historial = obtener_historial_asistencia_estudiante(
        estudiante['id_estudiante']
    )

    resumen = {
        'total': len(historial),
        'presente': sum(
            1 for registro in historial
            if registro['estado'] == 'presente'
        ),
        'ausente': sum(
            1 for registro in historial
            if registro['estado'] == 'ausente'
        ),
        'tardanza': sum(
            1 for registro in historial
            if registro['estado'] == 'tardanza'
        ),
        'justificado': sum(
            1 for registro in historial
            if registro['estado'] == 'justificado'
        )
    }

    return render_template(
        'admin/mi_asistencia.html',
        estudiante=estudiante,
        historial=historial,
        resumen=resumen
    )

@app.route('/admin/asistencia/reportes', methods=['GET'])
@admin_required
def admin_asistencia_reportes():

    tipo = request.args.get('tipo', 'grupo').strip()
    id_grupo = request.args.get('grupo', '').strip()
    id_estudiante = request.args.get('estudiante', '').strip()
    desde = request.args.get('desde', '').strip()
    hasta = request.args.get('hasta', '').strip()

    filtros = {
        'tipo': tipo,
        'grupo': id_grupo,
        'estudiante': id_estudiante,
        'desde': desde,
        'hasta': hasta
    }

    filas = []
    resumen = {
        'total': 0,
        'presente': 0,
        'ausente': 0,
        'tardanza': 0,
        'justificado': 0,
        'porcentaje': 0
    }

    error_reporte = None
    consulta_realizada = False

    hay_seleccion = (
        (tipo == 'grupo' and id_grupo)
        or (tipo == 'estudiante' and id_estudiante)
    )

    if hay_seleccion:

        consulta_realizada = True

        exito, mensaje, filas, resumen = consultar_reporte_asistencia(
            tipo,
            id_grupo,
            id_estudiante,
            desde,
            hasta
        )

        if not exito:
            error_reporte = mensaje

    return render_template(
        'admin/asistencia_reportes.html',
        grupos=obtener_grupos_asistencia(),
        estudiantes=obtener_estudiantes_para_historial(),
        filtros=filtros,
        filas=filas,
        resumen=resumen,
        error_reporte=error_reporte,
        consulta_realizada=consulta_realizada
    )

@app.route('/admin/tareas', methods=['GET', 'POST'])
@teacher_required
def admin_tareas():
    return tasks_view()

@app.route('/admin/tareas/edit', methods=['POST'])
@teacher_required
def edit_task():
    from controllers.task_controller import edit_task_logic
    return edit_task_logic()

@app.route('/admin/tareas/delete/<int:id_tarea>', methods=['GET'])
@teacher_required
def delete_task(id_tarea):
    from controllers.task_controller import delete_task_logic
    return delete_task_logic(id_tarea)


@app.route('/estudiante/tareas', methods=['GET'])
def estudiante_tareas():
    return student_tasks_view()

@app.route('/estudiante/tareas/ver/<int:id_tarea>', methods=['GET'])
def estudiante_ver_tarea(id_tarea):
    return student_view_task_logic(id_tarea)

@app.route('/estudiante/tareas/entregar', methods=['POST'])
def estudiante_entregar_tarea():
    return student_submit_task_logic()

@app.route('/estudiante/tareas/eliminar/<int:id_tarea>', methods=['GET'])
def estudiante_eliminar_tarea(id_tarea):
    return student_delete_submission_logic(id_tarea)

@app.route('/admin/tareas/revision/<int:id_tarea>', methods=['GET'])
@teacher_required
def admin_tareas_revision(id_tarea):
    return view_submissions_view(id_tarea)

@app.route('/uploads/tareas/<filename>')
def descargar_archivo_tarea(filename):
    base_dir = os.path.dirname(__file__)
    ruta_entregas = os.path.join(base_dir, 'uploads', 'tareas')
    return send_from_directory(ruta_entregas, filename, as_attachment=True)

@app.route('/padre/tareas', methods=['GET'])
def padre_tareas():
    return parent_tasks_view()

@app.route('/admin/tareas/calificar', methods=['POST'])
@teacher_required
def guardar_calificacion():
    return save_grade_logic()

# ============================================================
# EPF-08-01 / 08-02 - REGISTRAR Y EDITAR CALIFICACIONES
# ============================================================

@app.route('/admin/calificaciones', methods=['GET'])
@admin_required
def admin_calificaciones():

    grupo = request.args.get('grupo', '').strip()
    materia = request.args.get('materia', '').strip()
    periodo = request.args.get('periodo', '').strip()

    estudiantes = []
    listo = grupo.isdigit() and materia.isdigit() and periodo.isdigit()

    if listo:
        estudiantes = obtener_notas_grupo(int(grupo), int(materia), int(periodo))

    return render_template(
        'admin/calificaciones.html',
        grupos=obtener_grupos(),
        materias=obtener_materias_catalogo(),
        periodos=obtener_periodos_catalogo(),
        sel={'grupo': grupo, 'materia': materia, 'periodo': periodo},
        listo=listo,
        estudiantes=estudiantes
    )


@app.route('/admin/calificaciones/guardar', methods=['POST'])
@admin_required
def admin_calificaciones_guardar():

    grupo = request.form.get('grupo', '')
    materia = request.form.get('materia', '')
    periodo = request.form.get('periodo', '')

    notas = {
        clave.split('_', 1)[1]: valor
        for clave, valor in request.form.items()
        if clave.startswith('nota_')
    }

    exito, mensaje = guardar_notas(grupo, materia, periodo, notas)

    clave = 'success' if exito else 'error'

    return redirect(url_for(
        'admin_calificaciones',
        grupo=grupo, materia=materia, periodo=periodo,
        **{clave: mensaje}
    ))
# ============================================================
# EPF-08-03 - CALIFICACIONES POR PERIODO
# ============================================================

@app.route('/admin/calificaciones/periodo', methods=['GET'])
@admin_required
def admin_calificaciones_periodo():

    grupo = request.args.get('grupo', '').strip()
    periodo = request.args.get('periodo', '').strip()

    materias = []
    filas = []
    listo = grupo.isdigit() and periodo.isdigit()

    if listo:
        materias, filas = obtener_calificaciones_periodo(int(grupo), int(periodo))

    return render_template(
        'admin/calificaciones_periodo.html',
        grupos=obtener_grupos(),
        periodos=obtener_periodos_catalogo(),
        sel={'grupo': grupo, 'periodo': periodo},
        listo=listo,
        materias=materias,
        filas=filas
    )
# ============================================================
# EPF-08-04 - HISTORIAL DE CALIFICACIONES
# ============================================================

@app.route('/admin/calificaciones/historial', methods=['GET'])
@admin_required
def admin_calificaciones_historial():

    id_est = request.args.get('estudiante', '').strip()

    estudiante = None
    periodos = []
    general = None
    buscado = id_est.isdigit()

    if buscado:
        estudiante, periodos, general = obtener_historial_calificaciones(int(id_est))

    return render_template(
        'admin/calificaciones_historial.html',
        estudiantes=obtener_estudiantes_con_grupo(),
        sel=id_est,
        buscado=buscado,
        estudiante=estudiante,
        periodos=periodos,
        general=general
    )
# ============================================================
# EPF-08-07 - REPORTES DE CALIFICACIONES
# ============================================================

def _filtros_calificaciones():
    return {
        "grupo": request.args.get("grupo", "").strip(),
        "materia": request.args.get("materia", "").strip(),
        "periodo": request.args.get("periodo", "").strip(),
        "estudiante": request.args.get("estudiante", "").strip(),
    }


def _a_entero(valor):
    return int(valor) if valor.isdigit() else None


@app.route('/admin/calificaciones/reporte', methods=['GET'])
@admin_required
def admin_calificaciones_reporte():

    f = _filtros_calificaciones()

    columnas, filas, promedio = generar_reporte_calificaciones(
        _a_entero(f["grupo"]), _a_entero(f["materia"]),
        _a_entero(f["periodo"]), _a_entero(f["estudiante"])
    )

    return render_template(
        'admin/calificaciones_reporte.html',
        grupos=obtener_grupos(),
        materias=obtener_materias_catalogo(),
        periodos=obtener_periodos_catalogo(),
        estudiantes=obtener_estudiantes_con_grupo(),
        sel=f,
        columnas=columnas,
        filas=filas,
        promedio=promedio
    )


@app.route('/admin/calificaciones/reporte/exportar', methods=['GET'])
@admin_required
def admin_calificaciones_reporte_exportar():

    f = _filtros_calificaciones()

    columnas, filas, promedio = generar_reporte_calificaciones(
        _a_entero(f["grupo"]), _a_entero(f["materia"]),
        _a_entero(f["periodo"]), _a_entero(f["estudiante"])
    )

    if not filas:
        return redirect(url_for('admin_calificaciones_reporte',
                                error='No hay datos para exportar.'))

    return send_file(
        exportar_calificaciones_csv(columnas, filas, promedio),
        as_attachment=True,
        download_name=f"calificaciones_{datetime.now():%Y%m%d_%H%M}.csv",
        mimetype="text/csv"
    )

@app.route('/estudiante/calificaciones', methods=['GET'])
def estudiante_calificaciones():

    if 'id_usuario' not in session:
        return redirect(url_for('login'))

    if session.get('rol_usuario') != 'Estudiante':
        return redirect(url_for('dashboard'))

    id_est = obtener_id_estudiante_por_usuario(session['id_usuario'])

    bloques = []

    if id_est:
        estudiante, periodos, general = obtener_historial_calificaciones(id_est)
        if estudiante:
            bloques.append({'estudiante': estudiante, 'periodos': periodos, 'general': general})

    return render_template(
        'admin/calificaciones_consulta.html',
        titulo='Mis calificaciones',
        kicker='EPF-08-05',
        bloques=bloques
    )


@app.route('/padre/calificaciones', methods=['GET'])
def padre_calificaciones():

    if 'id_usuario' not in session:
        return redirect(url_for('login'))

    if session.get('rol_usuario') != 'Padre de Familia':
        return redirect(url_for('dashboard'))

    bloques = []

    for h in obtener_hijos_de_usuario(session['id_usuario']):
        estudiante, periodos, general = obtener_historial_calificaciones(h['id_estudiante'])
        if estudiante:
            bloques.append({'estudiante': estudiante, 'periodos': periodos, 'general': general})

    return render_template(
        'admin/calificaciones_consulta.html',
        titulo='Calificaciones de mis hijos',
        kicker='EPF-08-06',
        bloques=bloques
    )

#10-01

@app.route('/admin/asistencia/mis-hijos')
def padre_asistencia_hijos():
    if 'id_usuario' not in session or session.get('rol_usuario') != 'Padre de Familia':
        flash('Acceso denegado: Sección exclusiva para padres de familia.', 'danger')
        return redirect(url_for('dashboard'))

    hijos = obtener_hijos_por_padre_usuario(session['id_usuario'])
    hijo_seleccionado = None
    historial = []
    resumen = {
        "total": 0,
        "presente": 0,
        "ausente": 0,
        "tardanza": 0,
        "justificado": 0
    }

    if hijos:
        id_hijo_param = request.args.get('id_estudiante', type=int)
        for h in hijos:
            if h['id_estudiante'] == id_hijo_param:
                hijo_seleccionado = h
                break
        if not hijo_seleccionado:
            hijo_seleccionado = next(iter(hijos))

        historial = obtener_historial_asistencia_estudiante(hijo_seleccionado['id_estudiante'])
        resumen["total"] = len(historial)
        for reg in historial:
            estado = reg.get("estado")
            if estado in resumen:
                resumen[estado] += 1

    return render_template(
        'admin/padre_asistencia.html',
        hijos=hijos,
        hijo_seleccionado=hijo_seleccionado,
        historial=historial,
        resumen=resumen
    )


#10-02

@app.route('/admin/informacion-academica/mis-hijos')
def padre_info_academica_hijos():
    if 'id_usuario' not in session or session.get('rol_usuario') != 'Padre de Familia':
        flash('Acceso denegado: Sección exclusiva para padres de familia.', 'danger')
        return redirect(url_for('dashboard'))

    hijos = obtener_hijos_por_padre_usuario(session['id_usuario'])
    hijo_seleccionado = None
    resumen_academico = None

    if hijos:
        id_hijo_param = request.args.get('id_estudiante', type=int)
        for h in hijos:
            if h['id_estudiante'] == id_hijo_param:
                hijo_seleccionado = h
                break
        if not hijo_seleccionado:
            hijo_seleccionado = next(iter(hijos))

        resumen_academico = obtener_resumen_academico_hijo(hijo_seleccionado['id_estudiante'])

    return render_template(
        'admin/padre_info_academica.html',
        hijos=hijos,
        hijo_seleccionado=hijo_seleccionado,
        resumen=resumen_academico
    )


# EPF-11-01 & EPF-11-02

@app.route('/admin/calendario', methods=['GET', 'POST'])
def admin_calendario():
    if 'id_usuario' not in session:
        flash('Debes iniciar sesión para acceder al calendario.', 'warning')
        return redirect(url_for('login'))

    rol = session.get('rol_usuario')
    puede_gestionar = (rol == 'Administrador')

    if request.method == 'POST':
        if not puede_gestionar:
            flash('No tienes permiso para gestionar eventos del calendario.', 'danger')
            return redirect(url_for('admin_calendario'))

        accion = request.form.get('accion')

        if accion == 'crear':
            exito, msg = crear_evento_calendario(
                session['id_usuario'],
                request.form.get('titulo'),
                request.form.get('descripcion'),
                request.form.get('fecha'),
                request.form.get('alcance'),
                request.form.get('id_grupo')
            )
            flash(msg, 'success' if exito else 'danger')

        elif accion == 'editar':
            exito, msg = actualizar_evento_calendario(
                request.form.get('id_evento'),
                request.form.get('titulo'),
                request.form.get('descripcion'),
                request.form.get('fecha'),
                request.form.get('alcance'),
                request.form.get('id_grupo')
            )
            flash(msg, 'success' if exito else 'danger')

        elif accion == 'eliminar':
            exito, msg = eliminar_evento_calendario(request.form.get('id_evento'))
            flash(msg, 'success' if exito else 'danger')

        return redirect(url_for('admin_calendario'))

    mes_filtro = request.args.get('mes', '').strip()
    alcance_filtro = request.args.get('alcance', '').strip()

    eventos = obtener_eventos_para_usuario(
        session['id_usuario'],
        rol,
        mes=mes_filtro or None,
        alcance_filtro=alcance_filtro or None
    )
    grupos = obtener_grupos_activos() if puede_gestionar else []

    return render_template(
        'admin/calendario.html',
        eventos=eventos,
        grupos=grupos,
        puede_gestionar=puede_gestionar,
        mes_filtro=mes_filtro,
        alcance_filtro=alcance_filtro
    )
# ============================================================
# EPF-11-06 - CALENDARIO ESCOLAR
# ============================================================

@app.route('/calendario/escolar', methods=['GET'])
def calendario_escolar():

    if 'id_usuario' not in session:
        return redirect(url_for('login'))

    anio = request.args.get('anio', '').strip()
    mes = request.args.get('mes', '').strip()

    bloques = obtener_calendario_escolar(
        int(anio) if anio.isdigit() else None,
        int(mes) if mes.isdigit() and 1 <= int(mes) <= 12 else None
    )

    return render_template(
        'admin/calendario_escolar.html',
        bloques=bloques,
        anios=obtener_anios_calendario(),
        meses=MESES,
        sel={'anio': anio, 'mes': mes}
    )
# ============================================================
# EPF-11-05 - EVENTOS DEL GRUPO (ESTUDIANTE)
# ============================================================

@app.route('/estudiante/calendario', methods=['GET'])
def estudiante_calendario():

    if 'id_usuario' not in session:
        return redirect(url_for('login'))

    if session.get('rol_usuario') != 'Estudiante':
        return redirect(url_for('dashboard'))

    grupo = obtener_grupo_de_usuario_estudiante(session['id_usuario'])

    eventos = obtener_eventos_de_grupos([grupo['id_grupo']] if grupo else [])

    return render_template(
        'admin/calendario_grupo.html',
        titulo='Eventos de mi grupo',
        kicker='EPF-11-05',
        subtitulo=f"Grupo {grupo['nombre']}" if grupo else "No se encontró tu grupo",
        eventos=eventos
    )


# ============================================================
# EPF-11-05 - EVENTOS DEL GRUPO DE LOS HIJOS (PADRE)
# ============================================================

@app.route('/padre/calendario', methods=['GET'])
def padre_calendario():

    if 'id_usuario' not in session:
        return redirect(url_for('login'))

    if session.get('rol_usuario') != 'Padre de Familia':
        return redirect(url_for('dashboard'))

    grupos = obtener_grupos_de_hijos(session['id_usuario'])

    eventos = obtener_eventos_de_grupos([g['id_grupo'] for g in grupos])

    return render_template(
        'admin/calendario_grupo.html',
        titulo='Eventos de los grupos de mis hijos',
        kicker='EPF-11-05',
        subtitulo=("Grupos: " + ", ".join(g['nombre'] for g in grupos))
                  if grupos else "No tienes estudiantes vinculados",
        eventos=eventos
    )
# ============================================================
# EPF-11-04 - EVENTOS DE LOS GRUPOS ASIGNADOS (DOCENTE)
# ============================================================

@app.route('/docente/calendario', methods=['GET'])
def docente_calendario():

    if 'id_usuario' not in session:
        return redirect(url_for('login'))

    if session.get('rol_usuario') not in ('Docente', 'Administrador'):
        return redirect(url_for('dashboard'))

    grupos = obtener_grupos_de_docente(session['id_usuario'])

    eventos = obtener_eventos_de_grupos([g['id_grupo'] for g in grupos])

    return render_template(
        'admin/calendario_grupo.html',
        titulo='Eventos de mis grupos',
        kicker='EPF-11-04',
        subtitulo=("Grupos: " + ", ".join(g['nombre'] for g in grupos))
                  if grupos else "No tienes grupos asignados",
        eventos=eventos
    )
# ============================================================
# EPF-11-03 - ACTIVIDADES Y FECHAS LIMITE
# ============================================================

@app.route('/calendario/actividades', methods=['GET'])
def calendario_actividades():

    if 'id_usuario' not in session:
        return redirect(url_for('login'))

    if session.get('rol_usuario') not in ('Docente', 'Administrador'):
        return redirect(url_for('dashboard'))

    grupos = obtener_grupos_para_actividades(session['id_usuario'], session['rol_usuario'])

    return render_template(
        'admin/calendario_actividades.html',
        grupos=grupos,
        actividades=obtener_actividades([g['id_grupo'] for g in grupos])
    )


@app.route('/calendario/actividades/nueva', methods=['POST'])
def calendario_actividades_nueva():

    if 'id_usuario' not in session:
        return redirect(url_for('login'))

    if session.get('rol_usuario') not in ('Docente', 'Administrador'):
        return redirect(url_for('dashboard'))

    grupos = obtener_grupos_para_actividades(session['id_usuario'], session['rol_usuario'])

    exito, mensaje = crear_actividad(
        session['id_usuario'],
        request.form.get('titulo'),
        request.form.get('descripcion'),
        request.form.get('fecha'),
        request.form.get('id_grupo'),
        [g['id_grupo'] for g in grupos]
    )

    clave = 'success' if exito else 'error'

    return redirect(url_for('calendario_actividades', **{clave: mensaje}))
if __name__ == '__main__':
    app.run(debug=True)