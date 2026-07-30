# Portal Web de Gestión de Proveedores

Portal Web de Gestión de Proveedores es un sistema desarrollado como proyecto final de la materia **Proyecto Final** de la carrera **Analista de Sistemas** del **Instituto Argentino de Educacion secundaria y superior**.

El objetivo del proyecto es aplicar los conocimientos adquiridos durante la carrera mediante el desarrollo de una aplicación web para la gestión de proveedores, usuarios, facturas y pagos, utilizando **Python**, **Flask** y **MongoDB**, implementando una arquitectura organizada por capas y buenas prácticas de desarrollo.

---

# Objetivos del proyecto

- Desarrollar una aplicación web para la administración de proveedores.
- Aplicar una arquitectura organizada por capas (Models, Services y Routes).
- Implementar autenticación y autorización de usuarios.
- Gestionar la información mediante una base de datos NoSQL (MongoDB).
- Aplicar validaciones tanto en el servidor como en la interfaz de usuario.
- Integrar los conocimientos adquiridos durante la carrera en un proyecto funcional.

---

# Tecnologías utilizadas

- Python 3
- Flask
- MongoDB
- PyMongo
- HTML5
- CSS3
- JavaScript
- Bootstrap 5
- Visual Studio Code
- Git
- GitHub

---

# Características principales

- Arquitectura organizada por capas.
- Inicio de sesión con autenticación de usuarios.
- Gestión de proveedores.
- Gestión de usuarios.
- Gestión de facturas.
- Registro de pagos.
- Validaciones del lado del cliente y del servidor.
- Interfaz responsive para distintos dispositivos.

---

# Funcionalidades

El sistema permite:

- Registrar, modificar, consultar y eliminar proveedores.
- Administrar usuarios del sistema según su rol.
- Registrar facturas asociadas a proveedores.
- Registrar pagos de facturas.
- Consultar información de proveedores, facturas y pagos.
- Mantener la información almacenada en MongoDB.
- Validar los datos ingresados antes de ser almacenados.

---

# Arquitectura del proyecto

El sistema está organizado utilizando una arquitectura por capas para facilitar el mantenimiento y la escalabilidad del código.

```text
portal-web-proveedores/
│
├── app/
│   ├── database/
│   ├── models/
│   ├── routes/
│   ├── services/
│   ├── static/
│   ├── templates/
│   ├── utils/
│   ├── __init__.py
│   └── config.py
│
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── crear_admin.py
└── run.py
```

## Models

Contienen el acceso a la base de datos y las operaciones CRUD sobre las colecciones de MongoDB.

## Services

Implementan la lógica de negocio del sistema, desacoplando las reglas de negocio de las rutas.

## Routes

Gestionan las solicitudes HTTP, reciben las peticiones del usuario y coordinan la interacción entre la interfaz y los servicios.

## Templates

Contienen las vistas HTML que conforman la interfaz de usuario.

## Static

Incluye los archivos CSS, JavaScript e imágenes utilizadas por la aplicación.

## Database

Contiene la configuración y conexión con la base de datos MongoDB.

## Utils

Incluye funciones auxiliares utilizadas por distintos módulos del sistema.

---

# Instalación

## 1. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/portal-web-proveedores.git
```

## 2. Acceder al proyecto

```bash
cd portal-web-proveedores
```

## 3. Crear un entorno virtual

```bash
python -m venv venv
```

## 4. Activar el entorno virtual

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

## 5. Instalar las dependencias

```bash
pip install -r requirements.txt
```

## 6. Configurar las variables de entorno

Crear un archivo `.env` tomando como referencia el archivo `.env.example`.

Ejemplo:

```env
SECRET_KEY=su_secret_key
MONGO_URI=mongodb://localhost:27017/portal_proveedores
```

## 7. Ejecutar la aplicación

```bash
python run.py
```

Abrir el navegador en:

```
http://127.0.0.1:5000
```

---

# Trabajo futuro

Como posibles mejoras para futuras versiones del sistema se contemplan las siguientes funcionalidades:

- Carga de archivos PDF de facturas.
- Reportes y estadísticas.
- Exportación de información a Excel y PDF.
- Panel de indicadores (Dashboard).
- Recuperación de contraseña.
- Notificaciones por correo electrónico.
- Historial y auditoría de operaciones.
- Mejoras en la gestión de usuarios y permisos.


---

# Autor

**José Ricardo Miranda**

Proyecto desarrollado como trabajo final de la materia **Proyecto Final** de la carrera **Analista de Sistemas** del **Instituto Argentino de Educacion Secundaria y Superior (IADES)**.

---

# Licencia

Este proyecto fue desarrollado con fines exclusivamente académicos como trabajo final de la carrera Analista de Sistemas del Instituto Argentino de Educacion Secundaria y Superior (IADES).
