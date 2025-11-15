from api_request import fetch_weather_data  # Changé: importer fetch_weather_data au lieu de mock_fetch_data
import psycopg2

def connect_db():
    print("Connecting to the database...")
    try:
        conn = psycopg2.connect(
            dbname="db",
            user="db_user",
            password="db_password",
            host="db",
            port="5432"
        )
        return conn
    except psycopg2.Error as e:
        print(f"Database connection error: {e}")
        raise

def create_table(conn):
    print("Creating table if not exists...")
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE SCHEMA IF NOT EXISTS dev;
            CREATE TABLE IF NOT EXISTS dev.weather_data (
                id SERIAL PRIMARY KEY,
                city TEXT,
                temperature FLOAT,
                weather_descriptions TEXT,
                wind_speed FLOAT,
                time TIMESTAMP,
                inserted_at TIMESTAMP DEFAULT NOW(),
                utc_offset TEXT
            )
        """)
        conn.commit()
        print("Table created successfully.")
    except psycopg2.Error as e:
        print(f"Error creating table: {e}")
        raise

def insert_data(conn, data):
    print("Inserting data into the table...")
    try:
        location = data['location']
        weather = data['current']
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO dev.weather_data (city, temperature, weather_descriptions, wind_speed, time, utc_offset)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            location['name'],
            weather['temperature'],
            weather['weather_descriptions'][0],
            weather['wind_speed'],
            location['localtime'],
            location['utc_offset']  # Correction: utiliser utc_offset au lieu de timezone_id
        ))
        conn.commit()
        print("Data inserted successfully.")
    except psycopg2.Error as e:
        print(f"Error inserting data: {e}")
        raise

def main():
    try:
        # Utiliser l'API réelle au lieu des données mockées
        data = fetch_weather_data()  # Changé: utiliser fetch_weather_data()
        conn = connect_db()
        create_table(conn)
        insert_data(conn, data)
    except Exception as e:
        print(f"An error occurred in main: {e}")
    finally:
        if 'conn' in locals():
            conn.close()
            print("Database connection closed.")

if __name__ == "__main__":
    main()