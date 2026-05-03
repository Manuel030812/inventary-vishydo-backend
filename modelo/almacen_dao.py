from modelo.conexion import Conexion
from modelo.entidades import EsenciaAlmacen 

class AlmacenDAO:
    def __init__(self):
        self.db = Conexion()

    def insertarAlmacen(self, esencia):
        """Recibe un objeto y llama al Procedure en Postgres para guardarlo"""
        sql = "CALL insertar_esencia_almacen(%s, %s, %s, %s)"
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn: 
                    with conn.cursor() as cursor:
                        cursor.execute(sql, (
                            esencia.nombre, 
                            esencia.envase,  
                            esencia.tara, 
                            esencia.categoria
                        ))
                        
               
                if conn.notices:
                   
                    mensaje_bd = conn.notices[-1].strip()
                    print(f"La Base de Datos dice: {mensaje_bd}")
                else:
                    print("Éxito, pero la BD no mandó ningún notice.")
               
                return True
                
            except Exception as e:
              
                mensaje_error = str(e).split('\n')[0]
                print(f"Error de validación: {mensaje_error}")
                return False
                
            finally:
                conn.close()
                
        return False


    def listar_almacen(self):
        """Usa la VISTA de Postgres respetando nombres originales"""
        sql = "SELECT nombre, categoria, bote, taraA, totalA FROM v_inventario_almacen"
        esencias = []
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute(sql)
                    filas = cursor.fetchall()
                    
                    for fila in filas:
                        esencia = EsenciaAlmacen(
                            nombre=fila[0], 
                            categoria=fila[1], 
                            envase=fila[2], 
                            tara=fila[3], 
                            total=fila[4]
                        )
                        esencias.append(esencia)
            except Exception as e:
                mensaje_error = str(e).split('\n')[0]
                print(f"❌ Error al consultar almacén: {mensaje_error}")
            finally:
                conn.close()
                
        return esencias

    def buscar_almacen(self, texto_busqueda):   
        """Usa la FUNCIÓN de Postgres respetando nombres originales"""
        sql = "SELECT nombre, categoria, bote, taraA, totalA FROM buscar_esencias_almacen(%s)"
        esencias_encontradas = []
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute(sql, (texto_busqueda,))
                    filas = cursor.fetchall()
                    
                    for fila in filas:
                        esencia = EsenciaAlmacen(
                            nombre=fila[0], 
                            categoria=fila[1], 
                            envase=fila[2], 
                            tara=fila[3], 
                            total=fila[4]
                        )
                        esencias_encontradas.append(esencia)
                        
            except Exception as e:
                mensaje_error = str(e).split('\n')[0]
                print(f"❌ Error al buscar en almacén: {mensaje_error}")
            finally:
                conn.close()
                
        return esencias_encontradas
              
    
    def modificar_almacen(self, nombre_original, categoria_original, esencia_nueva):
        """
        Llama al procedure flexible. 
        esencia_nueva puede tener valores None si el usuario no los quiso cambiar.
        """
        sql = "CALL actualizar_esencia_almacen(%s, %s, %s, %s, %s, %s)"
                 
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn:
                    with conn.cursor() as cursor:
                        cursor.execute(sql, (
                            nombre_original,          # Para el WHERE
                            categoria_original,       # Para el WHERE
                            esencia_nueva.nombre,     # Puede ser None
                            esencia_nueva.categoria,    # Puede ser None
                            esencia_nueva.envase,     # Puede ser None
                            esencia_nueva.tara        # Puede ser None
                        ))
                        
                # Atrapamos el NOTICE de éxito de Postgres
                if conn.notices:
                    mensaje_bd = conn.notices[-1].strip()
                    print(f"✅ La Base de Datos dice: {mensaje_bd}")
                else:
                    print("✅ Éxito: Se actualizaron los datos.")
                    
                return True
                
            except Exception as e:
                mensaje = str(e).split('\n')[0]
                print(f"Error al modificar: {mensaje}")
                return False
            finally:
                conn.close()
        return False

    def recargar_almacen(self, nombre, categoria, gramos_nuevos, nueva_tara=None):
        """Suma gramos a una esencia existente en el almacén por llegada de mercancía."""
        
        sql = "CALL recargar_mercancia_almacen(%s, %s, %s, %s)"
                 
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn:
                    with conn.cursor() as cursor:
                        # Mandamos los datos. Si no cambiaste la tara, 'nueva_tara' irá como None (NULL en Postgres)
                        cursor.execute(sql, (
                            nombre, 
                            categoria, 
                            gramos_nuevos, 
                            nueva_tara
                        ))
                        
                # Atrapamos el NOTICE de Postgres para confirmar
                if conn.notices:
                    mensaje_bd = conn.notices[-1].strip()
                    print(f"✅ {mensaje_bd}")
                else:
                    print(f"✅ Éxito: Se recargó el almacén para '{nombre}'.")
                    
                return True
                
            except Exception as e:
                mensaje = str(e).split('\n')[0]
                print(f"Error al recargar mercancía: {mensaje}")
                return False
            finally:
                conn.close()
        return False


    def eliminar_almacen(self, nombre, categoria):
        """Llama al procedure de borrado físico en Postgres"""
        sql = "CALL eliminar_esencia_almacen(%s, %s)"
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn:
                    with conn.cursor() as cursor:
                        cursor.execute(sql, (nombre, categoria))
                
                # Leemos el mensaje de confirmación de la BD
                if conn.notices:
                    mensaje_bd = conn.notices[-1].strip()
                    print(f"✅ {mensaje_bd}")
                return True
                
            except Exception as e:
                # Si el perfume está en un ticket de salida, Postgres 
                # lanzará un error de "violación de llave foránea"
                mensaje = str(e).split('\n')[0]
                print(f"No se pudo eliminar: {mensaje}")
                print("Tip: Si ya tiene ventas registradas, no se recomienda borrarlo.")
                return False
            finally:
                conn.close()
        return False
