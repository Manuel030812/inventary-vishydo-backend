from flask import Blueprint, jsonify, request
from modelo.almacen_dao import AlmacenDAO
from modelo.entidades import EsenciaAlmacen

# 1. Creamos el Blueprint para el almacén
almacen_bp = Blueprint('almacen_bp', __name__)

# 2. Instanciamos tu DAO
dao_almacen = AlmacenDAO()

# ==========================================
# ENDPOINT 1: Ver todo el inventario del Almacén
# ==========================================
@almacen_bp.route('/api/almacen', methods=['GET'])
def listar_almacen():
    try:
        # Llamamos a tu método del DAO
        lista_objetos = dao_almacen.listar_almacen() 
        
        data_json = []
        for esencia in lista_objetos:
            data_json.append({
                "nombre": esencia.nombre,
                "nombre categoria": esencia.categoria, # Recuerda que esto ya trae el texto
                "bote": float(esencia.envase),  # Lo convertimos a float por si Postgres manda Decimal
                "taraA": float(esencia.tara),
                "totalA": float(esencia.total)
            })
            
        return jsonify({
            "status": "success", 
            "data": data_json
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# ==========================================
# ENDPOINT: Agregar una esencia nueva (POST)
# ==========================================
@almacen_bp.route('/api/almacen/nuevo', methods=['POST'])
def agregar_esencias():
    try:
        # 1. Recibimos el objeto directo
        datos = request.json
        
        if not datos:
            return jsonify({"status": "error", "message": "No se enviaron datos."}), 400

        # 2. Armamos el objeto con los datos directos del JSON
        nueva_esencia = EsenciaAlmacen(
            nombre=datos['nombre'],
            categoria=datos['categoria'], 
            envase=datos['bote'],
            tara=datos['taraA'],
            total=0 
        )
        
        nueva_esencia.categoria = datos['categoria']

        # 3. Lo mandamos al DAO
        fue_exitoso = dao_almacen.insertarAlmacen(nueva_esencia)
        
        # 4. Respondemos
        if fue_exitoso:
            return jsonify({"status": "success", "message": f"¡La esencia {datos['nombre']} se guardó correctamente!"}), 201
        else:
            return jsonify({"status": "error", "message": "La base de datos rechazó la inserción (Revisa si el nombre está repetido)."}), 400

    except KeyError as e:
        # Si desde Angular o Thunder Client se les olvida mandar un dato (ej. no mandan la tara)
        return jsonify({"status": "error", "message": f"Falta el campo obligatorio: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# ==========================================
# ENDPOINT: Modificar una esencia (PUT)
# ==========================================
@almacen_bp.route('/api/almacen/modificar', methods=['PUT'])
def modificar_esencia():
    try:
        datos = request.json
        
        # Validamos que nos manden la estructura correcta
        if not datos or 'nombre_original' not in datos or 'categoria_original' not in datos or 'datos_nuevos' not in datos:
            return jsonify({"status": "error", "message": "Faltan datos. Se requiere 'nombre_original', 'categoria_original' y 'datos_nuevos'."}), 400

        nombre_orig = datos['nombre_original']
        categoria_orig = datos['categoria_original']
        nuevos = datos['datos_nuevos']

        # 1. Armamos el objeto con '.get()'. 
        # Si un dato no viene en el JSON, .get() devuelve 'None', lo cual es perfecto para tu Procedure.
        esencia_nueva = EsenciaAlmacen(
            nombre=nuevos.get('nombre'),
            categoria=nuevos.get('categoria'),
            envase=nuevos.get('bote'),
            tara=nuevos.get('taraA'),
            total=0  # Ponemos 0 de relleno, la BD ni lo va a pelar
        )
        
        # 2. Inyectamos el categoria para que tu DAO lo encuentre sin problemas
        esencia_nueva.categoria = nuevos.get('categoria')

        # 3. Le pasamos todo a tu DAO
        fue_exitoso = dao_almacen.modificar_almacen(nombre_orig, categoria_orig, esencia_nueva)

        # 4. Respondemos
        if fue_exitoso:
            return jsonify({"status": "success", "message": f"¡La esencia '{nombre_orig}' se actualizó correctamente!"}), 200
        else:
            return jsonify({"status": "error", "message": "No se pudo actualizar. Revisa que el perfume original exista en esa categoría."}), 400

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# ==========================================
# ENDPOINT: Recargar mercancía (PUT)
# ==========================================
@almacen_bp.route('/api/almacen/recargar', methods=['PUT'])
def recargar_esencia():
    try:
        datos = request.json
        
        # Validamos que nos manden lo mínimo necesario para que funcione
        if not datos or 'nombre' not in datos or 'categoria' not in datos or 'gramos_nuevos' not in datos:
            return jsonify({"status": "error", "message": "Faltan datos. Se requiere 'nombre', 'categoria' y 'gramos_nuevos'."}), 400

        nombre = datos['nombre']
        categoria = datos['categoria']
        
        # Nos aseguramos de que los gramos se lean como números con decimales
        gramos_nuevos = float(datos['gramos_nuevos'])
        
        # nueva_tara es opcional. .get() devuelve None si el usuario no la mandó en el JSON
        nueva_tara = datos.get('nueva_tara')
        if nueva_tara is not None:
            nueva_tara = float(nueva_tara)

        # Le pasamos la bola a tu DAO
        fue_exitoso = dao_almacen.recargar_almacen(nombre, categoria, gramos_nuevos, nueva_tara)

        if fue_exitoso:
            return jsonify({
                "status": "success", 
                "message": f"¡Se agregaron {gramos_nuevos}g a '{nombre}' exitosamente!"
            }), 200
        else:
            return jsonify({
                "status": "error", 
                "message": "No se pudo recargar. Verifica que el perfume exista en esa categoría."
            }), 400

    except ValueError:
        return jsonify({"status": "error", "message": "Asegúrate de que 'gramos_nuevos' y 'nueva_tara' sean números válidos."}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# ==========================================
# ENDPOINT: Eliminar una esencia (DELETE)
# ==========================================
@almacen_bp.route('/api/almacen/eliminar', methods=['DELETE'])
def eliminar_esencia():
    try:
        datos = request.json
        
        # Validamos que nos manden las dos llaves maestras
        if not datos or 'nombre' not in datos or 'categoria' not in datos:
            return jsonify({"status": "error", "message": "Faltan datos. Se requiere 'nombre' y 'categoria'."}), 400

        nombre = datos['nombre']
        categoria = datos['categoria']

        # Mandamos llamar al DAO
        fue_exitoso = dao_almacen.eliminar_almacen(nombre, categoria)

        # Evaluamos el resultado
        if fue_exitoso:
            return jsonify({
                "status": "success", 
                "message": f"¡El perfume '{nombre}' ha sido eliminado del Almacén, Vitrina y Pérdidas!"
            }), 200
        else:
            return jsonify({
                "status": "error", 
                "message": f"No se pudo eliminar '{nombre}'. Puede que no exista o que ya esté bloqueado por tener un historial de ventas."
            }), 400

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
