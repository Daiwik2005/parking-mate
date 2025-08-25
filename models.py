from app import app
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash
db=SQLAlchemy(app)

class User(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    username=db.Column(db.String(32),unique=True,nullable=False)
    email=db.Column(db.String(120),unique=True,nullable=False)
    passhash=db.Column(db.String(80),nullable=False)
    address=db.Column(db.String(200),nullable=False)
    zipcode=db.Column(db.String(20),nullable=False)
    is_admin=db.Column(db.Boolean,default=False,nullable=False)

class ParkingLot(db.Model):
    Lot_id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    Lot_name=db.Column(db.String(100),nullable=False)
    Lot_address=db.Column(db.String(200),nullable=False)
    Lot_zipcode=db.Column(db.String(20),nullable=False)
    Lot_capacity=db.Column(db.Integer,nullable=False)
    Lot_price=db.Column(db.Float,nullable=False)

class parking_spot(db.Model):
    spot_id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    lot_id=db.Column(db.Integer,db.ForeignKey('parking_lot.Lot_id'),nullable=False)
    is_occupied=db.Column(db.Boolean,default=False,nullable=False)
    lot=db.relationship('ParkingLot',backref='spots',lazy=True)

class Book(db.Model):
    booking_id=db.Column(db.Integer,primary_key=True)
    user_id=db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
    spot_id=db.Column(db.Integer,db.ForeignKey('parking_spot.spot_id'),nullable=False)
    vehicle_number=db.Column(db.String(20),nullable=False)
    start_time=db.Column(db.Integer,nullable=False)
    end_time=db.Column(db.Integer,nullable=False)
    total_price=db.Column(db.Float,nullable=False)

    user=db.relationship('User',backref='bookings', lazy=True)
    spot=db.relationship('parking_spot',backref='bookings', lazy=True)

with app.app_context():
    db.create_all()
    admin_user = User.query.filter_by(username='admin').first()
    if not admin_user:
        admin_user = User(username='admin', passhash=generate_password_hash('admin'),email='none', address='none', zipcode='none')
        admin_user.is_admin = True
        db.session.add(admin_user)
        db.session.commit()




