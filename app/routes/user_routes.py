from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.user_service import get_user_profile

user_bp = Blueprint('user_routes', __name__)

@user_bp.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    user = get_jwt_identity()
    profile_data, status_code = get_user_profile(user['id'], user['role'])
    return jsonify(profile_data), status_code
