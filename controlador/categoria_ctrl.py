from flask import Blueprint, jsonify
from modelo.categoria_dao import CategoriaDAO

# 1. Creamos el Blueprint (el "plano" de nuestras rutas de categoría)
categoria_bp = Blueprint('categoria_bp', __name__)

# 2. Instanciamos tu DAO
dao_categoria = CategoriaDAO()

# 3. Armamos la ruta. Fíjate que usamos @categoria_bp en lugar de @app
@categoria_bp.route('/api/categorias', methods=['GET'])
def listar_categorias():
    try:
        # Llamamos a tu método que trae los objetos
        lista_objetos = dao_categoria.obtener_todas()
        
        # Convertimos los objetos a un formato JSON (diccionarios)
        lista_json = []
        for cat in lista_objetos:
            lista_json.append({
                "codigoC": cat.codigoC, 
                "nombre": cat.nombre
            })

        return jsonify({
            "status": "success",
            "data": lista_json
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500