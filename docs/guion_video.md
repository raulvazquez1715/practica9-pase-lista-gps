# Guion para el video de demostración (3–5 minutos)

> Ten listos antes de grabar: MySQL encendido, la API corriendo (`uvicorn main:app --host 0.0.0.0 --port 8000 --reload`), el emulador o celular con la app abierta y el navegador en `http://127.0.0.1:8000/docs`.

## 1. Presentación (≈20 s)
**Pantalla:** el README del repositorio.
**Di:** "Hola, soy Raúl Vázquez Martínez, del grupo LITIID019. Les presento la Práctica 9 de Aplicaciones Móviles: un pase de lista con GPS que obtiene la dirección cercana. Usa Flutter para la app, FastAPI para la API y MySQL para la base de datos."

## 2. Base de datos (≈30 s)
**Pantalla:** `database/asistencia_gps.sql` y las tablas en MySQL.
**Di:** "La base `asistencia_gps` tiene dos tablas: `users`, donde la contraseña se guarda como hash MD5 de 32 caracteres, y `attendance`, que guarda la latitud, la longitud, la dirección y la fecha de cada asistencia. Para el reto agregué la columna `role` para distinguir entre administrador y alumno."

## 3. API en FastAPI (≈60 s)
**Pantalla:** `backend/main.py` y luego `/docs`.
**Di:** "La API usa SQLAlchemy para conectarse a MySQL y Pydantic para validar los datos con `RegisterModel`, `LoginModel` y `AttendanceModel`. La función `md5_hash` cifra la contraseña antes de guardarla. Cuando llega una asistencia, `get_address_from_nominatim` envía la latitud y la longitud a la API pública de Nominatim y regresa la dirección. Para el reto agregué el endpoint GET `/attendance/`, que devuelve el historial del usuario; si el usuario es administrador, devuelve los registros de todos."
**Muestra en `/docs`:** el endpoint GET `/attendance/` con un `user_id`.

## 4. Demostración de la app (≈90 s)
**Pantalla:** el emulador o celular.
1. **Registro:** escribe un usuario y una contraseña y presiona **Registrarse**. "Se crea el usuario y entra a la pantalla de asistencia."
2. **Registrar asistencia:** presiona el botón. "La app pide permiso de ubicación, obtiene las coordenadas con Geolocator y las envía por POST. La API responde con la dirección cercana, que aparece en la tarjeta."
3. **Historial (reto):** presiona el ícono de historial. "Esta es la pantalla del reto: consume GET `/attendance/` y muestra cada asistencia con su dirección, fecha y coordenadas. Se puede actualizar deslizando hacia abajo."
4. **Rol de administrador (opcional):** en MySQL ejecuta `UPDATE users SET role='admin' WHERE username='...'`, inicia sesión con ese usuario y abre el historial. "Como administrador veo las asistencias de todos los usuarios con su nombre."

## 5. Cierre (≈20 s)
**Pantalla:** la tabla `attendance` en MySQL con los registros.
**Di:** "Aquí se ve que los registros quedaron guardados en la base de datos. Con esta práctica integré el ciclo completo: app móvil, API y persistencia de datos. El código está en el repositorio de GitHub. Gracias."
