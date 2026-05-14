from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class ChickenBreed(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    origin = db.Column(db.String(100))
    egg_production = db.Column(db.Integer)
    egg_weight = db.Column(db.Float)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(200))

    def __repr__(self):
        return f'<ChickenBreed {self.name}>'


