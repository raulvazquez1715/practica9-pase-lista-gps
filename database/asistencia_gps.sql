-- Práctica 9: Pase de Lista con GPS y Dirección Cercana
-- Script de base de datos (MySQL)

CREATE DATABASE IF NOT EXISTS asistencia_gps;
USE asistencia_gps;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(32) NOT NULL, -- Longitud exacta para hash MD5
    -- Reto 3 (opcional): sistema de roles
    role ENUM('admin', 'student') NOT NULL DEFAULT 'student'
);

CREATE TABLE IF NOT EXISTS attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    latitude DOUBLE NOT NULL,
    longitude DOUBLE NOT NULL,
    address TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Si la base ya existía sin la columna role, ejecuta esta línea:
-- ALTER TABLE users ADD COLUMN role ENUM('admin', 'student') NOT NULL DEFAULT 'student';

-- Para convertir un usuario en administrador (después de registrarlo desde la app):
-- UPDATE users SET role = 'admin' WHERE username = 'profesor';
