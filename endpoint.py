from dotenv import load_dotenv
from flask import Flask, Response
from flask_cors import CORS
from bson import json_util
from werkzeug.exceptions import HTTPException
from routes.text import text_blueprint
from flask_swagger_ui import get_swaggerui_blueprint
import logging
logging.basicConfig(level = logging.INFO)


load_dotenv()


app = Flask(__name__, static_folder='/home/stt/projects/ner-api/static', static_url_path='/static')

CORS(app)


app.register_blueprint(text_blueprint, url_prefix="/text")


SWAGGER_URL ='/docs'
SWAGGER_PATH='/static/swagger.json'
swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,  # Swagger UI static files will be mapped to '{SWAGGER_URL}/dist/'
    SWAGGER_PATH,
    config={  # Swagger UI config overrides
        'app_name': "Ner Service"
    },
)

app.register_blueprint(swaggerui_blueprint)


@app.errorhandler(404)
def page_not_found(e):
    response = {}
    response['status'] = "Alamat yang anda tuju tidak tersedia"
    code = 404

    return Response(json_util.dumps(response), status=code, mimetype='application/json')


@app.errorhandler(500)
def server_error(e):
    response = {}
    response['status'] = "Oops Something Wrong!"
    response['error'] = str(e)
    code = 500

    return Response(json_util.dumps(response), status=code, mimetype='application/json')

@app.route('/')
def index():
    response = {}
    response['status'] = "Ner Api"
    code = 200
    return Response(json_util.dumps(response), status=code, mimetype='application/json')


@app.errorhandler(HTTPException)
def handle_exception(e):
    """Return JSON instead of HTML for HTTP errors."""
    response = e.get_response()
    response.data = json_util.dumps({
        "code": e.code,
        "name": e.name,
        "description": e.description,
    })
    response.content_type = "application/json"
    return response


@app.route('/ping')
def ping():
    response = {}
    code = 200
    response['status'] = "Pong"
    return Response(json_util.dumps(response), status=code, mimetype='application/json')

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
