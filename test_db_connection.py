import os
import psycopg
from dotenv import load_dotenv

# Load database credentials from .env
load_dotenv()

try:
    # Connect to PostgreSQL
    connection = psycopg.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT")
    )

    print("Successfully connected to PostgreSQL!")

    # Execute a test query
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            (SELECT COUNT(*) FROM air_quality_observations),
            (SELECT COUNT(*) FROM weather_observations);
    """)

    result = cursor.fetchone()

    print("Air quality records:", result[0])
    print("Weather records:", result[1])

    cursor.close()
    connection.close()

    print("Database connection closed successfully.")

except Exception as error:
    print("Database connection failed!")
    print("Error:", error)