from modelo.conexion import Conexion
from modelo.entidades import EsenciaSalida

class SalidasDao:
    def __init__(self):
        self.db = Conexion()

    def registrar_salida_completa(self, lista_esencias_salida):
        """
        Hace todo en un solo movimiento:
        1. Crea el folio maestro en la tabla 'salidas'.
        2. Recorre la lista de esencias y los inserta en 'esencias_salidas_detalle'.
        """
        # Consulta 1: Para crear el maestro
        sql_maestro = "INSERT INTO salidas DEFAULT VALUES RETURNING id_salidas"
        # Consulta 2: Para insertar cada detalle usando el procedure que ya habíamos hecho
        sql_detalle = "CALL registrar_detalle_salida(%s, %s, %s, %s, %s)"

        conn = self.db.obtener_conexion()
        if conn:
            try:
                # Al abrir este 'with', iniciamos una transacción segura. 
                # Si algo falla adentro, nada se guarda.
                with conn:
                    with conn.cursor() as cursor:
                        # 1. CREAMOS EL FOLIO MAESTRO
                        cursor.execute(sql_maestro)
                        id_nuevo_folio = cursor.fetchone()[0]

                        # 2. INSERTAMOS LOS esencias UNO POR UNO
                        for esencia in lista_esencias_salida:
                            cursor.execute(sql_detalle, (
                                id_nuevo_folio,
                                esencia.nombre,
                                esencia.categoria,
                                esencia.envase,
                                esencia.tara
                            ))
                            
                # Si llegamos hasta aquí sin errores, todo se guardó correctamente
                print(f"✅ ¡Éxito! Se generó el folio #{id_nuevo_folio} con {len(lista_esencias_salida)} esencias.")
                return True

            except Exception as e:
                # Si no hay líquido suficiente o hay un error, Postgres aborta el ticket.
                mensaje_error = str(e).split('\n')[0]
                print(f"❌ La salida fue cancelada: {mensaje_error}")
                return False
            finally:
                conn.close()
                
        return False

    def cancelar_salida(self, id_salida):
        """
        Cancela un folio completo. 
        El procedure de Postgres se encarga de regresar el líquido a la vitrina 
        y de eliminar los registros del detalle y la salida maestra.
        """
        sql = "CALL cancelar_salida(%s)"
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn:
                    with conn.cursor() as cursor:
                        cursor.execute(sql, (id_salida,))
                        
                # Atrapamos el mensaje de éxito de Postgres
                if conn.notices:
                    mensaje_bd = conn.notices[-1].strip()
                    print(f"✅ {mensaje_bd}")
                    
                return True
                
            except Exception as e:
                mensaje_error = str(e).split('\n')[0]
                print(f"❌ Error al cancelar la salida: {mensaje_error}")
                return False
            finally:
                conn.close()
                
        return False

        
    def listar_folios(self):
        """
        Llena la tabla principal del Frontend.
        Trae solo el resumen de los tickets (Folio, Fecha y Total).
        """
        sql = "SELECT folio, fecha, total_ticket FROM v_folios_salidas"
        lista_folios = []
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute(sql)
                    filas = cursor.fetchall()
                    
                    for fila in filas:
                        folio = {
                            "folio": fila[0],
                            # Formateamos la fecha para que se vea bonita en tu tabla
                            "fecha": fila[1].strftime("%Y-%m-%d %H:%M") if fila[1] else "", 
                            "total_ticket": fila[2]
                        }
                        lista_folios.append(folio)
                        
            except Exception as e:
                mensaje_error = str(e).split('\n')[0]
                print(f"❌ Error al listar los folios: {mensaje_error}")
            finally:
                conn.close()
                
        return lista_folios


    def ver_detalle_folio(self, id_salida):
        """
        Se ejecuta cuando le dan clic al botón "Ver detalles" de un folio.
        Trae exactamente los esencias que salieron en ese ticket.
        """
        sql = "SELECT id_detalle,id_salidas, nombre, categoria, gramos_retirados, taraS FROM buscar_detalle_salida(%s)"
        detalles = []
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute(sql, (id_salida,))
                    filas = cursor.fetchall()
                    
                    for fila in filas:
                        renglon = {
                            "id_detalle":fila[0],
                            "id_salidas":fila[1],
                            "nombre": fila[2],
                            "categoria": fila[3],
                            "gramos": fila[4],
                            "tara": fila[5]
                        }
                        detalles.append(renglon)
                        
            except Exception as e:
                mensaje_error = str(e).split('\n')[0]
                print(f"❌ Error al consultar el detalle del folio #{id_salida}: {mensaje_error}")
            finally:
                conn.close()
                
        return detalles

    def modificar_detalle(self, id_detalle, nombre, categoria, envase, tara):
        """Llama al procedure de Postgres para editar un renglón del ticket."""
        sql = "CALL modificar_detalle_salida(%s, %s, %s, %s, %s)"
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn:
                    with conn.cursor() as cursor:
                        cursor.execute(sql, (id_detalle, nombre, categoria, envase, tara))
                        
                if conn.notices:
                    print(f"✅ {conn.notices[-1].strip()}")
                return True
                
            except Exception as e:
                # Si no hay líquido, aquí truena y la transacción se aborta solita
                mensaje = str(e).split('\n')[0]
                print(f"❌ Error al modificar el detalle: {mensaje}")
                return False
            finally:
                conn.close()
                
        return False

    def obtener_detalle_por_id(self, id_detalle):
        """Busca un renglón específico para saber sus valores actuales antes de modificarlos."""
        sql = "SELECT nombre, codigoC, cilindro, taraS FROM esencias_salidas_detalle WHERE id_detalle = %s"
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute(sql, (id_detalle,))
                    fila = cursor.fetchone()
                    if fila:
                        # Lo regresamos como un diccionario limpio
                        return {
                            "nombre": fila[0],
                            "categoria": fila[1],
                            "envase": fila[2],
                            "tara": fila[3]
                        }
            except Exception as e:
                print(f"❌ Error al obtener detalle: {e}")
            finally:
                conn.close()
        return None
    
    def eliminar_detalle(self, id_detalle):
        """Elimina un solo renglón del ticket y regresa el líquido a la vitrina."""
        sql = "CALL eliminar_detalle_salida(%s)"
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn:
                    with conn.cursor() as cursor:
                        cursor.execute(sql, (id_detalle,))
                        
                if conn.notices:
                    print(f"✅ {conn.notices[-1].strip()}")
                return True
                
            except Exception as e:
                mensaje = str(e).split('\n')[0]
                print(f"❌ Error al eliminar el detalle: {mensaje}")
                return False
            finally:
                conn.close()
                
        return False
    

    def listar_folios_por_fecha(self, fecha_inicio):
        """
        Trae los tickets desde una fecha de inicio hasta el día de hoy.
        Ordenados del más reciente al más antiguo.
        """
        sql = "SELECT folio, fecha, total_ticket FROM buscar_salidas_por_fecha(%s)"
        lista_folios = []
        
        conn = self.db.obtener_conexion()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute(sql, (fecha_inicio,))
                    filas = cursor.fetchall()
                    
                    for fila in filas:
                        folio = {
                            "folio": fila[0],
                            "fecha": fila[1].strftime("%Y-%m-%d %H:%M") if fila[1] else "", 
                            "total_ticket": fila[2]
                        }
                        lista_folios.append(folio)
                        
            except Exception as e:
                mensaje_error = str(e).split('\n')[0]
                print(f"❌ Error al filtrar folios por fecha: {mensaje_error}")
            finally:
                conn.close()
                
        return lista_folios



