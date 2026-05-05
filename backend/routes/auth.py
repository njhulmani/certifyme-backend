from flask import Blueprint, request
from models import Admin
from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token
from datetime import datetime, timedelta
import uuid

auth_bp = Blueprint('auth', __name__)

# Signup route
@auth_bp.route('/signup', methods=['POST'])
def signup():
    data = request.json

    if not all([
        data.get('full_name'),
        data.get('email'),
        data.get('password'),
        data.get('confirm_password')
    ]):
        return {"error": "All fields are required"}, 400

    if data['password'] != data['confirm_password']:
        return {"error": "Passwords do not match"}, 400

    if len(data['password']) < 8:
        return {"error": "Password must be at least 8 characters"}, 400

    if Admin.query.filter_by(email=data['email']).first():
        return {"error": "Account already exists"}, 400

    # Create user
    admin = Admin(
        full_name=data['full_name'],
        email=data['email'],
        password=generate_password_hash(data['password'])
    )

    db.session.add(admin)
    db.session.commit()

    return {"message": "Signup successful"}, 201


# Login route
@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json

    if not data:
        return {"error": "No data provided"}, 400

    email = data.get('email')
    password = data.get('password')
    remember = data.get('remember', False)

    if not email or not password:
        return {"error": "Email and password required"}, 400

    admin = Admin.query.filter_by(email=email).first()

    if not admin or not check_password_hash(admin.password, password):
        return {"error": "Invalid email or password"}, 401

    # JWT token
    token = create_access_token(
        identity=str(admin.id),
        expires_delta=timedelta(days=7) if remember else timedelta(hours=1)
    )

    return {"access_token": token}


# Forgot password route
@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.json
    email = data.get('email')

    print("FORGOT PASSWORD CALLED WITH:", email)

    admin = Admin.query.filter_by(email=email).first()

    if admin:
        token = str(uuid.uuid4())

        admin.reset_token = token
        admin.reset_token_expiry = datetime.utcnow() + timedelta(hours=1)

        db.session.commit()
        # Send link
        print(f"RESET LINK: http://localhost:5500/reset-password.html?token={token}")

    return {
        "message": "If the email is registered, a reset link has been sent."
    }, 200


# Reset password route
@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.json

    token = data.get('token')
    new_password = data.get('new_password')

    admin = Admin.query.filter_by(reset_token=token).first()

    if not admin:
        return {"error": "Invalid or expired link"}, 400

    # check expiry
    if admin.reset_token_expiry < datetime.utcnow():
        return {"error": "Reset link has expired"}, 400

    # update password
    admin.password = generate_password_hash(new_password)

    # clear token
    admin.reset_token = None
    admin.reset_token_expiry = None

    db.session.commit()

    return {"message": "Password reset successful"}