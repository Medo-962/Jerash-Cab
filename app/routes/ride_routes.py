from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.ride_service import estimate_price, create_ride_request, get_recent_rides
from app.services.map_service import get_directions_route

ride_bp = Blueprint('ride_routes', __name__)

@ride_bp.route('/history', methods=['GET'])
@jwt_required()
def history():
    user = get_jwt_identity()
    rides, status = get_recent_rides(user['id'], user['role'])
    return jsonify({"history": rides}), status

@ride_bp.route('/route', methods=['POST'])
@jwt_required()
def route():
    data = request.get_json()
    origin = data.get('origin')
    destination = data.get('destination')
    
    if not origin or not destination:
         return jsonify({"error": "Missing origin or destination"}), 400
         
    route_data = get_directions_route(origin, destination)
    if route_data:
        return jsonify(route_data), 200
    return jsonify({"error": "Could not fetch route details."}), 400

@ride_bp.route('/estimate', methods=['POST'])
@jwt_required()
def estimate():
    data = request.get_json()
    origin = data.get('origin') # can be "lat,lng" or string address
    destination = data.get('destination')
    
    if not origin or not destination:
         return jsonify({"error": "Missing origin or destination"}), 400
         
    response, status_code = estimate_price(origin, destination)
    return jsonify(response), status_code

@ride_bp.route('/request', methods=['POST'])
@jwt_required()
def request_ride():
    user = get_jwt_identity()
    if user['role'] != 'rider':
        return jsonify({"error": "Only riders can request a ride"}), 403
        
    data = request.get_json()
    
    required_fields = ['pickupAddress', 'dropoffAddress', 'pickupLat', 'pickupLng', 'dropoffLat', 'dropoffLng']
    if not all(field in data for field in required_fields):
         return jsonify({"error": "Missing required location data"}), 400
         
    response, status_code = create_ride_request(user['id'], data)
    
    # Ideally, after successfully creating the ride DB entry,
    # we trigger the dispatching socket event.
    if status_code == 201:
        # We will trigger the dispatch process from the routes, or via sockets.
        # For a clean architecture, we can emit an internal event here, 
        # but importing socketio and emitting to clients is easiest.
        from app.sockets.dispatch_sockets import dispatch_ride
        dispatch_ride(response['rideID'], data)
        
    return jsonify(response), status_code
