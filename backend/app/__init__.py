from flask import Flask
from flask_cors import CORS
from backend.app.models import db

def create_app():
    app = Flask(__name__)
    CORS(app)

    # --- UPDATE THIS LINE TO CONNECT TO MYSQL ---
    # Format: mysql+mysqlconnector://username:password@host:port/database_name
    # Assuming your username is 'root' and database is 'claim_pricing_business'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:root@localhost/claim_pricing_business'
    
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    with app.app_context():
        # Note: We comment out db.create_all() because you already built tables in Workbench!
        # db.create_all() 
        pass

    from backend.app.routes import api
    app.register_blueprint(api, url_prefix='/api')

    return app