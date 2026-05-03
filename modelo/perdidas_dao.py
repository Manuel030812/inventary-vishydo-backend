from modelo.conexion import Conexion
from modelo.entidades import Perdida, CorteHistorial

class PerdidasDao:
    def __init__(self):
        self.db = Conexion()

    def listar_perdidas(self):
        """
        Trae la vista de mermas para mostrarla en la tabla de la interfaz.
        """
        sql = "SELECT nombre, categoria, inicial, fisico, merma FROM v_lista_perdidas"
        lista = []
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute(sql)
                    filas = cursor.fetchall()
                    
                    for fila in filas:
                        renglon = {
                            "nombre": fila[0],
                            "categoria": fila[1],
                            "inicial": fila[2],
                            "fisico": fila[3],
                            "merma": fila[4]
                        }
                        lista.append(renglon)
                        
            except Exception as e:
                mensaje = str(e).split('\n')[0]
                print(f"❌ Error al consultar las pérdidas: {mensaje}")
            finally:
                conn.close()
                
        return lista

    def ejecutar_corte_quincenal(self):
        """
        Llama al procedure que iguala el inicial con el fisico.
        Ideal para usarse cada 15 días o después de una gran carga de inventario.
        """
        sql = "CALL realizar_corte_inventario()"
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn:
                    with conn.cursor() as cursor:
                        cursor.execute(sql)
                print("✅ Corte de inventario completado con éxito.")
                return True
            except Exception as e:
                print(f"❌ Error al ejecutar el corte: {e}")
                return False
            finally:
                conn.close()
        return False

    def listar_historial_cortes(self):
        """
        Trae la lista de todos los cierres de inventario realizados.
        Se usa para llenar la tabla principal de 'Historial'.
        """
        sql = "SELECT id_corte, fecha FROM v_lista_cortes_inventario"
        cortes = []
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute(sql)
                    filas = cursor.fetchall()
                    for fila in filas:
                        cortes.append({
                            "id_corte": fila[0],
                            "fecha": fila[1].strftime("%Y-%m-%d %H:%M") if fila[1] else ""
                        })
            except Exception as e:
                print(f"❌ Error al listar historial de cortes: {e}")
            finally:
                conn.close()
        return cortes

    def ver_detalle_corte_historico(self, id_corte):
        """
        Busca los esencias y mermas de un corte específico del pasado.
        Se activa cuando presionan el botón 'Ver Detalle' en el historial.
        """
        sql = "SELECT nombre, categoria, inicial, fisico, merma FROM buscar_detalle_historial_perdida(%s)"
        detalles = []
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute(sql, (id_corte,))
                    filas = cursor.fetchall()
                    for fila in filas:
                        detalles.append({
                            "nombre": fila[0],
                            "categoria": fila[1],
                            "inicial": fila[2],
                            "fisico": fila[3],
                            "merma": fila[4]
                        })
            except Exception as e:
                print(f"❌ Error al obtener detalle del corte #{id_corte}: {e}")
            finally:
                conn.close()
        return detalles
    
    def listar_historial_por_fecha(self, fecha_inicio):
        """
        Trae los cortes de inventario usando la función de Postgres.
        """
        # ¡Mira qué limpio queda el SQL!
        sql = "SELECT id_corte, fecha FROM buscar_historial_cortes_por_fecha(%s)"
        cortes = []
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute(sql, (fecha_inicio,))
                    filas = cursor.fetchall()
                    
                    for fila in filas:
                        cortes.append({
                            "id_corte": fila[0],
                            "fecha": fila[1].strftime("%Y-%m-%d %H:%M") if fila[1] else ""
                        })
                        
            except Exception as e:
                mensaje_error = str(e).split('\n')[0]
                print(f"❌ Error al filtrar el historial de cortes: {mensaje_error}")
            finally:
                conn.close()
                
        return cortes