from flask import Blueprint, jsonify, request
from modelo.vitrina_dao import VitrinaDao
from modelo.entidades import EsenciaVitrina

vitrina_bp = Blueprint('vitrina_bp', __name__)
dao_vitrina = VitrinaDao()

# ==========================================
# ENDPOINT: Listar todo en la Vitrina (GET)
# ==========================================
@vitrina_bp.route('/api/vitrina/listar', methods=['GET'])
def obtener_vitrina():
    try:
        lista_vitrina = dao_vitrina.listar_vitrina()
        
        resultado = []
        for esencia in lista_vitrina:
            resultado.append({
                "nombre": esencia.nombre,
                "categoria": esencia.categoria,  # <--- Limpio
                "envase": float(esencia.envase) if esencia.envase else 0.0,
                "tara": float(esencia.tara) if esencia.tara else 0.0,
                "total": float(esencia.total) if esencia.total else 0.0
            })
            
        return jsonify({
            "status": "success",
            "total_registros": len(resultado),
            "data": resultado
        }), 200
        
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# ==========================================
# ENDPOINT: Cargar de Almacén a Vitrina (POST)
# ==========================================
@vitrina_bp.route('/api/vitrina/cargar', methods=['POST'])
def cargar_a_vitrina():
    try:
        datos = request.json
        
        if not datos or 'nombre' not in datos or 'categoria' not in datos or 'envase' not in datos or 'tara' not in datos:
            return jsonify({"status": "error", "message": "Faltan campos: nombre, categoria, envase o tara."}), 400

        nueva_carga = EsenciaVitrina(
            nombre=datos['nombre'],
            categoria=datos['categoria'], 
            envase=datos['envase'],
            tara=datos['tara'],
            total=0
        )
        
        fue_exitoso = dao_vitrina.cargar_vitrina(nueva_carga)

        if fue_exitoso:
            return jsonify({
                "status": "success", 
                "message": f"Se pasaron {datos['envase']}g de '{datos['nombre']}' a vitrina correctamente."
            }), 201
        else:
            return jsonify({
                "status": "error", 
                "message": "No se pudo realizar el movimiento. Verifica si tienes suficiente líquido en Almacén."
            }), 400

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500



# ==========================================
# ENDPOINT: Modificar Tara en Vitrina (PUT)
# ==========================================
@vitrina_bp.route('/api/vitrina/modificar-tara', methods=['PUT'])
def modificar_tara():
    try:
        datos = request.json
        
        # 1. Validamos que nos manden las llaves correctas
        if not datos or 'nombre' not in datos or 'categoria' not in datos or 'nueva_tara' not in datos:
            return jsonify({"status": "error", "message": "Faltan datos. Se requiere 'nombre', 'categoria' y 'nueva_tara'."}), 400

        # 2. Extraemos los datos
        nombre = datos['nombre']
        categoria = datos['categoria']
        
        # Aseguramos que la tara sea un número (float)
        nueva_tara = float(datos['nueva_tara'])

        # 3. Le pasamos los datos sueltos a tu DAO
        fue_exitoso = dao_vitrina.modificar_tara_vitrina(nombre, categoria, nueva_tara)

        # 4. Respondemos
        if fue_exitoso:
            return jsonify({
                "status": "success", 
                "message": f"¡La tara de '{nombre}' se actualizó a {nueva_tara}g correctamente!"
            }), 200
        else:
            return jsonify({
                "status": "error", 
                "message": "No se pudo actualizar la tara. Verifica que el perfume exista en la vitrina."
            }), 400

    except ValueError:
        return jsonify({"status": "error", "message": "Asegúrate de que 'nueva_tara' sea un número válido."}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# ==========================================
# ENDPOINT: Retirar/Eliminar de Vitrina (DELETE)
# ==========================================
@vitrina_bp.route('/api/vitrina/eliminar', methods=['DELETE'])
def eliminar_de_vitrina():
    try:
        datos = request.json
        
        # 1. Validamos que nos manden las dos llaves maestras (con el nombre limpio)
        if not datos or 'nombre' not in datos or 'categoria' not in datos:
            return jsonify({"status": "error", "message": "Faltan datos. Se requiere 'nombre' y 'categoria'."}), 400

        nombre = datos['nombre']
        categoria = datos['categoria']

        # 2. Le pasamos la bola al DAO
        fue_exitoso = dao_vitrina.eliminar_vitrina(nombre, categoria)

        # 3. Respondemos según lo que diga Postgres
        if fue_exitoso:
            return jsonify({
                "status": "success", 
                "message": f"¡El perfume '{nombre}' ha sido retirado de la vitrina correctamente!"
            }), 200
        else:
            return jsonify({
                "status": "error", 
                "message": f"No se pudo retirar '{nombre}'. Verifica que exista en vitrina y asegúrate de que el frasco esté completamente vacío (0g de líquido)."
            }), 400

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# ==========================================
# ENDPOINT: Regresar de Vitrina a Almacén (POST)
# ==========================================
@vitrina_bp.route('/api/vitrina/regresar', methods=['POST'])
def regresar_a_almacen():
    try:
        datos = request.json
        
        # 1. Validamos que nos manden los datos requeridos
        if not datos or 'nombre' not in datos or 'categoria' not in datos or 'cantidad' not in datos:
            return jsonify({"status": "error", "message": "Faltan datos. Se requiere 'nombre', 'categoria' y 'cantidad'."}), 400

        nombre = datos['nombre']
        categoria = datos['categoria']
        cantidad = float(datos['cantidad'])

        # Validamos que no metan números negativos o ceros
        if cantidad <= 0:
            return jsonify({"status": "error", "message": "La cantidad a regresar debe ser mayor a 0."}), 400

        # 2. Llamamos al DAO
        fue_exitoso = dao_vitrina.regresar_almacen(nombre, categoria, cantidad)

        # 3. Respondemos
        if fue_exitoso:
            return jsonify({
                "status": "success", 
                "message": f"¡Se regresaron {cantidad}g de '{nombre}' al almacén correctamente!"
            }), 200
        else:
            return jsonify({
                "status": "error", 
                "message": f"No se pudo regresar el líquido. Revisa que haya al menos {cantidad}g en la vitrina."
            }), 400

    except ValueError:
        return jsonify({"status": "error", "message": "Asegúrate de que la 'cantidad' sea un número válido."}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500