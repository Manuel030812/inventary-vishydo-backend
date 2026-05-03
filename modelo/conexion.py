import psycopg2
from psycopg2 import Error
import os

# ESTA LÍNEA ES LA CLAVE: Forza a que los errores vengan en inglés y no truenen el UTF-8
os.environ['PGMESSAGES'] = 'English'

class Conexion:
    def __init__(self):
        self.host = "localhost"
        self.user = "postgres"
        self.password = "admin" 
        # Intenta poner el nombre de la BD en minúsculas por si acaso
        self.database = "perfumeria" 
        self.port = "5432"

    def obtener_conexion(self):
        try:
            conn = psycopg2.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                port=self.port
            )
            return conn
        except Exception as e:
            # Si aún así falla, imprimimos el error de forma segura
            print(f"Error detectado: {str(e)}")
            return None

if __name__ == "__main__":
    print("--- Probando conexión a la base de datos Perfumeria ---")
    db = Conexion()
    prueba_conn = db.obtener_conexion()
    
    if prueba_conn:
        print("¡Conexión exitosa!")
        cursor = prueba_conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"Versión del servidor: {version[0]}")
        cursor.close()
        prueba_conn.close()
    else:
        print("No se pudo establecer la conexión. Revisa tus credenciales.")