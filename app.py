from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'expense-tracker-2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expenses.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# User Model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    expenses = db.relationship('Expense', backref='user', lazy=True)

# Expense Model
class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    date = db.Column(db.String(50), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'description': self.description,
            'amount': self.amount,
            'category': self.category,
            'type': self.type,
            'date': self.date
        }

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

with app.app_context():
    db.create_all()

# Routes
@app.route('/')
@login_required
def index():
    return render_template('index.html', username=current_user.username)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user:
            return render_template('signup.html', error='Email already exists!')
        new_user = User(
            username=username,
            email=email,
            password=generate_password_hash(password)
        )
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password, password):
            return render_template('login.html', error='Wrong email or password!')
        login_user(user)
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/expenses', methods=['GET'])
@login_required
def get_expenses():
    expenses = Expense.query.filter_by(user_id=current_user.id).all()
    return jsonify([e.to_dict() for e in expenses])

@app.route('/expenses', methods=['POST'])
@login_required
def add_expense():
    data = request.get_json()

    # Smart keyword categorization
    description = data['description'].lower()
    if any(word in description for word in ['food', 'lunch', 'dinner', 'breakfast', 'restaurant', 'eat', 'pizza', 'burger', 'coffee', 'tea', 'snack', 'grocery', 'groceries']):
        category = 'Food'
    elif any(word in description for word in ['uber', 'ola', 'bus', 'train', 'auto', 'cab', 'petrol', 'fuel', 'metro', 'flight', 'travel']):
        category = 'Transport'
    elif any(word in description for word in ['amazon', 'flipkart', 'shopping', 'clothes', 'shirt', 'shoes', 'dress', 'buy', 'purchase']):
        category = 'Shopping'
    elif any(word in description for word in ['movie', 'netflix', 'spotify', 'game', 'entertainment', 'concert', 'party', 'fun']):
        category = 'Entertainment'
    elif any(word in description for word in ['doctor', 'medicine', 'hospital', 'health', 'gym', 'pharmacy', 'medical']):
        category = 'Health'
    elif any(word in description for word in ['course', 'book', 'education', 'school', 'college', 'tuition', 'study', 'learn']):
        category = 'Education'
    elif any(word in description for word in ['rent', 'electricity', 'water', 'bill', 'wifi', 'internet', 'phone', 'recharge']):
        category = 'Bills'
    elif any(word in description for word in ['salary', 'income', 'bonus', 'freelance', 'payment received']):
        category = 'Income'
    else:
        category = 'Other'

    new_expense = Expense(
        description=data['description'],
        amount=data['amount'],
        category=category,
        type=data['type'],
        date=datetime.now().strftime('%Y-%m-%d'),
        user_id=current_user.id
    )
    db.session.add(new_expense)
    db.session.commit()
    return jsonify(new_expense.to_dict())

@app.route('/expenses/<int:expense_id>', methods=['DELETE'])
@login_required
def delete_expense(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    db.session.delete(expense)
    db.session.commit()
    return jsonify({'message': 'Deleted'})

if __name__ == '__main__':
    app.run(debug=True)