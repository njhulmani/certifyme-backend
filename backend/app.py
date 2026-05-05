from flask import Flask
from flask_cors import CORS
from extensions import db, jwt

def create_app():
    app = Flask(__name__)

    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
    app.config['JWT_SECRET_KEY'] = 'super-secret-key'

    db.init_app(app)
    jwt.init_app(app)
    CORS(app)

    from routes.auth import auth_bp
    from routes.opportunity import opp_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(opp_bp, url_prefix='/api/opportunities')
    
    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)