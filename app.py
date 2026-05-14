from flask import Flask
from models import db
from routes import register_routes

app = Flask(__name__)

# Конфигурация базы данных
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///chickens.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Инициализируем базу данных
db.init_app(app)

# Регистрируем маршруты
register_routes(app)

# Создаём базу данных при запуске
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)
