import sqlite3


def create_tables():
    connection = sqlite3.connect("weather_system.db")
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS readings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        city TEXT NOT NULL,
        temperature REAL,
        humidity REAL,
        rain_mm REAL,
        description TEXT
    )
    """ )
    
    cursor.execute('''
                CREATE TABLE IF NOT EXISTS alerts(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                reason TEXT,
                value REAL
                )
                ''')
    
    connection.commit()
    connection.close()
    print("Database tables created successfully.")

    if __name__ == "__main__":
        create_tables()