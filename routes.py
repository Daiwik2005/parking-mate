from flask import Flask, render_template,request,redirect,flash,url_for,session
from app import app
from models import User,db,ParkingLot,parking_spot,Book
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from sqlalchemy import or_
import random

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login')
def home():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')


def auth_required(f):
    @wraps(f)
    def check(*args, **kwargs):
        if 'user_id' not in session:
            flash('You need to login first!')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return check


def admin_required(f):
    @wraps(f)
    def check(*args, **kwargs):
        if 'user_id' not in session:
            flash('You need to login first!')
            return redirect(url_for('index'))
        user = User.query.get(session['user_id'])
        if user.is_admin is False:
            flash('You do not have permission to access this page!')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return check

@app.route('/admin_dashboard')
@auth_required
def admin_dashboard():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user and user.is_admin:
            parking_lots = ParkingLot.query.all()
            lots_data = []
            for lot in parking_lots:
                  slots = parking_spot.query.filter_by(lot_id=lot.Lot_id).all()
                  occupied_count = sum(1 for s in slots if s.is_occupied)
                  

                  lots_data.append({
                    "Lot_id": lot.Lot_id,
                    "Lot_name": lot.Lot_name,
                    "Lot_capacity": lot.Lot_capacity,
                    "occupied": occupied_count,
                    "slots": slots
                })

        return render_template('admin_dashboard.html', user=user, parking_lots=lots_data)
    return "access denied", 403


@app.route('/parking/edit/<int:lot_id>', methods=['GET','POST'])
@auth_required
def edit_lot(lot_id):
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user and user.is_admin:
            lot = ParkingLot.query.get(lot_id)
            if not lot:
                flash('Parking lot not found!')
                return redirect(url_for('admin_dashboard', user=user))
            
        if request.method == 'POST':
            lot.Lot_name = request.form.get('lot_name')
            lot.Lot_address = request.form.get('lot_address')
            lot.Lot_zipcode = request.form.get('lot_zipcode')
            lot.Lot_capacity = int(request.form.get('lot_capacity'))
            lot.Lot_price = float(request.form.get('lot_price'))

            db.session.commit()
            flash('Parking slot updated successfully!')
            return redirect(url_for('admin_dashboard', user=user))
        return render_template('create_slot.html', lot=lot, user=user)
    
@app.route('/parking/delete/<int:lot_id>')
@admin_required
def delete_lot(lot_id):
    lot= ParkingLot.query.get(lot_id)
    if not lot:
        flash('Parking lot not found!')
        return redirect(url_for('admin_dashboard'))
    parking_spot.query.filter_by(lot_id=lot.Lot_id).delete()
    db.session.delete(lot)
    db.session.commit()
    flash('Parking lot deleted successfully!')
    return redirect(url_for('admin_dashboard'))


@app.route("/search", methods=["GET", "POST"])
def se():
    search_by = request.args.get("search_by") 
    query = request.args.get("q", "").strip()

    results = []
    search_type = None
    if search_by == "lot":
        results = ParkingLot.query.filter(
            or_(
            ParkingLot.Lot_name.ilike(f"%{query}%"),
            ParkingLot.Lot_address.ilike(f"%{query}%"),
            ParkingLot.Lot_zipcode.ilike(f"%{query}%")
            )
        ).all()

        for lot in results:
            lot.occupied_count = sum(1 for spot in lot.spots if spot.is_occupied)
            lot.total_spots = lot.Lot_capacity
            lot.spots_list = lot.spots

        search_type = "lot"
    elif search_by == "user":
        results = User.query.filter(
            User.username.ilike(f"%{query}%")
        ).all()
        search_type = "user"

    return render_template(
        "search.html",
        results=results,
        search_type=search_type
    )


@app.route("/summary")
def summary():
    lot_names = []
    revenues = []
    available_counts = []
    occupied_counts = []
    parking_lots = ParkingLot.query.all()

    for lot in parking_lots:
        lot_names.append(lot.Lot_name)
        total_revenue = 0
        if hasattr(lot, 'transactions'):
            total_revenue = sum(t.amount for t in lot.transactions)
        revenues.append(total_revenue)
        available = sum(1 for s in lot.spots if not s.is_occupied)
        occupied = sum(1 for s in lot.spots if s.is_occupied)

        available_counts.append(available)
        occupied_counts.append(occupied)

    return render_template(
        "summary.html",
        lot_names=lot_names,
        revenues=revenues,
        available_counts=available_counts,
        occupied_counts=occupied_counts
    )

@app.route('/user_dashboard')
@auth_required
def user_dashboard():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        return render_template('user_dashboard.html', user=user)


@app.route('/login', methods=['POST'])
def login_post():
    username=request.form.get('username')
    password=request.form.get('password')
    
    if not username or not password:
        flash('Please enter both username and password!')
        return render_template('login.html')
    user=User.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.passhash, password):
        flash('Invalid username or password!')
        return render_template('login.html')
    if user.is_admin:
        session['user_id'] = user.id
        flash('Logged in successfully as Admin!')
        return redirect(url_for('admin_dashboard',user=user))
    session['user_id'] = user.id
    flash('Logged in successfully!')
    return redirect(url_for('user_dashboard'))
    
    
@app.route('/register', methods=['POST'])
def register_post():
    username = request.form.get('username')
    password = request.form.get('password')
    confirm_password = request.form.get('confirm_password')
    email = request.form.get('email')
    address = request.form.get('address')
    pincode = request.form.get('PinCode')
    if password != confirm_password:
        flash('Passwords do not match!')
        return render_template('register.html')
    
    if not username or not password:
        flash('Please enter both username and password!')
        return render_template('register.html')
    
    user=User.query.filter_by(username=username).first()

    if user:
        flash('Username already exists!')
        return render_template('register.html')
    password = generate_password_hash(password)
    new_user = User(username=username, passhash=password, email=email, address=address, zipcode=pincode)
    db.session.add(new_user)
    db.session.commit()
    flash('Registration successful! You can now log in.')
    session['user_id'] = new_user.id    
    
    return redirect(url_for('index'))

@app.route('/view_users')
def view_users():
    users= User.query.all()
    return render_template('view_users.html', users=users)

@app.route('/create_slot')
@auth_required
def create_slot():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user and user.is_admin:
            parking_slots = ParkingLot.query.all()
            return render_template('create_slot.html',parking_lot=parking_slots, user=user)
    return "access denied", 403

@app.route('/create_slot', methods=['POST'])
@auth_required
def slot():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user and user.is_admin:
            Lot_name = request.form.get('lot_name')
            Lot_address = request.form.get('lot_address')
            Lot_zipcode = request.form.get('lot_zipcode')
            Lot_capacity = request.form.get('lot_capacity')
            Lot_price = request.form.get('lot_price')

            if not (Lot_name and Lot_address and Lot_zipcode and Lot_capacity and Lot_price):
                flash('Please fill all fields!')
                return redirect(url_for('admin_dashboard', user=user))

            new_lot = ParkingLot(Lot_name=Lot_name, Lot_address=Lot_address, Lot_zipcode=Lot_zipcode,
                                 Lot_capacity=int(Lot_capacity), Lot_price=float(Lot_price))
            db.session.add(new_lot)
            db.session.commit()

            for i in range(1, int(Lot_capacity) + 1):
                spot = parking_spot(
                    lot_id=new_lot.Lot_id,
                    is_occupied=False
                )
                db.session.add(spot)
            db.session.commit()
            flash('Parking slot created successfully!')
            return redirect(url_for('admin_dashboard'))
    return "access denied", 403

@app.route("/spot/<int:spot_id>")
def view_spot(spot_id):
    spot = parking_spot.query.get_or_404(spot_id)
    return render_template("view_spot.html", spot=spot)

@app.route("/spot/delete/<int:spot_id>", methods=["POST"])
def delete_spot(spot_id):
    spot = parking_spot.query.get_or_404(spot_id)
    db.session.delete(spot)
    db.session.commit()
    flash("Parking spot deleted successfully!", "success")
    return redirect(url_for("list_parking_lots")) 


@app.route('/profile')
@auth_required
def profile():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user:
            return render_template('profile.html', user=user)
    return "access denied", 403

@app.route('/profile', methods=['POST'])
@auth_required
def update_profile():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user:
            user.username = request.form.get('username')
            user.email = request.form.get('email')
            user.address = request.form.get('address')
            user.zipcode = request.form.get('zipcode')
            current_password = request.form.get('current password')
            if current_password and not check_password_hash(user.passhash, current_password):
                flash('Current password is incorrect!')
                return redirect(url_for('profile'))
            new_password = request.form.get('new password') 
            if new_password:
                user.passhash = generate_password_hash(new_password)
            if not (user.username and user.email and user.address and user.zipcode):
                flash('Please fill all fields!')
                return redirect(url_for('profile'))
            db.session.add(user)
            db.session.commit()
            flash('Profile updated successfully!')
            return redirect(url_for('profile'))
    return "access denied", 403

@app.route('/users')
@auth_required
def users():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user and user.is_admin:
            users = User.query.all()
            return render_template('users.html', users=users, user=user)
    return "access denied", 403

@app.route('/search')
def sea():
    return render_template('search.html')


@app.route('/logout')
@auth_required
def logout():
    session.pop('user_id')
    flash('You have logged out successfully!')
    return redirect(url_for('index'))
    

@app.route('/delete/<int:userid>')
@admin_required
def delete_user(userid):
    user = User.query.get(userid)
    if user:
        db.session.delete(user)
        db.session.commit()
        flash('User deleted successfully!')
    else:
        flash('User not found!')
    return redirect(url_for('users'))

@app.route('/booking/<int:lotid>')
@auth_required
def booking_form(lotid):
    lot= ParkingLot.query.get(lotid)
    if not lot:
        flash('Parking lot not found!')
        return redirect(url_for('index'))
    return render_template('booking.html', lot_name=lot.Lot_name, lot_price=lot.Lot_price, lot_id=lotid)
    

@app.route('/book_spot_in_lot/<int:lot_id>', methods=['POST'])
@auth_required
def book_spot_in_lot(lot_id):
    lot = ParkingLot.query.get(lot_id)
    if not lot:
        flash('Parking lot not found!')
        return redirect(url_for('search'))
    available_spots = parking_spot.query.filter_by(lot_id=lot_id, is_occupied=False).all()
    if not available_spots:
        flash('No available spots in this parking lot!')
        return redirect(url_for('search'))
    spot = random.choice(available_spots)
    spot.is_occupied = True
    user_id = session['user_id']
    vehicle_number = request.form.get('vehicle_number')
    start_time = request.form.get('start_time')
    end_time = request.form.get('end_time')
    total_price = lot.Lot_price  

    new_booking = Book(
        user_id=user_id,
        spot_id=spot.spot_id,
        vehicle_number=vehicle_number,
        start_time=int(start_time),
        end_time=int(end_time),
        total_price=total_price
    )
    db.session.add(new_booking)
    db.session.commit()
    flash(f'Parking spot {spot.spot_id} booked successfully!')
    return redirect(url_for('user_dashboard'))
