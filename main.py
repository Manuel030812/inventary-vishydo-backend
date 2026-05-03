from flask import Flask, jsonify
from flask_cors import CORS

from controlador.categoria_ctrl import categoria_bp
from controlador.almacen_ctrl import almacen_bp
from controlador.vitrina_ctrl import vitrina_bp
from controlador.salidas_ctrl import salidas_bp
from controlador.perdidas_ctrl import perdidas_bp

app = Flask(__name__)
CORS(app) 


app.register_blueprint(categoria_bp)
app.register_blueprint(almacen_bp)
app.register_blueprint(vitrina_bp)
app.register_blueprint(salidas_bp)
app.register_blueprint(perdidas_bp)

@app.route('/', methods=['GET'])
def index():
    return jsonify({
        "status": "online",
        "mensaje": "¡La API de Vyshidu está funcionando al 100%!"
    }), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)