from app import db

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False)
    course = db.Column(db.String(120), nullable=False)
    year = db.Column(db.Integer, nullable=False, default=1)
