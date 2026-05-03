from modelo.conexion import Conexion
from modelo.entidades import EsenciaVitrina

class VitrinaDao:

    def __init__(self):
        self.db = Conexion()

    def listar_vitrina(self):
        """Usa la VISTA de Postgres respetando los nombres de columnas originales"""
        sql = "SELECT nombre, categoria, cilindro, taraV, totalV FROM v_inventario_vitrina"
        esencias = []
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute(sql)
                    filas = cursor.fetchall()
                    
                    for fila in filas:
                        # Respetamos tus nombres originales: nombre, cilindro, taraV, totalV
                        esencia = EsenciaVitrina(
                            nombre=fila[0], 
                            categoria=fila[1], 
                            envase=fila[2], 
                            tara=fila[3], 
                            total=fila[4]
                        )
                        esencias.append(esencia)
                        
            except Exception as e:
                mensaje_error = str(e).split('\n')[0]
                print(f"Error al consultar la vitrina: {mensaje_error}")
            finally:
                conn.close()
                
        return esencias
    
    def cargar_vitrina(self, esencia_vitrina):
        """
        Pasa líquido del almacén a la vitrina.
        Llama al Procedure en Postgres, el cual hace el INSERT/UPDATE,
        y los Triggers se encargan de restar del almacén automáticamente.
        """
        sql = "CALL registrar_ingreso_vitrina(%s, %s, %s, %s)"
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn: 
                    with conn.cursor() as cursor:
                        # Mandamos los datos respetando el orden del procedure
                        cursor.execute(sql, (
                            esencia_vitrina.nombre, 
                            esencia_vitrina.categoria, 
                            esencia_vitrina.envase,
                            esencia_vitrina.tara
                        ))
                        
                # Atrapamos los notices si los hay
                if conn.notices:
                    mensaje_bd = conn.notices[-1].strip()
                    print(f"✅ La Base de Datos dice: {mensaje_bd}")
                else:
                    print(f"✅ Éxito: Se cargaron {esencia_vitrina.envase}g de '{esencia_vitrina.nombre}' a la vitrina.")
                
                return True
                
            except Exception as e:
                # Aquí es donde va a caer el error si intentas pasar más líquido del que 
                # tienes en el almacén, gracias al Trigger que armamos en Postgres.
                mensaje_error = str(e).split('\n')[0]
                print(f"Error al cargar a vitrina: {mensaje_error}")
                return False
                
            finally:
                conn.close()
                
        return False

    def buscar_vitrina(self, texto_busqueda):   
        """Busca esencias en la vitrina usando la función de Postgres."""
        # Consultamos la función pasándole el parámetro de búsqueda
        sql = "SELECT nombre, categoria, cilindro, taraV, totalV FROM buscar_esencias_vitrina(%s)"
        esencias_encontradas = []
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute(sql, (texto_busqueda,))
                    filas = cursor.fetchall()
                    
                    for fila in filas:
                        # Creamos el objeto con tus nombres originales
                        esencia = EsenciaVitrina(
                            nombre=fila[0], 
                            categoria=fila[1], # Aquí entra el texto de la categoría ("Dama", etc.)
                            envase=fila[2], 
                            tara=fila[3], 
                            total=fila[4]
                        )
                        esencias_encontradas.append(esencia)
                        
            except Exception as e:
                mensaje_error = str(e).split('\n')[0]
                print(f"Error al buscar en vitrina: {mensaje_error}")
            finally:
                conn.close()
                
        return esencias_encontradas
    
    def modificar_tara_vitrina(self, nombre, categoria, nueva_tara):
        """Solo permite actualizar el peso del envase en el mostrador para evitar descuadres."""
        sql = "CALL actualizar_tara_vitrina(%s, %s, %s)"
                 
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn:
                    with conn.cursor() as cursor:
                        cursor.execute(sql, (nombre, categoria, nueva_tara))
                        
                if conn.notices:
                    mensaje_bd = conn.notices[-1].strip()
                    print(f"✅ {mensaje_bd}")
                    
                return True
                
            except Exception as e:
                mensaje = str(e).split('\n')[0]
                print(f"❌ Error al modificar tara: {mensaje}")
                return False
            finally:
                conn.close()
        return False
    
    def eliminar_vitrina(self, nombre, categoria):
        """Intenta retirar un envase de la vitrina, Postgres lo bloqueará si aún tiene líquido."""
        sql = "CALL retirar_de_vitrina(%s, %s)"
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn:
                    with conn.cursor() as cursor:
                        cursor.execute(sql, (nombre, categoria))
                        
                if conn.notices:
                    mensaje_bd = conn.notices[-1].strip()
                    print(f"✅ {mensaje_bd}")
                    
                return True
                
            except Exception as e:
                # Aquí Postgres nos avisará si intentamos borrar un frasco lleno
                mensaje = str(e).split('\n')[0]
                print(f"❌ Acción denegada: {mensaje}")
                return False
            finally:
                conn.close()
        return False

    def regresar_almacen(self, nombre, categoria, cantidad):
        """Regresa líquido de la vitrina al almacén llamando al procedure en Postgres."""
        sql = "CALL regresar_a_almacen(%s, %s, %s)"
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn:
                    with conn.cursor() as cursor:
                        cursor.execute(sql, (nombre, categoria, cantidad))
                        
                if conn.notices:
                    mensaje_bd = conn.notices[-1].strip()
                    print(f"✅ {mensaje_bd}")
                    
                return True
                
            except Exception as e:
                mensaje = str(e).split('\n')[0]
                print(f"❌ Error al regresar al almacén: {mensaje}")
                return False
            finally:
                conn.close()
        return False