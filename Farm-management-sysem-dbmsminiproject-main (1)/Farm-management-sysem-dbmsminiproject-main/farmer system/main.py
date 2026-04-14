from flask import Flask, render_template, request, session, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, login_user, logout_user, LoginManager, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

# App setup
app = Flask(__name__)
app.secret_key = 'harshithbhaskar'

# Database config
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:@localhost/farmers1'
db = SQLAlchemy(app)

# Login manager
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ================== MODELS ==================

class Test(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))

class Farming(db.Model):
    fid = db.Column(db.Integer, primary_key=True)
    farmingtype = db.Column(db.String(100))

class Addagroproducts(db.Model):
    pid = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50))
    email = db.Column(db.String(50))
    productname = db.Column(db.String(100))
    productdesc = db.Column(db.String(300))
    price = db.Column(db.Integer)

class Trig(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fid = db.Column(db.String(100))
    action = db.Column(db.String(100))
    timestamp = db.Column(db.String(100))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50))
    email = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(1000))

class Register(db.Model):
    rid = db.Column(db.Integer, primary_key=True)
    farmername = db.Column(db.String(50))
    adharnumber = db.Column(db.String(50))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(50))
    phonenumber = db.Column(db.String(50))
    address = db.Column(db.String(100))
    farming = db.Column(db.String(50))

# ================== ROUTES ==================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/farmerdetails')
@login_required
def farmerdetails():
    query = Register.query.all()
    return render_template('farmerdetails.html', query=query)

@app.route('/agroproducts')
def agroproducts():
    query = Addagroproducts.query.all()
    return render_template('agroproducts.html', query=query)

@app.route('/addagroproduct', methods=['GET', 'POST'])
@login_required
def addagroproduct():
    if request.method == "POST":
        products = Addagroproducts(
            username=request.form.get('username'),
            email=request.form.get('email'),
            productname=request.form.get('productname'),
            productdesc=request.form.get('productdesc'),
            price=request.form.get('price')
        )
        db.session.add(products)
        db.session.commit()
        flash("Product Added", "info")
        return redirect('/agroproducts')

    return render_template('addagroproducts.html')

@app.route('/triggers')
@login_required
def triggers():
    query = Trig.query.all()
    return render_template('triggers.html', query=query)

@app.route('/addfarming', methods=['GET', 'POST'])
@login_required
def addfarming():
    if request.method == "POST":
        farmingtype = request.form.get('farming')
        existing = Farming.query.filter_by(farmingtype=farmingtype).first()

        if existing:
            flash("Farming Type Already Exists", "warning")
            return redirect('/addfarming')

        new_farming = Farming(farmingtype=farmingtype)
        db.session.add(new_farming)
        db.session.commit()
        flash("Farming Added", "success")

    return render_template('farming.html')

@app.route('/delete/<int:rid>')
@login_required
def delete(rid):
    post = Register.query.get(rid)
    db.session.delete(post)
    db.session.commit()
    flash("Deleted Successfully", "warning")
    return redirect('/farmerdetails')

@app.route('/edit/<int:rid>', methods=['GET', 'POST'])
@login_required
def edit(rid):
    post = Register.query.get(rid)
    farming = Farming.query.all()

    if request.method == "POST":
        post.farmername = request.form.get('farmername')
        post.adharnumber = request.form.get('adharnumber')
        post.age = request.form.get('age')
        post.gender = request.form.get('gender')
        post.phonenumber = request.form.get('phonenumber')
        post.address = request.form.get('address')
        post.farming = request.form.get('farmingtype')

        db.session.commit()
        flash("Updated Successfully", "success")
        return redirect('/farmerdetails')

    return render_template('edit.html', posts=post, farming=farming)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == "POST":
        username = request.form.get('username')
        email = request.form.get('email')
        password = generate_password_hash(request.form.get('password'))

        user = User.query.filter_by(email=email).first()
        if user:
            flash("Email Already Exists", "warning")
            return redirect('/signup')

        newuser = User(username=username, email=email, password=password)
        db.session.add(newuser)
        db.session.commit()

        flash("Signup Successful. Please Login", "success")
        return redirect('/login')

    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Login Successful", "primary")
            return redirect(url_for('index'))
        else:
            flash("Invalid Credentials", "danger")

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Logged Out Successfully", "warning")
    return redirect('/login')

@app.route('/register', methods=['GET', 'POST'])
@login_required
def register():
    farming = Farming.query.all()

    if request.method == "POST":
        new_farmer = Register(
            farmername=request.form.get('farmername'),
            adharnumber=request.form.get('adharnumber'),
            age=request.form.get('age'),
            gender=request.form.get('gender'),
            phonenumber=request.form.get('phonenumber'),
            address=request.form.get('address'),
            farming=request.form.get('farmingtype')
        )
        db.session.add(new_farmer)
        db.session.commit()
        return redirect('/farmerdetails')

    return render_template('farmer.html', farming=farming)

@app.route('/test')
def test():
    try:
        Test.query.all()
        return 'Database Connected'
    except:
        return 'Database Not Connected'

# Run app
if __name__ == "__main__":
    app.run(debug=True)