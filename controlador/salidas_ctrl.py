from flask import Blueprint, jsonify, request
from modelo.salidas_dao import SalidasDao
from modelo.entidades import EsenciaSalida

# 1. Creamos el Blueprint para las salidas
salidas_bp = Blueprint('salidas_bp', __name__)

# 2. Instanciamos tu DAO
dao_salidas = SalidasDao()

# ==========================================
# ENDPOINT: Registrar un ticket de salida (POST)
# ==========================================
@salidas_bp.route('/api/salidas/registrar', methods=['POST'])
def registrar_salida():
    try:
        datos = request.json
        
        # Validamos que nos manden la llave "esencias" y que sea una lista con datos
        if not datos or 'esencias' not in datos or not isinstance(datos['esencias'], list) or len(datos['esencias']) == 0:
            return jsonify({
                "status": "error", 
                "message": "Faltan datos. Se requiere una lista de 'esencias' para registrar la salida."
            }), 400

        lista_objetos_salida = []

        # Recorremos la lista que nos manda Thunder Client/Angular
        for item in datos['esencias']:
            # Validamos que cada perfume traiga lo necesario
            if 'nombre' not in item or 'categoria' not in item or 'envase' not in item or 'tara' not in item:
                return jsonify({"status": "error", "message": f"Faltan datos en el perfume: {item.get('nombre', 'Desconocido')}."}), 400
            
            # Armamos el objeto con nuestra clase limpia
            nueva_salida = EsenciaSalida(
                nombre=item['nombre'],
                categoria=item['categoria'],
                envase=float(item['envase']), # Gramos que se están vendiendo/retirando
                tara=float(item['tara'])
            )
            lista_objetos_salida.append(nueva_salida)

        # Le pasamos la lista completa de objetos al DAO
        fue_exitoso = dao_salidas.registrar_salida_completa(lista_objetos_salida)

        if fue_exitoso:
            return jsonify({
                "status": "success", 
                "message": f"¡Éxito! Se registró el ticket con {len(lista_objetos_salida)} esencias retirados."
            }), 201
        else:
            return jsonify({
                "status": "error", 
                "message": "No se pudo registrar la salida. Revisa que haya suficiente líquido en la vitrina para todos los esencias."
            }), 400

    except ValueError:
        return jsonify({"status": "error", "message": "Asegúrate de que 'envase' y 'tara' sean números válidos."}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# ==========================================
# ENDPOINT: Cancelar un ticket de salida (DELETE)
# ==========================================
@salidas_bp.route('/api/salidas/cancelar', methods=['DELETE'])
def cancelar_ticket():
    try:
        datos = request.json
        
        # 1. Validamos que nos manden el ID del ticket a cancelar
        if not datos or 'id_salida' not in datos:
            return jsonify({
                "status": "error", 
                "message": "Faltan datos. Se requiere el 'id_salida' para cancelar el ticket."
            }), 400

        # Nos aseguramos de que sea un número entero
        id_salida = int(datos['id_salida'])

        # 2. Le pasamos el ID a tu DAO
        fue_exitoso = dao_salidas.cancelar_salida(id_salida)

        # 3. Respondemos
        if fue_exitoso:
            return jsonify({
                "status": "success", 
                "message": f"¡El ticket #{id_salida} ha sido cancelado! Todo el líquido regresó intacto a la vitrina."
            }), 200
        else:
            return jsonify({
                "status": "error", 
                "message": f"No se pudo cancelar el ticket #{id_salida}. Verifica que el folio exista en la base de datos."
            }), 400

    except ValueError:
        return jsonify({"status": "error", "message": "El 'id_salida' debe ser un número válido."}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# ==========================================
# ENDPOINT: Listar folios de salidas (GET)
# ==========================================
@salidas_bp.route('/api/salidas/listar', methods=['GET'])
def listar_folios_salida():
    try:
        # 1. Le pedimos los folios al DAO
        lista_folios = dao_salidas.listar_folios()
        
        # 2. Curamos los datos (aseguramos que el total sea float para que no truene el JSON)
        for folio in lista_folios:
            folio["total_ticket"] = float(folio["total_ticket"]) if folio["total_ticket"] is not None else 0.0

        # 3. Respondemos con éxito
        return jsonify({
            "status": "success",
            "total_registros": len(lista_folios),
            "data": lista_folios
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# ==========================================
# ENDPOINT: Ver detalle de un ticket (GET)
# ==========================================
@salidas_bp.route('/api/salidas/detalle/<int:id_salida>', methods=['GET'])
def ver_detalle_ticket(id_salida):
    try:
        # 1. Le pedimos los detalles al DAO (usando el ID que Flask capturó de la URL)
        lista_detalles = dao_salidas.ver_detalle_folio(id_salida)
        
        # 2. Curamos los datos (Postgres suele mandar los Decimales que JSON no entiende, los pasamos a float)
        for renglon in lista_detalles:
            renglon["gramos"] = float(renglon["gramos"]) if renglon["gramos"] is not None else 0.0
            renglon["tara"] = float(renglon["tara"]) if renglon["tara"] is not None else 0.0

        # 3. Respondemos con la información lista para Angular
        return jsonify({
            "status": "success",
            "folio": id_salida,
            "total_esencias": len(lista_detalles),
            "data": lista_detalles
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# ==========================================
# ENDPOINT: Modificar un detalle de salida (PUT)
# ==========================================
@salidas_bp.route('/api/salidas/detalle/modificar/<int:id_detalle>', methods=['PUT'])
def modificar_detalle_ticket(id_detalle):
    try:
        datos = request.json or {}

        # 1. Vamos a ver cómo está el renglón AHORITA en la base de datos
        detalle_actual = dao_salidas.obtener_detalle_por_id(id_detalle)
        
        if not detalle_actual:
            return jsonify({"status": "error", "message": f"No se encontró el detalle con el ID {id_detalle}."}), 404

        # 2. MEZCLAMOS LOS DATOS (El controlador inteligente)
        # Si el JSON trae 'nombre', usamos ese. Si no lo trae, dejamos el que ya estaba.
        nombre = datos.get('nombre', detalle_actual['nombre'])
        categoria = datos.get('categoria', detalle_actual['categoria'])
        
        # OJO AQUÍ: Ya busca la palabra 'gramos' para hacer match con tu Frontend
        gramos = float(datos.get('gramos', detalle_actual['envase'])) 
        tara = float(datos.get('tara', detalle_actual['tara']))

        # 3. Le pasamos todos los datos al DAO para que Postgres haga la matemática
        fue_exitoso = dao_salidas.modificar_detalle(id_detalle, nombre, categoria, gramos, tara)

        if fue_exitoso:
            return jsonify({
                "status": "success", 
                "message": f"¡El detalle #{id_detalle} se modificó correctamente y la vitrina fue ajustada!"
            }), 200
        else:
            return jsonify({
                "status": "error", 
                "message": "No se pudo modificar. Verifica que haya suficiente líquido disponible en la vitrina."
            }), 400

    except ValueError:
        return jsonify({"status": "error", "message": "Asegúrate de que 'gramos' y 'tara' sean números."}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

    
# ==========================================
# ENDPOINT: Eliminar UN solo detalle de salida (DELETE)
# ==========================================
@salidas_bp.route('/api/salidas/detalle/eliminar/<int:id_detalle>', methods=['DELETE'])
def eliminar_un_detalle_ticket(id_detalle):
    try:
        # Le pasamos el ID directamente al DAO
        fue_exitoso = dao_salidas.eliminar_detalle(id_detalle)

        if fue_exitoso:
            return jsonify({
                "status": "success", 
                "message": f"¡El detalle #{id_detalle} fue eliminado! El líquido regresó a la vitrina."
            }), 200
        else:
            return jsonify({
                "status": "error", 
                "message": f"No se pudo eliminar el detalle #{id_detalle}. Verifica que el registro exista."
            }), 400

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# ==========================================
# ENDPOINT: Filtrar folios a partir de una fecha (POST)
# ==========================================
@salidas_bp.route('/api/salidas/filtrar', methods=['POST'])
def filtrar_folios_salida():
    try:
        datos = request.json
        
        # Validamos que nos manden la fecha de inicio
        if not datos or 'fecha_inicio' not in datos:
            return jsonify({
                "status": "error", 
                "message": "Falta la 'fecha_inicio' para poder buscar."
            }), 400

        fecha_inicio = datos['fecha_inicio']

        # 1. Le pedimos los folios filtrados al DAO
        lista_folios = dao_salidas.listar_folios_por_fecha(fecha_inicio)
        
        # 2. Curamos los datos decimales
        for folio in lista_folios:
            folio["total_ticket"] = float(folio["total_ticket"]) if folio["total_ticket"] is not None else 0.0

        # 3. Respondemos
        return jsonify({
            "status": "success",
            "mensaje": f"Mostrando tickets desde {fecha_inicio} hasta hoy.",
            "total_registros": len(lista_folios),
            "data": lista_folios
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500