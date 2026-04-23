from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from boto3.dynamodb.conditions import Key
import uuid
from connect import table_orders
from datetime import datetime

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/orders', methods=['POST'])
def create_order():
    data = request.json
    item = {
        'user_id': data.get('user_id'),
        'order_id': str(uuid.uuid4()),
        'restaurant': data.get('restaurant'),
        'total_price': data.get('total_price', 0),
        'status': 'EN_ATTENTE',
        'created_at': datetime.now().isoformat()
    }
    table_orders.put_item(Item=item)
    return jsonify(item), 201

@app.route('/orders/<user_id>', methods=['GET'])
def get_orders(user_id):
    response = table_orders.query(KeyConditionExpression=Key('user_id').eq(user_id))
    return jsonify({"orders": response.get('Items', [])}), 200

@app.route('/orders/<user_id>/<order_id>/status', methods=['PUT'])
def update_status(user_id, order_id):
    new_status = request.json.get('status')
    table_orders.update_item(
        Key={'user_id': user_id, 'order_id': order_id},
        UpdateExpression="set #st = :s",
        ExpressionAttributeNames={'#st': 'status'},
        ExpressionAttributeValues={':s': new_status}
    )
    return jsonify({"message": "Mis à jour"})

@app.route('/orders/<user_id>/<order_id>', methods=['DELETE'])
def delete_order(user_id, order_id):
    table_orders.delete_item(Key={'user_id': user_id, 'order_id': order_id})
    return jsonify({"message": "Supprimé"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True, port=5001) # J'ai ajouté le port pour la dockerisation, pour que ça bloque pas