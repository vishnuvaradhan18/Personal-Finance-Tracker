from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from config import Config
from models import db, User, Transaction, Goal, Reminder
from datetime import datetime, timedelta
from sqlalchemy import func, extract
import random

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

db.init_app(app)

# Motivational quotes
SAVING_TIPS = [
    "💡 Track every expense, no matter how small!",
    "🎯 Set specific financial goals and visualize your success.",
    "🍽️ Cook at home more often - it's healthier and cheaper!",
    "📱 Use student discounts wherever possible.",
    "💰 Save at least 20% of any income you receive.",
    "🚶 Walk or bike when possible - save money and stay fit!",
    "📚 Buy used textbooks or use digital versions.",
    "☕ Limit coffee shop visits - make your own coffee!",
    "🎬 Look for free entertainment options on campus.",
    "💳 Avoid impulse purchases - wait 24 hours before buying."
]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/init', methods=['POST'])
def initialize_user():
    data = request.json
    user = User.query.filter_by(student_id=data['student_id']).first()
    
    if not user:
        user = User(
            name=data['name'],
            student_id=data['student_id'],
            email=data['email'],
            balance=data.get('initial_balance', 0.0),
            monthly_income=data.get('monthly_income', 0.0)
        )
        db.session.add(user)
        db.session.commit()
    
    return jsonify({'success': True, 'user_id': user.id})

@app.route('/api/dashboard/<int:user_id>')
def get_dashboard(user_id):
    user = User.query.get_or_404(user_id)
    
    # Get current month transactions
    current_month = datetime.now().month
    current_year = datetime.now().year
    
    transactions = Transaction.query.filter(
        Transaction.user_id == user_id,
        extract('month', Transaction.date) == current_month,
        extract('year', Transaction.date) == current_year
    ).all()
    
    total_income = sum(t.amount for t in transactions if t.transaction_type == 'income')
    total_expenses = sum(t.amount for t in transactions if t.transaction_type == 'expense')
    
    return jsonify({
        'balance': user.balance,
        'monthly_income': total_income,
        'monthly_expenses': total_expenses,
        'saving_tip': random.choice(SAVING_TIPS),
        'user_name': user.name
    })

@app.route('/api/transactions/<int:user_id>')
def get_transactions(user_id):
    transactions = Transaction.query.filter_by(user_id=user_id).order_by(Transaction.date.desc()).limit(50).all()
    
    return jsonify([{
        'id': t.id,
        'amount': t.amount,
        'category': t.category,
        'payment_mode': t.payment_mode,
        'transaction_type': t.transaction_type,
        'note': t.note,
        'date': t.date.strftime('%Y-%m-%d %H:%M')
    } for t in transactions])

@app.route('/api/transactions', methods=['POST'])
def add_transaction():
    data = request.json
    
    transaction = Transaction(
        user_id=data['user_id'],
        amount=float(data['amount']),
        category=data['category'],
        payment_mode=data['payment_mode'],
        transaction_type=data['transaction_type'],
        note=data.get('note', '')
    )
    
    # Update user balance
    user = User.query.get(data['user_id'])
    if data['transaction_type'] == 'income':
        user.balance += float(data['amount'])
    else:
        user.balance -= float(data['amount'])
    
    db.session.add(transaction)
    db.session.commit()
    
    return jsonify({'success': True, 'transaction_id': transaction.id})

@app.route('/api/statistics/<int:user_id>')
def get_statistics(user_id):
    current_month = datetime.now().month
    current_year = datetime.now().year
    
    # Category-wise spending
    category_stats = db.session.query(
        Transaction.category,
        func.sum(Transaction.amount).label('total')
    ).filter(
        Transaction.user_id == user_id,
        Transaction.transaction_type == 'expense',
        extract('month', Transaction.date) == current_month,
        extract('year', Transaction.date) == current_year
    ).group_by(Transaction.category).all()
    
    # Last 6 months trend
    six_months_ago = datetime.now() - timedelta(days=180)
    monthly_trend = db.session.query(
        extract('month', Transaction.date).label('month'),
        func.sum(Transaction.amount).label('total')
    ).filter(
        Transaction.user_id == user_id,
        Transaction.transaction_type == 'expense',
        Transaction.date >= six_months_ago
    ).group_by(extract('month', Transaction.date)).all()
    
    return jsonify({
        'category_stats': [{'category': c[0], 'amount': c[1]} for c in category_stats],
        'monthly_trend': [{'month': int(m[0]), 'amount': m[1]} for m in monthly_trend]
    })

@app.route('/api/goals/<int:user_id>')
def get_goals(user_id):
    goals = Goal.query.filter_by(user_id=user_id).all()
    
    return jsonify([{
        'id': g.id,
        'title': g.title,
        'target_amount': g.target_amount,
        'current_amount': g.current_amount,
        'progress': (g.current_amount / g.target_amount * 100) if g.target_amount > 0 else 0,
        'deadline': g.deadline.strftime('%Y-%m-%d') if g.deadline else None
    } for g in goals])

@app.route('/api/goals', methods=['POST'])
def add_goal():
    data = request.json
    
    goal = Goal(
        user_id=data['user_id'],
        title=data['title'],
        target_amount=float(data['target_amount']),
        deadline=datetime.strptime(data['deadline'], '%Y-%m-%d') if data.get('deadline') else None
    )
    
    db.session.add(goal)
    db.session.commit()
    
    return jsonify({'success': True, 'goal_id': goal.id})

@app.route('/api/goals/<int:goal_id>', methods=['PUT'])
def update_goal(goal_id):
    data = request.json
    goal = Goal.query.get_or_404(goal_id)
    
    goal.current_amount = float(data['current_amount'])
    db.session.commit()
    
    return jsonify({'success': True})

@app.route('/api/reminders/<int:user_id>')
def get_reminders(user_id):
    reminders = Reminder.query.filter_by(user_id=user_id, is_completed=False).order_by(Reminder.due_date).all()
    
    return jsonify([{
        'id': r.id,
        'title': r.title,
        'description': r.description,
        'due_date': r.due_date.strftime('%Y-%m-%d'),
        'is_overdue': r.due_date < datetime.now()
    } for r in reminders])

@app.route('/api/reminders', methods=['POST'])
def add_reminder():
    data = request.json
    
    reminder = Reminder(
        user_id=data['user_id'],
        title=data['title'],
        description=data.get('description', ''),
        due_date=datetime.strptime(data['due_date'], '%Y-%m-%d')
    )
    
    db.session.add(reminder)
    db.session.commit()
    
    return jsonify({'success': True, 'reminder_id': reminder.id})

@app.route('/api/reminders/<int:reminder_id>', methods=['DELETE'])
def delete_reminder(reminder_id):
    reminder = Reminder.query.get_or_404(reminder_id)
    reminder.is_completed = True
    db.session.commit()
    
    return jsonify({'success': True})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)