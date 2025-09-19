-- Create user and database
CREATE USER nyze_user WITH PASSWORD 'nyze_password_123';
CREATE DATABASE nyze_db;
GRANT ALL PRIVILEGES ON DATABASE nyze_db TO nyze_user;

-- Connect to the database
\c nyze_db

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO nyze_user; 