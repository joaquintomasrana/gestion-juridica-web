# Gestión Jurídica Web

Sistema web multiusuario para la gestión de expedientes de un estudio jurídico. Permite administrar causas, partes intervinientes, pasos procesales, vencimientos, honorarios, gastos y documentación adjunta. Se accede con usuario y contraseña, y los datos se almacenan de forma centralizada en la nube.

**Aplicación publicada:** https://gestion-juridica.onrender.com

## Acceso

El acceso es **solo por invitación**: no hay registro público. Las cuentas las crea el administrador desde el panel de Django (`/admin/` → Usuarios → Agregar).

> La aplicación usa planes gratuitos: si nadie la usó en los últimos minutos, **la primera visita puede tardar cerca de un minuto** en responder.

## Descripción

En un estudio jurídico, la gestión de expedientes suele resolverse con herramientas dispersas: planillas, carpetas de archivos y programas de escritorio instalados en una sola máquina. Eso ata la información a un equipo, dificulta el trabajo desde distintos lugares y no ofrece garantías sobre el resguardo de datos sensibles.

Este proyecto propone una aplicación web centralizada, accesible desde cualquier dispositivo con navegador. Cada profesional inicia sesión y opera **únicamente sobre sus propios expedientes**, y la información se guarda en una base de datos en la nube.

## Características

- **Usuarios:** inicio y cierre de sesión. Las cuentas se crean desde el admin.
- **Pantalla inicial (dashboard):** el estado del trabajo de un vistazo.
  - Expedientes en trámite.
  - Vencimientos de hoy y de los próximos 7 días, con botón para marcarlos como cumplidos.
  - Aviso si hay vencimientos sin resolver con la fecha ya pasada.
  - Expedientes con movimiento en los últimos 30 días.
- **Expedientes:** alta, consulta, modificación y baja.
  - Número único por titular.
  - Búsqueda por texto y filtro por estado. Por defecto se muestran solo los activos.
  - Listado paginado, con los expedientes de actividad más reciente primero. Cualquier cambio en un expediente o en sus datos asociados actualiza su fecha de última actualización.
- **Entidades de cada expediente**, gestionadas desde su detalle:
  - **Partes** (actor, demandado, tercero).
  - **Pasos procesales**, con observaciones extensas (por ejemplo, el texto completo de un escrito), plegables en el detalle.
  - **Vencimientos**, que se marcan como cumplidos con un clic. Su estado se distingue por color: vencido, próximo (7 días), pendiente o cumplido.
  - **Honorarios y gastos**, con totales separados por moneda (pesos y dólares).
  - **Archivos adjuntos** (PDF, documentos e imágenes de hasta 5 MB), con descarga protegida.
- **Panel de vencimientos:** todos los plazos pendientes del usuario en una sola pantalla, ordenados por fecha, con los vencidos y los próximos resaltados.
- **Interfaz editorial y responsive**, inspirada en la diagramación de los diarios: títulos con serifa, secciones separadas por filetes, diseño plano. Se usa desde la computadora o el celular.
- **Modo claro y oscuro**, con un switch en el encabezado. La elección se recuerda en el navegador y funciona sin JavaScript.

## Seguridad

El sistema maneja información alcanzada por el secreto profesional, así que la seguridad es un requisito central:

- **Aislamiento de datos por usuario.**
  - Todas las consultas filtran por el titular del expediente. Las entidades asociadas lo alcanzan a través de su expediente.
  - El titular lo asigna siempre el servidor, nunca el formulario.
- **Sin registro público.** Las cuentas las crea el administrador.
- **Bloqueo por intentos fallidos** (django-axes). Después de 5 intentos fallidos, ese usuario queda bloqueado desde esa IP durante 30 minutos, tanto en el login de la aplicación como en el del admin. El bloqueo es por usuario e IP, así que nadie puede dejar afuera al titular desde otra conexión. En producción la IP se toma del encabezado de Cloudflare, que el visitante no puede falsificar.
- **404 en lugar de 403** ante un recurso ajeno: no se revela si el recurso existe.
- **Descarga protegida de adjuntos.** Los archivos no tienen una URL pública: se sirven a través de una vista que exige sesión y verifica el titular.
- **Acciones que modifican datos solo por POST**, con protección CSRF. Esto incluye marcar como cumplido, cambiar el tema y cerrar sesión.
- **Sin redirecciones abiertas.** Cuando una acción vuelve a la página anterior, el destino se valida (o se elige de una lista fija) para que nunca lleve a un sitio externo.
- **En producción:**
  - HTTPS obligatorio, con HSTS.
  - Cookies de sesión y CSRF marcadas como seguras.
  - `DEBUG` desactivado y páginas de error propias.
- **Configuración sensible en variables de entorno.** La clave secreta y la conexión a la base nunca están en el código.

## Stack tecnológico

| Componente | Tecnología |
|---|---|
| Lenguaje | Python 3.13 |
| Framework | Django 5.2 LTS |
| Base de datos | SQLite (desarrollo y pruebas) / PostgreSQL en Neon (producción) |
| Interfaz | Plantillas de Django + Pico.css, sin JavaScript; tipografías Newsreader y Libre Franklin |
| Servidor de producción | Gunicorn |
| Archivos estáticos | WhiteNoise |
| Bloqueo por intentos fallidos | django-axes |
| Despliegue | Render |

## Arquitectura

La aplicación es un **monolito Django** con arquitectura **MVT** (Modelo, Vista, Plantilla): el servidor arma cada página en HTML completo y la envía al navegador, sin una API ni JavaScript de por medio.

### Infraestructura

```mermaid
flowchart LR
    U["Navegador<br/>(computadora o celular)"]

    subgraph Render["Render (servicio web)"]
        G["Gunicorn"]
        D["Aplicación Django"]
        M[("Disco efímero<br/>media/: adjuntos")]
        G --> D
        D --> M
    end

    N[("Neon<br/>PostgreSQL")]
    GH["GitHub<br/>rama main"]

    U -- "HTTPS" --> G
    D -- "DATABASE_URL" --> N
    GH -. "push = despliegue automático" .-> Render
```

En desarrollo, el mismo código corre con `runserver` y SQLite. Lo que cambia son las variables de entorno.

### Recorrido de una petición

```mermaid
flowchart TB
    B["Navegador"] -->|"GET / POST"| MW

    subgraph Django
        MW["Middleware<br/>seguridad/HTTPS · WhiteNoise · sesión · CSRF · autenticación · mensajes"]
        URL["URLs<br/>gestion_juridica/urls.py → expedientes/urls.py"]
        V["Vistas basadas en clases<br/>LoginRequiredMixin + filtro por titular"]
        F["Formularios<br/>validaciones"]
        MOD["Modelos<br/>ORM"]
        T["Plantillas<br/>base.html + context processor del tema"]

        MW --> URL --> V
        V <--> F
        V <--> MOD
        V --> T
    end

    MW -. "CSS, tipografías y logo" .-> ST["Archivos estáticos<br/>(WhiteNoise)"]
    MOD <--> DB[("Base de datos<br/>SQLite / PostgreSQL")]
    V -->|"descarga protegida"| MED[("Adjuntos<br/>media/")]
    T -->|"HTML"| B
```

1. **Middleware.** Cada petición atraviesa primero las capas transversales: redirección a HTTPS, sesión, verificación del token CSRF en los POST e identificación del usuario. Los archivos estáticos los resuelve WhiteNoise en esta etapa, sin llegar a las vistas.
2. **URLs.** Las rutas del proyecto (login, logout, tema y admin) están en `gestion_juridica/urls.py`. Las de la aplicación se incluyen desde `expedientes/urls.py`.
3. **Vistas.** Son vistas basadas en clases que exigen sesión. Cada consulta se limita a los datos del usuario:
   - `ExpedientePropioMixin` filtra los expedientes por titular.
   - `HijoPropioMixin` alcanza al titular a través del expediente (partes, pasos, vencimientos, honorarios, gastos y adjuntos).
   - Si el recurso es ajeno, la vista responde 404.
4. **Formularios y modelos.** Los formularios validan los datos. El ORM traduce las operaciones a SQL, el mismo código para SQLite y PostgreSQL.
5. **Plantillas.** Arman el HTML a partir de `base.html`. Un *context processor* agrega a todas las páginas el tema elegido (claro u oscuro), que se lee de una cookie.
6. **Adjuntos.** No tienen una URL pública. Los entrega `AdjuntoDescargarView`, que antes verifica la sesión y el titular.

## Modelo de datos

```mermaid
erDiagram
    USUARIO ||--o{ EXPEDIENTE : "es titular de"
    EXPEDIENTE ||--o{ PARTE : tiene
    EXPEDIENTE ||--o{ PASO_PROCESAL : tiene
    EXPEDIENTE ||--o{ VENCIMIENTO : tiene
    EXPEDIENTE ||--o{ HONORARIO : tiene
    EXPEDIENTE ||--o{ GASTO : tiene
    EXPEDIENTE ||--o{ ARCHIVO_ADJUNTO : tiene

    EXPEDIENTE {
        string numero "único por titular, opcional"
        string caratula
        string fuero_juzgado
        date fecha_inicio
        string tipo_proceso
        string estado "activo, archivado, cerrado"
        text observaciones
    }
    PARTE {
        string nombre
        string tipo "actor, demandado, tercero, otro"
        string dni_cuit
        string domicilio
        string telefono
        string email
    }
    PASO_PROCESAL {
        date fecha
        string descripcion
        text observaciones
    }
    VENCIMIENTO {
        date fecha
        string descripcion
        string estado "pendiente, cumplido"
    }
    HONORARIO {
        date fecha
        decimal monto
        string moneda "ARS, USD"
        string concepto
        string forma_pago
    }
    GASTO {
        date fecha
        decimal monto
        string moneda "ARS, USD"
        string descripcion
    }
    ARCHIVO_ADJUNTO {
        file archivo
        string descripcion
        datetime subido
    }
```

Al eliminar un expediente se eliminan también sus entidades asociadas y los archivos adjuntos del disco.

## Estructura del proyecto

```
gestion-juridica-web/
├── gestion_juridica/          # Configuración del proyecto (settings, urls, wsgi)
│   ├── views.py               # Cambio de tema (claro/oscuro)
│   ├── ip_cliente.py          # IP real del visitante, para el bloqueo por intentos fallidos
│   └── context_processors.py  # Pone el tema elegido a disposición de todas las plantillas
├── expedientes/               # Aplicación principal
│   ├── models.py              # Modelos de datos
│   ├── views.py               # Vistas (basadas en clases)
│   ├── forms.py               # Formularios y validaciones
│   ├── urls.py                # Rutas
│   ├── tests.py               # Pruebas automáticas
│   ├── management/commands/
│   │   └── cargar_demo.py     # Comando de datos de demostración
│   └── static/expedientes/    # CSS, tipografías y logo
├── templates/                 # Plantillas HTML (incluye 404 y 500 propias)
├── docs/
│   └── pruebas.md             # Informe de pruebas
├── requirements.txt           # Dependencias con versión fija
├── .python-version            # Versión de Python usada en producción
└── .env.example               # Plantilla de variables de entorno
```

## Instalación y uso local

Requisitos: **Python 3.13** y Git.

```bash
# Clonar el repositorio
git clone https://github.com/joaquintomasrana/gestion-juridica-web.git
cd gestion-juridica-web

# Crear y activar un entorno virtual
python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

# Instalar las dependencias
pip install -r requirements.txt

# Crear el archivo .env a partir de la plantilla
cp .env.example .env
# Windows (PowerShell):
# Copy-Item .env.example .env

# Generar una clave secreta y pegarla en el .env como valor de SECRET_KEY
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# Crear las tablas
python manage.py migrate

# (Opcional) Cargar los datos de demostración: usuarios ana.demo y beto.demo
python manage.py cargar_demo

# (Opcional) Crear un usuario administrador
python manage.py createsuperuser

# Levantar el servidor de desarrollo
python manage.py runserver
```

Después, abrir http://127.0.0.1:8000/ en el navegador.

### Variables de entorno

| Variable | Uso | En desarrollo | En producción |
|---|---|---|---|
| `SECRET_KEY` | Clave para firmar sesiones y tokens | Obligatoria (en el `.env`) | Obligatoria, distinta de la de desarrollo |
| `DEBUG` | Modo de depuración | `True` | No se define (queda en `False`) |
| `ALLOWED_HOSTS` | Dominios permitidos | `127.0.0.1,localhost` | No hace falta: se toma de `RENDER_EXTERNAL_HOSTNAME` |
| `DATABASE_URL` | Conexión a PostgreSQL | No se define: se usa SQLite | Cadena de conexión de Neon |

## Pruebas

```bash
python manage.py test expedientes
```

La suite tiene **89 pruebas automáticas**. Cubren:

- el aislamiento entre usuarios, tanto en consultas como en modificaciones;
- que no exista el registro público de cuentas;
- el bloqueo por intentos fallidos y la IP que se usa para aplicarlo;
- las validaciones;
- los archivos adjuntos y su descarga protegida;
- el dashboard y el panel de vencimientos, incluida la cantidad de consultas a la base;
- la fecha de última actualización de los expedientes;
- el modo oscuro, incluida la validación del destino de regreso;
- la interfaz.

Su eficacia se verificó introduciendo fallas a propósito en el código y comprobando que las pruebas las detectaran.

El detalle está en [`docs/pruebas.md`](docs/pruebas.md). Incluye las pruebas de seguridad realizadas sobre la aplicación publicada y el recorrido funcional manual.

## Despliegue

La aplicación corre en **Render** (servicio web) con la base de datos en **Neon** (PostgreSQL), los dos en la región de Virginia (EE. UU.).

| Configuración en Render | Valor |
|---|---|
| Build Command | `pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate` |
| Start Command | `gunicorn gestion_juridica.wsgi:application` |
| Variables de entorno | `SECRET_KEY`, `DATABASE_URL` |

Cada `push` a la rama `main` dispara un despliegue automático.

El mismo código funciona en desarrollo y en producción: la configuración cambia según las variables de entorno. Los ajustes de HTTPS y el almacenamiento comprimido de archivos estáticos se activan solo cuando la aplicación corre en Render.

## Limitaciones conocidas

1. **Planes gratuitos.** El servidor y la base de datos se suspenden tras un período sin uso, y la primera visita posterior demora cerca de un minuto.
2. **Archivos adjuntos no persistentes en producción.** El disco de Render es efímero: los adjuntos se pierden en cada redespliegue o reinicio. Para un uso real se recomienda un almacenamiento de objetos externo (por ejemplo, Cloudflare R2 o Amazon S3); la vista de descarga protegida no requeriría cambios.
3. **Un titular por expediente.** Cada usuario trabaja de forma aislada; los expedientes no se comparten entre profesionales de un mismo estudio.

## Trabajo futuro

Para un uso real en un estudio jurídico:

- Estudios con varios profesionales y roles, con expedientes compartidos.
- Almacenamiento persistente y privado para los adjuntos.
- Copias de seguridad automáticas y probadas.
- Recuperación de contraseña por email y verificación en dos pasos.
- Registro de auditoría: quién consultó o modificó cada expediente.
- Revisión de los requisitos de la Ley 25.326 de protección de datos personales, en particular sobre la transferencia internacional de datos.

## Uso de datos

La aplicación publicada es la instancia de uso del estudio, pero por ahora contiene **solo datos ficticios**. No se deben cargar datos reales de clientes hasta completar los puntos de "Trabajo futuro": almacenamiento persistente de adjuntos, copias de seguridad probadas, medidas de seguridad adicionales y la revisión de la Ley 25.326.

## Autor

Joaquín Raña
