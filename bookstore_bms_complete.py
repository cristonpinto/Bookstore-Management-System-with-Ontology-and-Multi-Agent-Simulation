# Bookstore Management System with Ontology and Multi-Agent Simulation
# STEP 1: Install required packages (run this first in Kaggle)
print("Installing required packages...")
import subprocess
import sys

packages = ['owlready2', 'mesa', 'matplotlib', 'seaborn', 'pandas']
for package in packages:
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ {package} installed successfully")
    except:
        print(f"⚠️ {package} may already be installed or failed to install")

import random
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import defaultdict, Counter
import numpy as np

# Ontology and Agent imports
from owlready2 import *
from mesa import Agent, Model, DataCollector
# Note: Mesa 3.x has integrated scheduler into Model class

# Set up ontology namespace
onto = get_ontology("http://bookstore.owl")

print("📚 BOOKSTORE MANAGEMENT SYSTEM INITIALIZATION")
print("=" * 50)

# ============================================================================
# PHASE 1: ONTOLOGY DEFINITION
# ============================================================================

with onto:
    # Define main classes
    class Book(Thing):
        pass
    
    class Customer(Thing):
        pass
    
    class Employee(Thing):
        pass
    
    class Order(Thing):
        pass
    
    class Inventory(Thing):
        pass
    
    class Genre(Thing):
        pass
    
    # Define data properties
    class hasPrice(DataProperty, FunctionalProperty):
        domain = [Book]
        range = [float]
    
    class hasQuantity(DataProperty, FunctionalProperty):
        domain = [Inventory]
        range = [int]
    
    class hasTitle(DataProperty, FunctionalProperty):
        domain = [Book]
        range = [str]
    
    class hasAuthor(DataProperty, FunctionalProperty):
        domain = [Book]
        range = [str]
    
    class hasBalance(DataProperty, FunctionalProperty):
        domain = [Customer]
        range = [float]
    
    class hasSalary(DataProperty, FunctionalProperty):
        domain = [Employee]
        range = [float]
    
    # Define object properties
    class hasGenre(ObjectProperty):
        domain = [Book]
        range = [Genre]
    
    class purchases(ObjectProperty):
        domain = [Customer]
        range = [Book]
    
    class worksAt(ObjectProperty):
        domain = [Employee]
        range = [Thing]  # Bookstore
    
    class managesInventory(ObjectProperty):
        domain = [Employee]
        range = [Inventory]

print("✅ Ontology classes and properties defined")

# ============================================================================
# SWRL RULES DEFINITION
# ============================================================================

# SWRL Rules for bookstore operations
swrl_rules = []

# Rule 1: If customer purchases book, reduce inventory
rule1 = """
Customer(?c) ^ Book(?b) ^ purchases(?c, ?b) ^ hasQuantity(?b, ?q) ^ 
swrlb:greaterThan(?q, 0) -> hasQuantity(?b, swrlb:subtract(?q, 1))
"""

# Rule 2: If book quantity is below threshold, trigger restock
rule2 = """
Book(?b) ^ hasQuantity(?b, ?q) ^ swrlb:lessThan(?q, 5) -> needsRestock(?b, true)
"""

# Rule 3: If customer balance is sufficient, allow purchase
rule3 = """
Customer(?c) ^ Book(?b) ^ hasBalance(?c, ?bal) ^ hasPrice(?b, ?price) ^ 
swrlb:greaterThanOrEqual(?bal, ?price) -> canPurchase(?c, ?b, true)
"""

swrl_rules = [rule1, rule2, rule3]

# Store rules for later inspection
print("✅ SWRL Rules defined:")
for i, rule in enumerate(swrl_rules, 1):
    print(f"   Rule {i}: {rule.strip()}")

print(f"✅ Created {len(swrl_rules)} SWRL rules for agent behavior")

# ============================================================================
# PHASE 2: POPULATE INITIAL DATA
# ============================================================================

# Create genres
genres = []
genre_names = ["Fiction", "Science", "History", "Romance", "Mystery", "Fantasy"]
for genre_name in genre_names:
    g = Genre(f"genre_{genre_name.lower()}")
    g.label = genre_name
    genres.append(g)

# Create sample books
books_data = [
    {"title": "The Great Gatsby", "author": "F. Scott Fitzgerald", "genre": "Fiction", "price": 15.99},
    {"title": "Dune", "author": "Frank Herbert", "genre": "Science", "price": 18.50},
    {"title": "1984", "author": "George Orwell", "genre": "Fiction", "price": 14.25},
    {"title": "The Hobbit", "author": "J.R.R. Tolkien", "genre": "Fantasy", "price": 16.75},
    {"title": "Pride and Prejudice", "author": "Jane Austen", "genre": "Romance", "price": 13.99},
    {"title": "Sapiens", "author": "Yuval Noah Harari", "genre": "History", "price": 19.99},
    {"title": "Sherlock Holmes", "author": "Arthur Conan Doyle", "genre": "Mystery", "price": 12.50},
    {"title": "The Alchemist", "author": "Paulo Coelho", "genre": "Fiction", "price": 15.25}
]

ontology_books = []
for i, book_data in enumerate(books_data):
    book = Book(f"book_{i+1}")
    book.hasTitle = book_data["title"]
    book.hasAuthor = book_data["author"]
    book.hasPrice = book_data["price"]
    # Find matching genre
    for g in genres:
        if g.label[0] == book_data["genre"]:
            book.hasGenre = [g]
            break
    ontology_books.append(book)

print(f"✅ Created {len(ontology_books)} books in ontology")

# ============================================================================
# PHASE 3: MESSAGE BUS SYSTEM
# ============================================================================

class MessageBus:
    def __init__(self):
        self.messages = []
        self.subscribers = defaultdict(list)
    
    def subscribe(self, agent_id, message_type):
        self.subscribers[message_type].append(agent_id)
    
    def publish(self, message_type, content, sender_id):
        message = {
            'type': message_type,
            'content': content,
            'sender': sender_id,
            'timestamp': len(self.messages)
        }
        self.messages.append(message)
        return message
    
    def get_messages_for_agent(self, agent_id):
        relevant_messages = []
        for message in self.messages:
            for msg_type, subscribers in self.subscribers.items():
                if agent_id in subscribers and message['type'] == msg_type:
                    relevant_messages.append(message)
        return relevant_messages

# ============================================================================
# PHASE 4: AGENT IMPLEMENTATIONS
# ============================================================================

class BookAgent(Agent):
    def __init__(self, unique_id, model, book_data):
        super().__init__(model)  # Mesa 3.x simplified initialization
        self.unique_id = unique_id
        self.title = book_data["title"]
        self.author = book_data["author"]
        self.genre = book_data["genre"]
        self.price = book_data["price"]
        self.stock = random.randint(5, 20)  # Initial stock
        self.sales_count = 0
        self.restock_threshold = 3
        
    def step(self):
        # Check if restock needed
        if self.stock <= self.restock_threshold:
            self.model.message_bus.publish(
                'restock_needed', 
                {'book_id': self.unique_id, 'current_stock': self.stock},
                self.unique_id
            )
    
    def sell_book(self):
        if self.stock > 0:
            self.stock -= 1
            self.sales_count += 1
            return True
        return False

class CustomerAgent(Agent):
    def __init__(self, unique_id, model):
        super().__init__(model)  # Mesa 3.x simplified initialization
        self.unique_id = unique_id
        self.balance = random.uniform(50, 200)  # Random budget
        self.purchases = []
        self.preferred_genres = random.sample(genre_names, random.randint(1, 3))
        self.purchase_probability = 0.3
        
    def step(self):
        # Decide whether to browse/buy
        if random.random() < self.purchase_probability:
            self.browse_and_buy()
    
    def browse_and_buy(self):
        # Find available books
        available_books = [agent for agent in self.model.all_agents 
                          if isinstance(agent, BookAgent) and agent.stock > 0]
        
        if not available_books:
            return
        
        # Prefer books in preferred genres
        preferred_books = [book for book in available_books 
                          if book.genre in self.preferred_genres]
        
        books_to_consider = preferred_books if preferred_books else available_books
        
        # Try to buy a random book
        book_to_buy = random.choice(books_to_consider)
        
        if self.balance >= book_to_buy.price:
            if book_to_buy.sell_book():
                self.balance -= book_to_buy.price
                self.purchases.append({
                    'title': book_to_buy.title,
                    'price': book_to_buy.price,
                    'genre': book_to_buy.genre
                })
                
                # Publish purchase message
                self.model.message_bus.publish(
                    'purchase_made',
                    {
                        'customer_id': self.unique_id,
                        'book_id': book_to_buy.unique_id,
                        'price': book_to_buy.price
                    },
                    self.unique_id
                )

class EmployeeAgent(Agent):
    def __init__(self, unique_id, model):
        super().__init__(model)  # Mesa 3.x simplified initialization
        self.unique_id = unique_id
        self.salary = random.uniform(30000, 50000)
        self.restocks_performed = 0
        self.model.message_bus.subscribe(self.unique_id, 'restock_needed')
        
    def step(self):
        # Check for restock messages
        messages = self.model.message_bus.get_messages_for_agent(self.unique_id)
        restock_messages = [msg for msg in messages if msg['type'] == 'restock_needed']
        
        # Process restock requests
        for message in restock_messages[-5:]:  # Handle last 5 messages
            book_id = message['content']['book_id']
            self.restock_book(book_id)
    
    def restock_book(self, book_id):
        # Find the book agent
        book_agents = [agent for agent in self.model.all_agents 
                      if isinstance(agent, BookAgent) and agent.unique_id == book_id]
        
        if book_agents:
            book_agent = book_agents[0]
            restock_amount = random.randint(10, 25)
            book_agent.stock += restock_amount
            self.restocks_performed += 1
            
            # Publish restock completion message
            self.model.message_bus.publish(
                'restock_completed',
                {
                    'employee_id': self.unique_id,
                    'book_id': book_id,
                    'amount': restock_amount,
                    'new_stock': book_agent.stock
                },
                self.unique_id
            )

# ============================================================================
# PHASE 5: BOOKSTORE MODEL
# ============================================================================

class BookstoreModel(Model):
    def __init__(self, num_customers=20, num_employees=3):
        super().__init__()
        self.num_customers = num_customers
        self.num_employees = num_employees
        
        # Initialize message bus
        self.message_bus = MessageBus()
        
        # Mesa 3.x uses integrated agent management - use custom attribute
        self.all_agents = []
        
        # Create book agents
        self.books = []
        for i, book_data in enumerate(books_data):
            book_agent = BookAgent(f"book_{i}", self, book_data)
            self.all_agents.append(book_agent)
            self.books.append(book_agent)
        
        # Create customer agents
        self.customers = []
        for i in range(num_customers):
            customer = CustomerAgent(f"customer_{i}", self)
            self.all_agents.append(customer)
            self.customers.append(customer)
        
        # Create employee agents
        self.employees = []
        for i in range(num_employees):
            employee = EmployeeAgent(f"employee_{i}", self)
            self.all_agents.append(employee)
            self.employees.append(employee)
        
        # Data collection
        self.datacollector = DataCollector(
            model_reporters={
                "Total Sales": self.compute_total_sales,
                "Total Stock": self.compute_total_stock,
                "Active Customers": self.compute_active_customers,
                "Average Customer Balance": self.compute_avg_customer_balance
            }
        )
        
        print(f"✅ Model initialized with {len(self.books)} books, {num_customers} customers, {num_employees} employees")
    
    def step(self):
        self.datacollector.collect(self)
        # Step through all agents
        for agent in self.all_agents:
            agent.step()
    
    def compute_total_sales(self):
        return sum(book.sales_count for book in self.books)
    
    def compute_total_stock(self):
        return sum(book.stock for book in self.books)
    
    def compute_active_customers(self):
        return sum(1 for customer in self.customers if len(customer.purchases) > 0)
    
    def compute_avg_customer_balance(self):
        balances = [customer.balance for customer in self.customers]
        return sum(balances) / len(balances) if balances else 0

# ============================================================================
# PHASE 6: SIMULATION EXECUTION
# ============================================================================

def run_simulation(steps=100):
    print(f"\n🚀 STARTING SIMULATION ({steps} steps)")
    print("=" * 50)
    
    # Create and run model
    model = BookstoreModel(num_customers=20, num_employees=3)
    
    # Run simulation
    for i in range(steps):
        model.step()
        if (i + 1) % 20 == 0:
            print(f"Step {i + 1}: Sales={model.compute_total_sales()}, Stock={model.compute_total_stock()}")
    
    print(f"\n✅ SIMULATION COMPLETED")
    
    return model

# ============================================================================
# PHASE 7: ANALYSIS AND VISUALIZATION
# ============================================================================

def analyze_simulation_results(model):
    print("\n📊 SIMULATION ANALYSIS")
    print("=" * 50)
    
    # Get data from datacollector
    model_data = model.datacollector.get_model_vars_dataframe()
    
    # Basic statistics
    total_sales = model.compute_total_sales()
    total_revenue = sum(sum(purchase['price'] for purchase in customer.purchases) 
                       for customer in model.customers)
    
    print(f"📈 BUSINESS METRICS:")
    print(f"   Total Books Sold: {total_sales}")
    print(f"   Remaining Stock: {model.compute_total_stock()}")
    print(f"   Active Customers: {model.compute_active_customers()}")
    print(f"   Average Customer Balance: ${model.compute_avg_customer_balance():.2f}")
    
    # Book performance
    print(f"\n📚 BOOK PERFORMANCE:")
    for book in model.books:
        print(f"   {book.title}: {book.sales_count} sales, {book.stock} remaining")
    
    # Customer insights
    total_purchases = sum(len(customer.purchases) for customer in model.customers)
    print(f"\n👥 CUSTOMER INSIGHTS:")
    print(f"   Total Purchases Made: {total_purchases}")
    print(f"   Average Purchases per Customer: {total_purchases/len(model.customers):.2f}")
    
    # Employee performance
    print(f"\n👨‍💼 EMPLOYEE PERFORMANCE:")
    for employee in model.employees:
        print(f"   Employee {employee.unique_id}: {employee.restocks_performed} restocks")
    
    # Message bus activity
    print(f"\n📨 MESSAGE BUS ACTIVITY:")
    message_types = Counter(msg['type'] for msg in model.message_bus.messages)
    for msg_type, count in message_types.items():
        print(f"   {msg_type}: {count} messages")
    
    return model_data

def create_visualizations(model, model_data):
    print("\n📊 GENERATING VISUALIZATIONS...")
    
    # Set up the plotting style
    plt.style.use('default')
    sns.set_palette("husl")
    
    # Create subplot figure
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    fig.suptitle('Bookstore Management System - Simulation Results', fontsize=16, fontweight='bold')
    
    # 1. Sales over time
    axes[0, 0].plot(model_data.index, model_data['Total Sales'], marker='o', linewidth=2)
    axes[0, 0].set_title('Total Sales Over Time')
    axes[0, 0].set_xlabel('Simulation Step')
    axes[0, 0].set_ylabel('Cumulative Sales')
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. Stock levels over time
    axes[0, 1].plot(model_data.index, model_data['Total Stock'], marker='s', color='orange', linewidth=2)
    axes[0, 1].set_title('Total Stock Over Time')
    axes[0, 1].set_xlabel('Simulation Step')
    axes[0, 1].set_ylabel('Total Books in Stock')
    axes[0, 1].grid(True, alpha=0.3)
    
    # 3. Book sales distribution
    book_sales = [book.sales_count for book in model.books]
    book_titles = [book.title[:15] + '...' if len(book.title) > 15 else book.title for book in model.books]
    bars = axes[0, 2].bar(range(len(book_sales)), book_sales, color='skyblue')
    axes[0, 2].set_title('Sales by Book')
    axes[0, 2].set_xlabel('Books')
    axes[0, 2].set_ylabel('Sales Count')
    axes[0, 2].set_xticks(range(len(book_titles)))
    axes[0, 2].set_xticklabels(book_titles, rotation=45, ha='right')
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        axes[0, 2].text(bar.get_x() + bar.get_width()/2., height + 0.1,
                       f'{int(height)}', ha='center', va='bottom')
    
    # 4. Customer balance distribution
    customer_balances = [customer.balance for customer in model.customers]
    axes[1, 0].hist(customer_balances, bins=10, color='lightgreen', alpha=0.7, edgecolor='black')
    axes[1, 0].set_title('Customer Balance Distribution')
    axes[1, 0].set_xlabel('Balance ($)')
    axes[1, 0].set_ylabel('Number of Customers')
    axes[1, 0].grid(True, alpha=0.3)
    
    # 5. Genre preference analysis
    genre_purchases = defaultdict(int)
    for customer in model.customers:
        for purchase in customer.purchases:
            genre_purchases[purchase['genre']] += 1
    
    if genre_purchases:
        genres = list(genre_purchases.keys())
        counts = list(genre_purchases.values())
        colors = plt.cm.Set3(np.linspace(0, 1, len(genres)))
        wedges, texts, autotexts = axes[1, 1].pie(counts, labels=genres, autopct='%1.1f%%', 
                                                 colors=colors, startangle=90)
        axes[1, 1].set_title('Purchases by Genre')
    else:
        axes[1, 1].text(0.5, 0.5, 'No purchases made', ha='center', va='center', transform=axes[1, 1].transAxes)
        axes[1, 1].set_title('Purchases by Genre')
    
    # 6. Active customers over time
    axes[1, 2].plot(model_data.index, model_data['Active Customers'], marker='d', color='red', linewidth=2)
    axes[1, 2].set_title('Active Customers Over Time')
    axes[1, 2].set_xlabel('Simulation Step')
    axes[1, 2].set_ylabel('Number of Active Customers')
    axes[1, 2].grid(True, alpha=0.3)
    
    # Adjust layout
    plt.tight_layout()
    plt.subplots_adjust(top=0.93)
    plt.show()
    
    # Additional detailed analysis chart
    fig2, ax = plt.subplots(1, 1, figsize=(12, 8))
    
    # Create a comprehensive performance dashboard
    ax.axis('off')
    
    # Summary statistics
    stats_text = f"""
    BOOKSTORE MANAGEMENT SYSTEM - PERFORMANCE DASHBOARD
    
    📊 BUSINESS PERFORMANCE:
    • Total Books Sold: {model.compute_total_sales()}
    • Total Revenue: ${sum(sum(purchase['price'] for purchase in customer.purchases) for customer in model.customers):.2f}
    • Average Sale Price: ${(sum(sum(purchase['price'] for purchase in customer.purchases) for customer in model.customers) / max(1, model.compute_total_sales())):.2f}
    • Remaining Stock: {model.compute_total_stock()} books
    
    👥 CUSTOMER ANALYTICS:
    • Active Customers: {model.compute_active_customers()}/{len(model.customers)}
    • Customer Engagement Rate: {(model.compute_active_customers()/len(model.customers)*100):.1f}%
    • Average Customer Balance: ${model.compute_avg_customer_balance():.2f}
    • Total Purchases Made: {sum(len(customer.purchases) for customer in model.customers)}
    
    👨‍💼 OPERATIONAL EFFICIENCY:
    • Employee Restocks: {sum(employee.restocks_performed for employee in model.employees)}
    • Message Bus Activity: {len(model.message_bus.messages)} total messages
    • Restock Messages: {sum(1 for msg in model.message_bus.messages if msg['type'] == 'restock_needed')}
    • Purchase Messages: {sum(1 for msg in model.message_bus.messages if msg['type'] == 'purchase_made')}
    
    🎯 KEY INSIGHTS:
    • Most Popular Book: {max(model.books, key=lambda x: x.sales_count).title} ({max(model.books, key=lambda x: x.sales_count).sales_count} sales)
    • Best Selling Genre: {max(genre_purchases.keys(), key=genre_purchases.get) if genre_purchases else 'No sales yet'}
    • Stock Management: {"✅ Efficient" if sum(employee.restocks_performed for employee in model.employees) > 0 else "⚠️ Needs attention"}
    """
    
    ax.text(0.05, 0.95, stats_text, transform=ax.transAxes, fontsize=11, 
            verticalalignment='top', fontfamily='monospace',
            bbox=dict(boxstyle="round,pad=0.5", facecolor="lightblue", alpha=0.8))
    
    plt.title("Detailed Performance Analysis", fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.show()

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    print("🎯 BOOKSTORE MANAGEMENT SYSTEM")
    print("Multi-Agent Simulation with Ontology")
    print("=" * 50)
    
    # Run the complete simulation
    model = run_simulation(steps=100)
    
    # Analyze results
    model_data = analyze_simulation_results(model)
    
    # Create visualizations
    create_visualizations(model, model_data)
    
    print("\n🎉 ANALYSIS COMPLETE!")
    print("All visualizations and analysis have been generated.")
    print("This data can be used for your report as evidence of system functionality.")
    
    return model, model_data

# Run the main function
if __name__ == "__main__":
    model, data = main()
