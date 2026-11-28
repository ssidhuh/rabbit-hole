from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from authlib.integrations.flask_client import OAuth

# Shared database instance
db = SQLAlchemy()

# Shared password hashing instance
bcrypt = Bcrypt()

# Shared OAuth instance
oauth = OAuth()