from flask import Response
from bson import json_util
def Return404Response():
    response = {}
    response['status'] = "Data tidak ditemukan"
    code = 404

    return Response(json_util.dumps(response), status=code, mimetype='application/json')

def Return400Response(message = None):
    response = {}
    response['status'] = "Bad Request"
    if message is not None:
        response['message'] = message

    code = 400

    return Response(json_util.dumps(response), status=code, mimetype='application/json')

def Return200PagedResponse(result, params, total, total_page):
    response = {}

    response['status'] = "Success"
    response['data'] = result
    response['page_info'] =  {
                                'page': params['page'],
                                'page_size': params['page_size'],
                                'item': len(result),
                                'total_item': total,
                                'total_page': total_page
                            }

    return Response(json_util.dumps(response), status=200, mimetype='application/json')

def Return200Response(result = None):
    response = {}

    response['status'] = "Success"
    if result is not None:
        response['data'] = result

    return Response(json_util.dumps(response), status=200, mimetype='application/json')
