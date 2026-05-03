from modelo.conexion import Conexion
from modelo.entidades import Categoria

class CategoriaDAO:
    def __init__(self):
        self.db = Conexion()

    def obtener_todas(self):
        lista = []
        sql = "SELECT codigoc, nombre FROM categoria ORDER BY codigoc;"
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute(sql)
                    for fila in cursor.fetchall():
                        lista.append(Categoria(fila[0], fila[1]))
                return lista
            finally:
                conn.close()
        return []