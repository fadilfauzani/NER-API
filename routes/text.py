from flask import Blueprint, request, Response
from helper.request import Return400Response
from modules.model import  getNerModel
from bson import json_util
import logging

text_blueprint = Blueprint('text', __name__)

model = getNerModel()

@text_blueprint.route('/ner', methods=['POST'])
def Ner():
    # text = request.json.text if request.json and request.json.get('text', None) else None
    text = request.json.get('text', None) if request.json else None
    if text is None:
       return Return400Response('Field text is Required') 

    try:
        result = model.One(text)
        response = {}

        response['status'] = "Success"
        if result is not None:
            response['entities'] = result

        return Response(json_util.dumps(response), status=200, mimetype='application/json')
    except Exception as e:
        logging.error(e)
        return Return400Response()

@text_blueprint.route('/ner/batch', methods=['POST'])
def NerBatch():
    # objs = request.json.berita if request.json and request.json.get('berita', None) else None
    objs = request.json.get('berita', None) if request.json else None
    if objs is None:
       return Return400Response('Field berita is Required') 

    try:
        response = {}
        ar = []
        check = all( x.get('text', None) and x.get('id', None) for x in objs )
        if (not check):
            return Return400Response('Not every element has Text or Id')
        results = model.Batch([o['text'] for o in objs])
        for i, obj in enumerate(objs):
            id = obj['id']
            result = results[i]

            ar.append(
                    {
                        "id" : id,
                        "entities": result
                        }
                    )

        response['status'] = "Success"
        response['berita'] = ar
        return Response(json_util.dumps(response), status=200, mimetype='application/json')
    except Exception as e:
        logging.error(e)
        return Return400Response()









