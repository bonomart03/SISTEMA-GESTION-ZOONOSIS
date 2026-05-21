# 🏥 Sistema de Gestión de Bienestar Animal - Zoonosis

Este es un sistema web de gestión relacional desarrollado para centralizar, registrar y hacer el seguimiento de consultas veterinarias y expedientes. La aplicación cuenta con un diseño modular optimizado para el trabajo en simultáneo de diferentes profesionales de la salud animal y áreas judiciales.

## 🚀 Características Clave

- **Fichas Relacionales Completas:** Vinculación directa entre los datos del paciente (nombre, especie, raza, edad, color, género) y los datos del tutor (nombre, dirección, contacto).
- **Acceso por Roles y Pestañas Simétricas:** Paneles independientes filtrados por área y profesional a cargo:
  - ⚖️ **Animales Judicializados** (Gestión de expedientes).
  - 🧠 **Etología** (Evaluaciones de comportamiento).
  - 🩺 **Médica Clínica** (Consultas veterinarias generales).
- **Historial Clínico Dinámico:** Permite registrar una consulta inicial y continuar la evolución del paciente sumando nuevas consultas o actualizaciones médicas sobre la misma ficha.
- **Adjuntos en la Nube:** Sistema automatizado para adjuntar documentación física, estudios o actas mediante rutas absolutas protegidas ante errores de servidor.
- **Estadísticas y Reportes Mensuales:** Panel visual dinámico que contabiliza los registros anuales y genera reportes detallados filtrados mes a mes.
- **Seguridad:** Control de sesiones mediante contraseñas encriptadas utilizando hash seguro (`werkzeug.security`).

## 🛠️ Tecnologías Utilizadas

- **Backend:** Python 3.x, Flask (Framework web)
- **Base de Datos:** SQLite / SQLAlchemy (ORM relacional)
- **Frontend:** HTML5, CSS3, JavaScript (Modals funcionales, validaciones en tiempo real y entornos adaptables a pantalla completa)
- **Despliegue:** PythonAnywhere (Entorno de producción WSGI)

## 🔧 Instalación y Ejecución Local

Si querés probar este proyecto de forma local en tu computadora, seguí estos pasos:

1. Clona el repositorio:
   ```bash
   git clone [https://github.com/TU_USUARIO/TU_REPOSITORIO.git](https://github.com/TU_USUARIO/TU_REPOSITORIO.git)
