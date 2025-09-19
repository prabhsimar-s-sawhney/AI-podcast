#!/bin/bash

# Exit immediately if a command exits with a non-zero status.
set -e

# --- Load Environment Variables ---
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
else
    echo "Error: .env file not found."
    exit 1
fi

# --- Argument Validation ---
if [ "$#" -ne 3 ]; then
    echo "Usage: $0 <email> <password> <credits>"
    exit 1
fi

EMAIL=$1
PASSWORD=$2
CREDITS=$3
CONTAINER_NAME="fastapi_backend"
DB_CONTAINER_NAME="postgres"

# --- Check if backend container is running ---
if [ ! "$(docker ps -q -f name=^/${CONTAINER_NAME}$)" ]; then
    echo "Error: The backend container '${CONTAINER_NAME}' is not running."
    echo "Please start the services with './deploy_local.sh' first."
    exit 1
fi

# --- Hash the password ---
echo "🔑 Hashing password..."
# The python script needs to be run inside the container to have access to bcrypt
HASHED_PASSWORD=$(docker exec "${CONTAINER_NAME}" python -c "import bcrypt; print(bcrypt.hashpw('$PASSWORD'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8'))")
echo "Hashed password generated."

# --- Insert user into the database ---
echo "💾 Inserting new user into the database..."
SQL_COMMAND="INSERT INTO customers (email, hashed_password, credit_balance, created_at) VALUES ('${EMAIL}', '${HASHED_PASSWORD}', ${CREDITS}, NOW());"

docker exec "${DB_CONTAINER_NAME}" psql -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" -c "${SQL_COMMAND}"

echo "✅ User '${EMAIL}' created successfully with ${CREDITS} credits."
