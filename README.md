<div align="center">

# 🏫 Escuela Enrique Pinto Fernández
### Plataforma web institucional

**Educación que transforma · Futuro que construimos**

<p>
  <a href="https://epf-sistema-escolar.onrender.com/">
    <img src="https://img.shields.io/badge/Plataforma-Visitar%20sitio-173F5F?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Visitar plataforma">
  </a>
  <img src="https://img.shields.io/badge/Estado-Despliegue%20inicial-2E8B57?style=for-the-badge" alt="Despliegue inicial">
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Flask-3.1.2-000000?style=flat-square&logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/MySQL-5.7%2B-4479A1?style=flat-square&logo=mysql&logoColor=white" alt="MySQL">
  <img src="https://img.shields.io/badge/HTML5-E34F26?style=flat-square&logo=html5&logoColor=white" alt="HTML5">
  <img src="https://img.shields.io/badge/Sass-CC6699?style=flat-square&logo=sass&logoColor=white" alt="Sass">
  <img src="https://img.shields.io/badge/Bootstrap-5.3.8-7952B3?style=flat-square&logo=bootstrap&logoColor=white" alt="Bootstrap">
  <img src="https://img.shields.io/badge/CSS3-1572B6?style=flat-square&logo=css3&logoColor=white" alt="CSS3">
  <img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black" alt="JavaScript">
  <img src="https://img.shields.io/badge/Deploy-Render-46E3B7?style=flat-square&logo=render&logoColor=black" alt="Render">
</p>

</div>

---

## 📌 Tabla de contenidos

- [Acerca del proyecto](#-acerca-del-proyecto)
- [Acceso a la plataforma](#-acceso-a-la-plataforma)
- [Objetivos](#-objetivos)
- [Funcionalidades](#-funcionalidades)
- [Perfiles del sistema](#-perfiles-del-sistema)
- [Tecnologías](#-tecnologías)
- [Base de datos](#-base-de-datos)
- [Estructura del repositorio](#-estructura-del-repositorio)
- [Instalación local](#-instalación-local)
- [Configuración de variables de entorno](#-configuración-de-variables-de-entorno)
- [Compilación de SASS](#-compilación-de-sass)
- [Despliegue](#-despliegue)
- [Seguridad](#-seguridad)
- [Estado del proyecto](#-estado-del-proyecto)

---

## 📚 Acerca del proyecto

La **Plataforma Web Institucional de la Escuela Enrique Pinto Fernández** es un sistema desarrollado para centralizar procesos académicos, administrativos y de comunicación de la comunidad educativa.

La solución combina un sitio institucional con un entorno privado de acceso por perfiles. Su diseño busca ofrecer una experiencia clara, accesible y adaptable a distintos dispositivos, mientras que su arquitectura modular facilita el mantenimiento y la incorporación progresiva de nuevas funcionalidades.

El backend está desarrollado con **Python y Flask**, utiliza **MySQL** para la persistencia de información y presenta las interfaces mediante plantillas HTML, JavaScript y estilos organizados con SASS.

## 🌐 Acceso a la plataforma

<div align="center">

### [Ingresar a la plataforma EPF](https://epf-sistema-escolar.onrender.com/)

https://epf-sistema-escolar.onrender.com/

</div>

> **Acceso administrativo:** por seguridad, el correo, la contraseña y los hashes de las cuentas administrativas no se publican en este repositorio. Las credenciales deben entregarse directamente a la persona autorizada mediante un canal privado.

## 🎯 Objetivos

- Centralizar la información institucional y académica.
- Facilitar la gestión de estudiantes, docentes, grupos y familias.
- Organizar el registro y la consulta de asistencia.
- Mejorar la comunicación entre la institución, docentes y responsables familiares.
- Ofrecer acceso diferenciado según el rol y los permisos asignados.
- Proporcionar una interfaz coherente, responsive y fácil de utilizar.
- Mantener una base técnica modular que permita ampliar el sistema.

## ✨ Funcionalidades

### Gestión institucional y de usuarios

- Autenticación mediante correo y contraseña.
- Registro y administración de usuarios.
- Gestión de roles y permisos.
- Administración de estudiantes, docentes, padres de familia y personal administrativo.
- Organización de grupos, materias y periodos académicos.
- Asociación entre padres o responsables y estudiantes.
- Asignación de materias y grupos a docentes.

### Asistencia

- Registro de asistencia diaria por grupo.
- Estados de asistencia: presente, ausente, tardanza y justificado.
- Consulta del historial individual.
- Edición de registros de asistencia.
- Consulta de asistencia por parte del estudiante y de los responsables familiares.
- Reportes de asistencia por grupo y estudiante.

### Comunicados

- Creación y envío de comunicados institucionales por parte de administración.
- Envío de comunicados por docentes a responsables de estudiantes de sus grupos asignados.
- Consulta de comunicados recibidos por padres de familia.
- Registro de lectura de comunicados.
- Historial administrativo de comunicados enviados y estado de sus destinatarios.

### Tareas y actividades académicas

- Creación, edición y eliminación de tareas.
- Consulta de tareas por estudiantes.
- Registro de consultas de tareas.
- Entrega de tareas por parte de estudiantes.
- Asociación de entregas con la tarea y el estudiante correspondiente.

### Información académica y seguimiento

- Consulta de información académica de los hijos por parte de padres de familia.
- Consulta de calificaciones e historial académico.
- Reportes de notas por periodo.
- Visualización de eventos institucionales y actividades asociadas a grupos.

### Paneles y experiencia de usuario

- Dashboard administrativo con indicadores y accesos a módulos.
- Dashboard para padres de familia con información de sus hijos, actividad reciente y próximos eventos.
- Navegación que se adapta al perfil autenticado.
- Interfaz responsive con identidad visual institucional.
- Pantallas de inicio de sesión y recuperación de acceso.

> El alcance de cada pantalla depende del rol, los permisos y los módulos habilitados. El desarrollo y la validación de los diferentes paneles continúan de forma incremental.

## 👥 Perfiles del sistema

La configuración actual contempla cinco roles principales:

| Rol | Enfoque de acceso |
|---|---|
| **Administrador** | Administración general y gestión institucional. |
| **Docente** | Herramientas académicas y gestión de grupos asignados. |
| **Estudiante** | Consulta de información académica, tareas y asistencia propia. |
| **Padre de Familia** | Seguimiento de estudiantes vinculados, comunicados y actividad académica. |
| **Personal Administrativo** | Funciones administrativas según los permisos asignados. |

El sistema utiliza tablas de roles, permisos y asignaciones para controlar el acceso a las funcionalidades.

## 🧰 Tecnologías

| Área | Tecnología | Uso |
|---|---|---|
| Backend | Python 3.x | Lógica de aplicación. |
| Framework | Flask 3.1.2 | Rutas, controladores y renderizado de plantillas. |
| Base de datos | MySQL | Persistencia de información institucional. |
| Conector | mysql-connector-python 9.4.0 | Comunicación entre Flask y MySQL. |
| Configuración | python-dotenv 1.1.1 | Lectura de variables locales desde `.env`. |
| Servidor WSGI | Gunicorn | Ejecución de Flask en el entorno desplegado. |
| Frontend | HTML5, CSS y JavaScript | Estructura e interacciones de interfaz. |
| Estilos | SASS/SCSS | Organización modular de estilos. |
| Componentes | Bootstrap 5.3.8 | Maquetación responsive y componentes. |
| Iconografía | Remix Icon 4.6.0 | Iconos de interfaz. |
| Tipografía | Google Fonts | Montserrat y DM Sans. |
| Hosting | Render | Despliegue de la aplicación Flask. |

## 🗄️ Base de datos

La base de datos de producción cuenta actualmente con **23 tablas**. La estructura incluye usuarios, perfiles, información académica, asistencia, comunicados, tareas y entregas.

| Grupo | Tablas |
|---|---|
| Seguridad y acceso | `usuarios`, `roles`, `permisos`, `rol_permiso`, `recuperacion_contrasena` |
| Comunidad educativa | `estudiantes`, `docentes`, `padres`, `personal_administrativo`, `padre_estudiante` |
| Organización académica | `grupos`, `materias`, `periodos_academicos`, `docente_materia_grupo` |
| Asistencia | `asistencia`, `asistencias` |
| Comunicaciones | `comunicados`, `comunicado_destinatario` |
| Actividades y evaluación | `tareas`, `tarea_consulta`, `tarea_entregas`, `calificaciones` |
| Calendario | `eventos_calendario` |

### Datos maestros de producción

La base de producción está inicializada con:

- **5 roles** institucionales.
- **23 permisos** registrados.
- **50 asignaciones** entre roles y permisos.
- **9 materias** académicas.
- **3 periodos académicos** correspondientes al año lectivo 2026.

La estructura de producción se adaptó para ser compatible con **MySQL 5.7.44**. Para mantener el comportamiento de las fechas automáticas de matrícula e ingreso se utilizan triggers en las tablas `estudiantes` y `docentes`.

### Scripts SQL

Los scripts de estructura y evolución de la base se encuentran en `database/` y `database/migrations/`.

Entre los archivos disponibles se encuentran:

- `database/epf_sistema_escolar.sql`
- `database/004_asistencia.sql`
- `database/migrations/001_roles_sistema.sql`
- `database/migrations/002_permisos_roles.sql`
- `database/migrations/003_grupos_secciones.sql`
- `database/migrations/005_tarea_entregadas.sql`

> **Importante:** antes de ejecutar un script, verifica qué cambios ya están aplicados en la base de datos. Algunas migraciones no deben repetirse sobre una instalación existente. Realiza siempre un respaldo antes de modificar una base de producción.

## 📁 Estructura del repositorio

```text
proyecto_escuela_epf/
│
├── app.py
├── db.py
├── requerimientos.txt
├── README.md
│
├── controllers/
│   └── controladores de los módulos del sistema
│
├── database/
│   ├── epf_sistema_escolar.sql
│   ├── 004_asistencia.sql
│   └── migrations/
│       ├── 001_roles_sistema.sql
│       ├── 002_permisos_roles.sql
│       ├── 003_grupos_secciones.sql
│       └── 005_tarea_entregadas.sql
│
├── templates/
│   └── plantillas HTML y vistas Jinja2
│
└── static/
    ├── js/
    ├── sass/
    └── recursos visuales
```

*La estructura anterior es un resumen de las carpetas principales; pueden existir otros archivos y subdirectorios dentro del repositorio.*

## 💻 Instalación local

### Requisitos

- Python 3.x.
- MySQL 5.7 o compatible.
- Git.
- Node.js y npm, si se requiere compilar SASS.

### 1. Clonar el repositorio

```bash
git clone https://github.com/PabloJimenezcr/proyecto_escuela_epf.git
cd proyecto_escuela_epf
```

### 2. Crear y activar un entorno virtual

En Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias

```bash
pip install -r requerimientos.txt
```

### 4. Crear la base de datos

Crea una base MySQL local y aplica los scripts SQL que correspondan a una instalación nueva, respetando sus dependencias y el orden de las migraciones. No ejecutes de nuevo scripts de creación sobre una base que ya contiene esas tablas.

### 5. Configurar las variables de entorno

Crea un archivo `.env` en la raíz del proyecto. Utiliza los nombres de variables indicados en la siguiente sección y completa los valores de tu entorno local.

### 6. Ejecutar la aplicación

```bash
python app.py
```

Abre en el navegador la dirección local que indique Flask, habitualmente:

```text
http://127.0.0.1:5000/
```

## 🔐 Configuración de variables de entorno

La aplicación obtiene la conexión MySQL desde variables de entorno. Para desarrollo local, el archivo `.env` puede tener esta estructura:

```env
DB_HOST=127.0.0.1
DB_USER=root
DB_PASSWORD=
DB_NAME=epf_sistema_escolar
DB_PORT=3306
FLASK_SECRET_KEY=REEMPLAZAR_POR_UNA_CLAVE_ALEATORIA_SEGURA
```

Los valores son ejemplos para un entorno local. En producción deben utilizarse las credenciales y el host proporcionados por el servicio de base de datos.

**Nunca publiques el archivo `.env`, contraseñas, tokens, claves secretas ni hashes de cuentas.** Mantén `.env` fuera del control de versiones mediante `.gitignore`.

## 🎨 Compilación de SASS

Los estilos se mantienen en archivos SCSS organizados por responsabilidad. Para compilar el archivo principal, desde la raíz del proyecto ejecuta:

```bash
npx sass static/sass/style.scss static/sass/style.css
```

El archivo `style.scss` centraliza los módulos de estilos y genera la hoja CSS utilizada por las plantillas.

> Dart Sass puede mostrar advertencias de obsolescencia relacionadas con `@import` o funciones globales como `darken()`. Son advertencias de migración; conviene actualizar gradualmente la sintaxis a `@use`, `color.adjust()` y las alternativas actuales de Sass.

## 🚀 Despliegue

La aplicación se encuentra desplegada en **Render** y utiliza Gunicorn como servidor WSGI.

### Configuración utilizada

| Parámetro | Valor |
|---|---|
| Servicio | Web Service |
| Runtime | Python 3 |
| Build command | `pip install -r requerimientos.txt` |
| Start command | `gunicorn app:app --bind 0.0.0.0:$PORT` |
| Rama | `main` |

### Variables de entorno en Render

Configura las siguientes variables en el apartado **Environment** del servicio. No guardes sus valores en el repositorio.

| Variable | Descripción |
|---|---|
| `FLASK_SECRET_KEY` | Clave secreta de Flask. |
| `DB_HOST` | Host del servidor MySQL. |
| `DB_NAME` | Nombre de la base de datos. |
| `DB_USER` | Usuario MySQL de la aplicación. |
| `DB_PASSWORD` | Contraseña del usuario MySQL. |
| `DB_PORT` | Puerto MySQL, normalmente `3306`. |

### Consideraciones del plan gratuito

- El servicio puede suspenderse después de un periodo de inactividad y tardar en responder cuando vuelve a iniciarse.
- El sistema de archivos local del servicio no debe utilizarse como almacenamiento permanente para entregas o documentos.
- El envío SMTP directo por los puertos 465 y 587 no está disponible en el plan gratuito. La recuperación de contraseñas por correo requiere un proveedor compatible mediante API HTTPS u otra alternativa permitida.
- La disponibilidad, persistencia de archivos y entrega de correos deben validarse antes de utilizar la plataforma como servicio institucional de producción.

## 🛡️ Seguridad

- Las contraseñas de usuarios se almacenan mediante hashes; nunca deben guardarse en texto plano.
- Las credenciales de administración no se publican en GitHub.
- Las claves y credenciales de producción se configuran como variables privadas en Render.
- El usuario MySQL de la aplicación debe tener únicamente los privilegios necesarios sobre la base correspondiente.
- Antes de aplicar cambios al esquema, realiza un respaldo de la base de datos.
- Evita compartir capturas que expongan contraseñas, tokens o claves secretas.

## 📍 Estado del proyecto

**Despliegue inicial realizado.** La aplicación Flask está publicada en Render y la base de producción se preparó con 23 tablas y sus datos maestros.

Las siguientes tareas forman parte de la validación y evolución del entorno desplegado:

- [x] Publicación inicial de Flask en Render.
- [x] Configuración de Gunicorn.
- [x] Preparación de la estructura MySQL de producción.
- [x] Carga de roles, permisos y catálogos académicos.
- [x] Incorporación de la tabla de entregas de tareas.
- [ ] Validación integral del inicio de sesión y de los permisos en producción.
- [ ] Validación de todos los módulos y perfiles con datos de prueba controlados.
- [ ] Configuración de un proveedor de correo mediante API HTTPS.
- [ ] Configuración de almacenamiento persistente para archivos entregados.
- [ ] Conexión del dominio institucional o subdominio personalizado.

El estado de esta lista debe actualizarse conforme se completen las pruebas y configuraciones.

---

<div align="center">

### 🏫 Escuela Enrique Pinto Fernández

**Construimos el futuro desde hoy.**

[Plataforma institucional](https://epf-sistema-escolar.onrender.com/) · [Repositorio en GitHub](https://github.com/PabloJimenezcr/proyecto_escuela_epf)

</div>
