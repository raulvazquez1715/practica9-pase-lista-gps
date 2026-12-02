# Práctica 9 · Pase de Lista con GPS y Dirección Cercana

**Alumno:** Raúl Vázquez Martínez · **Matrícula:** 2025310266 · **Grupo:** LITIID019
**Materia:** Aplicaciones Móviles · **Docente:** Gabriel Alberto Martín Vega
Universidad Tecnológica de Querétaro

Aplicación móvil en **Flutter** que registra la asistencia de un usuario con sus coordenadas **GPS** y obtiene la dirección más cercana con la API pública de **Nominatim (OpenStreetMap)**. El backend está hecho con **FastAPI** y guarda la información en **MySQL**.

```
Flutter (GPS) ──POST /attendance/──▶ FastAPI ──▶ Nominatim (dirección)
      ▲                                 │
      └──── GET /attendance/ ◀──────────┴──▶ MySQL (users, attendance)
```

## Estructura del repositorio

```
practica9/
├── database/asistencia_gps.sql      # Script de la base de datos
├── backend/
│   ├── main.py                      # API en FastAPI
│   └── requirements.txt
├── app_flutter/
│   ├── lib/main.dart                # App en Flutter (incluye el reto)
│   ├── pubspec.yaml
│   └── AndroidManifest_permisos.xml # Permisos de Android necesarios
└── docs/guion_video.md              # Guion para el video de demostración
```

## 1. Base de datos (MySQL)

```bash
mysql -u root < database/asistencia_gps.sql
```

Crea la base `asistencia_gps` con las tablas `users` y `attendance`. Las contraseñas se guardan como hash **MD5** (32 caracteres).

## 2. API en FastAPI

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Documentación interactiva: <http://127.0.0.1:8000/docs>

La conexión es `mysql+pymysql://root:@localhost/asistencia_gps`. Si tu MySQL tiene contraseña, cámbiala con la variable de entorno `DATABASE_URL`.

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/register/` | Registra un usuario (`username`, `password`) y guarda la contraseña en MD5 |
| POST | `/login/` | Valida credenciales; devuelve `user_id`, `username` y `role` |
| POST | `/attendance/` | Recibe `user_id`, `latitude`, `longitude`; consulta Nominatim y guarda la asistencia |
| GET | `/attendance/?user_id=1` | **Reto 1:** historial de asistencias del usuario (todas si es admin) |

Puntos clave:
- `md5_hash`: convierte la contraseña en un hash MD5.
- `RegisterModel`, `LoginModel`, `AttendanceModel`: validan los datos de entrada con Pydantic.
- `requests.get(url)`: envía `lat` y `lon` a Nominatim para obtener `display_name` (la dirección).

## 3. Aplicación en Flutter

1. Copia `app_flutter/lib/main.dart` en tu proyecto y agrega las dependencias de `pubspec.yaml` (`http` y `geolocator`). Luego ejecuta `flutter pub get`.
2. Agrega los permisos de `AndroidManifest_permisos.xml` en `android/app/src/main/AndroidManifest.xml`.
3. Ajusta `baseUrl` en `main.dart`:
   - Emulador de Android: `http://10.0.2.2:8000`
   - Celular físico: `http://<IP de tu computadora en la red>:8000`, con el servidor iniciado con `--host 0.0.0.0`.
4. Ejecuta `flutter run`.

Puntos clave:
- `Geolocator.getCurrentPosition`: `desiredAccuracy` controla la precisión del GPS.
- `http.post`: `headers` define el tipo de contenido y `body` envía los datos en JSON.
- `json.decode`: convierte la respuesta en un mapa para leer `address`.

## Reto

| Reto | Estado | Implementación |
|---|---|---|
| 1. Historial de asistencias consumiendo `/attendance/` | ✅ Hecho | Endpoint `GET /attendance/?user_id=` en el backend y pantalla `HistoryScreen` en Flutter (lista con dirección, fecha, coordenadas y *pull to refresh*). Se abre con el ícono 🕒 de la barra o con el botón «Ver mi historial». |
| 2. Mapa con `google_maps_flutter` (opcional) | ⏳ No incluido | Requiere una API key de Google Maps. |
| 3. Roles admin/student (opcional) | ✅ Hecho | Columna `role` en `users`. El login devuelve el rol; un admin ve las asistencias de todos (con el nombre de usuario) y un student solo las suyas. Para crear un admin: `UPDATE users SET role='admin' WHERE username='profesor';` |

## Pruebas del backend

Probado con MariaDB 10.11 y FastAPI:

```text
POST /register/  {"username":"raul","password":"1234"}       → 200 {"message":"Usuario registrado exitosamente","user_id":1,"role":"student"}
POST /register/  (mismo usuario)                              → 400 {"detail":"El usuario ya existe"}
POST /login/     {"username":"raul","password":"mal"}        → 401 {"detail":"Credenciales incorrectas"}
POST /login/     {"username":"raul","password":"1234"}       → 200 {"message":"Login exitoso","user_id":1,"username":"raul","role":"student"}
POST /attendance/ {"user_id":1,"latitude":20.6544,"longitude":-100.4048} → 200 {"message":"Asistencia registrada", ...}
GET  /attendance/?user_id=1   (student) → solo sus registros
GET  /attendance/?user_id=2   (admin)   → registros de todos los usuarios
GET  /attendance/?user_id=99            → 404 {"detail":"Usuario no encontrado"}
```

## Video de demostración

🎥 Enlace al video: _(pega aquí tu enlace de YouTube o Drive)_
