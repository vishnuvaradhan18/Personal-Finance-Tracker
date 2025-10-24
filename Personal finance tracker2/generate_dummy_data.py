from app import app, db
from models import User, BankAccount, BankTransaction
from datetime import datetime, timedelta
import random

def generate_dummy_bank_data(user_id=1):
    """Generate dummy bank accounts and transactions"""
    
    with app.app_context():
        # Check if user exists
        user = User.query.get(user_id)
        if not user:
            print(f"❌ User with ID {user_id} not found!")
            print("Please login to the app first to create a user.")
            return
        
        print(f"✅ Found user: {user.name}")
        
        # Clear existing bank data for this user (optional)
        BankTransaction.query.filter_by(user_id=user_id).delete()
        BankAccount.query.filter_by(user_id=user_id).delete()
        db.session.commit()
        print("🗑️  Cleared existing bank data")
        
        # Create dummy bank accounts
        banks = [
            {
                'bank_name': 'State Bank of India',
                'account_number': '30123456789',
                'account_holder_name': user.name,
                'ifsc_code': 'SBIN0001234',
                'account_type': 'Savings',
                'balance': 45000.00,
                'is_primary': True
            },
            {
                'bank_name': 'HDFC Bank',
                'account_number': '50298765432',
                'account_holder_name': user.name,
                'ifsc_code': 'HDFC0002345',
                'account_type': 'Current',
                'balance': 28000.00,
                'is_primary': False
            },
            {
                'bank_name': 'ICICI Bank',
                'account_number': '62345678901',
                'account_holder_name': user.name,
                'ifsc_code': 'ICIC0003456',
                'account_type': 'Savings',
                'balance': 15000.00,
                'is_primary': False
            }
        ]
        
        created_accounts = []
        for bank_data in banks:
            account = BankAccount(
                user_id=user_id,
                bank_name=bank_data['bank_name'],
                account_number=bank_data['account_number'],
                account_holder_name=bank_data['account_holder_name'],
                ifsc_code=bank_data['ifsc_code'],
                account_type=bank_data['account_type'],
                balance=bank_data['balance'],
                is_primary=bank_data['is_primary'],
                last_synced=datetime.now()
            )
            db.session.add(account)
            db.session.commit()
            created_accounts.append(account)
            print(f"✅ Created bank account: {account.bank_name}")
        
        # Transaction templates for realistic data
        transaction_templates = {
            'income': [
                ('Salary Credit - Company', 50000, 55000),
                ('Freelance Payment - Upwork', 15000, 25000),
                ('Interest Credit', 200, 500),
                ('Dividend Credit', 1000, 3000),
                ('Cashback Credit', 50, 200),
                ('Refund Credit - Amazon', 500, 2000),
                ('Gift Transfer', 2000, 5000),
            ],
            'expense': [
                ('UPI Payment - Swiggy Food Delivery', 250, 800),
                ('UPI Payment - Zomato', 300, 900),
                ('Card Payment - Amazon Shopping', 1000, 5000),
                ('Card Payment - Flipkart', 800, 4000),
                ('UPI Payment - BigBasket Groceries', 1500, 3000),
                ('ATM Withdrawal', 2000, 5000),
                ('NEFT Transfer - Rent Payment', 8000, 15000),
                ('UPI Payment - Uber Ride', 150, 400),
                ('UPI Payment - Ola Cab', 120, 350),
                ('Card Payment - Netflix Subscription', 199, 799),
                ('Card Payment - Amazon Prime', 299, 1499),
                ('Card Payment - Spotify Premium', 119, 149),
                ('UPI Payment - PhonePe Recharge', 200, 500),
                ('Bill Payment - Electricity', 800, 2000),
                ('Bill Payment - Internet Broadband', 500, 1200),
                ('Card Payment - BookMyShow', 300, 800),
                ('UPI Payment - Myntra Fashion', 1200, 4000),
                ('Card Payment - Dominos Pizza', 400, 1000),
                ('UPI Payment - Starbucks Coffee', 250, 600),
                ('Card Payment - DMart Shopping', 1500, 3500),
                ('UPI Payment - Medicine - PharmEasy', 500, 1500),
                ('Card Payment - Petrol Pump', 2000, 4000),
                ('UPI Payment - Gym Membership', 1000, 3000),
                ('Card Payment - Salon Services', 500, 1500),
                ('Bank Charges - SMS Charges', 50, 100),
            ]
        }
        
        # Generate transactions for each account
        total_transactions = 0
        
        for account in created_accounts:
            print(f"\n💳 Generating transactions for {account.bank_name}...")
            
            # Determine number of transactions (15-30 per account)
            num_transactions = random.randint(15, 30)
            current_balance = account.balance
            
            for i in range(num_transactions):
                # Decide if income or expense (80% expense, 20% income - realistic)
                trans_type = 'expense' if random.random() < 0.8 else 'income'
                
                # Pick random transaction template
                template = random.choice(transaction_templates[trans_type])
                description = template[0]
                min_amount = template[1]
                max_amount = template[2]
                
                # Generate random amount within range
                amount = round(random.uniform(min_amount, max_amount), 2)
                
                # Calculate balance
                if trans_type == 'credit' or trans_type == 'income':
                    current_balance += amount
                    display_type = 'credit'
                else:
                    current_balance -= amount
                    display_type = 'debit'
                
                # Generate transaction date (last 60 days)
                days_ago = random.randint(0, 60)
                trans_date = datetime.now() - timedelta(days=days_ago, 
                                                       hours=random.randint(0, 23),
                                                       minutes=random.randint(0, 59))
                
                # Generate unique transaction ID
                trans_id = f"TXN{random.randint(100000, 999999)}"
                
                # Create transaction
                transaction = BankTransaction(
                    bank_account_id=account.id,
                    user_id=user_id,
                    transaction_id=trans_id,
                    amount=amount,
                    transaction_type=display_type,
                    description=description,
                    balance_after=round(current_balance, 2),
                    transaction_date=trans_date,
                    is_imported=False
                )
                
                db.session.add(transaction)
                total_transactions += 1
            
            # Update account balance to final balance
            account.balance = round(current_balance, 2)
            db.session.commit()
            
            print(f"   ✅ Added {num_transactions} transactions")
            print(f"   💰 Final balance: ₹{account.balance:,.2f}")
        
        print(f"\n{'='*60}")
        print(f"🎉 SUCCESS! Generated dummy data:")
        print(f"   📊 Total Bank Accounts: {len(created_accounts)}")
        print(f"   💳 Total Transactions: {total_transactions}")
        print(f"{'='*60}")
        print("\n✨ You can now:")
        print("   1. Go to the 'Banks' tab in your app")
        print("   2. Click on any bank account")
        print("   3. Click 'Transactions' to view")
        print("   4. Select and import transactions!")

def show_statistics(user_id=1):
    """Show statistics of generated data"""
    with app.app_context():
        accounts = BankAccount.query.filter_by(user_id=user_id).all()
        
        print(f"\n{'='*60}")
        print("📊 BANK DATA STATISTICS")
        print(f"{'='*60}\n")
        
        total_balance = 0
        for account in accounts:
            trans_count = BankTransaction.query.filter_by(bank_account_id=account.id).count()
            total_balance += account.balance
            
            print(f"🏦 {account.bank_name}")
            print(f"   Account: {account.account_number}")
            print(f"   Balance: ₹{account.balance:,.2f}")
            print(f"   Transactions: {trans_count}")
            print()
        
        print(f"{'='*60}")
        print(f"💰 Total Balance Across All Accounts: ₹{total_balance:,.2f}")
        print(f"{'='*60}\n")

if __name__ == "__main__":
    print("\n" + "="*60)
    print("  🏦 DUMMY BANK DATA GENERATOR")
    print("="*60 + "\n")
    
    print("This will generate realistic bank accounts and transactions.")
    print("Make sure you have logged in to your app at least once!\n")
    
    user_input = input("Enter User ID (default is 1): ").strip()
    user_id = int(user_input) if user_input else 1
    
    confirm = input(f"\nGenerate dummy data for User ID {user_id}? (yes/no): ").strip().lower()
    
    if confirm in ['yes', 'y']:
        generate_dummy_bank_data(user_id)
        show_statistics(user_id)
    else:
        print("❌ Cancelled")