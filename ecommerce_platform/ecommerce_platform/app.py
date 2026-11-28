from flask import Flask, render_template, send_from_directory
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

from backend.models.models import db
from backend.api.routes import api
    
def create_app():
    app = Flask(
        __name__,
        template_folder="frontend/templates",
        static_folder="frontend/static"
    )

    # Configuration
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret")
    app.config["JWT_SECRET_KEY"] = os.getenv(
        "JWT_SECRET_KEY",
        "jwt-dev-secret"
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL",
        "sqlite:///ecommerce.db"
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Initialize Extensions
    db.init_app(app)
    JWTManager(app)
    Bcrypt(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Register Blueprint
    app.register_blueprint(api, url_prefix="/api")

    @app.route("/purchase-tracker")
    def purchase_tracker():
        return render_template("purchase_tracker.html")

    @app.route("/")
    def home():
        return render_template("index.html")

    return app



def init_db():
    """Create and seed database"""

    app = create_app()

    with app.app_context():
        db.create_all()

        from backend.models.models import (
            User,
            Category,
            Product,
            Order,
            OrderItem,
            CustomerBehavior
        )

        if User.query.first() is None:
            try:
                from backend.utils.seeder import seed_database

                seed_database(
                    db,
                    User,
                    Category,
                    Product,
                    Order,
                    OrderItem,
                    CustomerBehavior
                )

                print("✅ Database seeded successfully.")

            except Exception as e:
                print(f"❌ Database seeding failed: {e}")

        else:
            print("📦 Database already seeded.")

    return app


