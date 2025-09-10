#!/usr/bin/env python3
"""
Real-Time Bookstore Management System GUI
Interactive dashboard showing live agent interactions
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import time
import queue
import random
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
from collections import defaultdict, deque

# Import our bookstore system components
from owlready2 import *
from mesa import Agent, Model, DataCollector

# Reuse our existing classes but with GUI integration
class BookstoreGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("📚 Bookstore Management System - Real-Time Dashboard")
        self.root.geometry("1400x900")
        self.root.configure(bg='#f0f0f0')
        
        # Data structures for real-time updates
        self.activity_log = deque(maxlen=100)
        self.sales_data = deque(maxlen=50)
        self.stock_data = deque(maxlen=50)
        self.message_queue = queue.Queue()
        
        # Simulation control
        self.simulation_running = False
        self.current_step = 0
        
        # Create the GUI layout
        self.create_widgets()
        
        # Start the update loop
        self.update_display()
        
    def create_widgets(self):
        # Main container with notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Tab 1: Real-time Dashboard
        self.dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.dashboard_frame, text="📊 Live Dashboard")
        
        # Tab 2: Agent Activities
        self.activity_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.activity_frame, text="🤖 Agent Activities")
        
        # Tab 3: Analytics
        self.analytics_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.analytics_frame, text="📈 Analytics")
        
        self.create_dashboard_tab()
        self.create_activity_tab()
        self.create_analytics_tab()
        
    def create_dashboard_tab(self):
        # Control panel at top
        control_frame = ttk.LabelFrame(self.dashboard_frame, text="Simulation Control", padding=10)
        control_frame.pack(fill='x', padx=10, pady=5)
        
        self.start_btn = ttk.Button(control_frame, text="▶️ Start Simulation", 
                                   command=self.start_simulation)
        self.start_btn.pack(side='left', padx=5)
        
        self.stop_btn = ttk.Button(control_frame, text="⏹️ Stop Simulation", 
                                  command=self.stop_simulation, state='disabled')
        self.stop_btn.pack(side='left', padx=5)
        
        self.step_label = ttk.Label(control_frame, text="Step: 0")
        self.step_label.pack(side='left', padx=20)
        
        # Speed control
        ttk.Label(control_frame, text="Speed:").pack(side='left', padx=10)
        self.speed_var = tk.DoubleVar(value=1.0)
        speed_scale = ttk.Scale(control_frame, from_=0.1, to=3.0, 
                               variable=self.speed_var, orient='horizontal')
        speed_scale.pack(side='left', padx=5)
        
        # Main dashboard area
        main_frame = ttk.Frame(self.dashboard_frame)
        main_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Left panel - Live metrics
        left_frame = ttk.LabelFrame(main_frame, text="📊 Live Metrics", padding=10)
        left_frame.pack(side='left', fill='y', padx=5)
        
        # Metrics display
        self.create_metrics_display(left_frame)
        
        # Right panel - Live charts
        right_frame = ttk.LabelFrame(main_frame, text="📈 Real-Time Charts", padding=10)
        right_frame.pack(side='right', fill='both', expand=True, padx=5)
        
        self.create_live_charts(right_frame)
        
    def create_metrics_display(self, parent):
        # Current simulation state
        self.metrics_vars = {
            'total_sales': tk.StringVar(value="0"),
            'total_revenue': tk.StringVar(value="$0.00"),
            'active_customers': tk.StringVar(value="0"),
            'total_stock': tk.StringVar(value="0"),
            'messages_sent': tk.StringVar(value="0"),
            'restocks_done': tk.StringVar(value="0")
        }
        
        metrics_info = [
            ("📚 Total Sales:", self.metrics_vars['total_sales']),
            ("💰 Revenue:", self.metrics_vars['total_revenue']),
            ("👥 Active Customers:", self.metrics_vars['active_customers']),
            ("📦 Total Stock:", self.metrics_vars['total_stock']),
            ("📨 Messages Sent:", self.metrics_vars['messages_sent']),
            ("🔄 Restocks Done:", self.metrics_vars['restocks_done'])
        ]
        
        for i, (label, var) in enumerate(metrics_info):
            frame = ttk.Frame(parent)
            frame.pack(fill='x', pady=5)
            
            ttk.Label(frame, text=label, font=('Arial', 10, 'bold')).pack(side='left')
            ttk.Label(frame, textvariable=var, font=('Arial', 12), 
                     foreground='blue').pack(side='right')
        
        # Agent status
        ttk.Separator(parent, orient='horizontal').pack(fill='x', pady=10)
        ttk.Label(parent, text="🤖 Agent Status", font=('Arial', 12, 'bold')).pack()
        
        self.agent_status_frame = ttk.Frame(parent)
        self.agent_status_frame.pack(fill='x', pady=5)
        
    def create_live_charts(self, parent):
        # Create matplotlib figure
        self.fig = Figure(figsize=(10, 6), dpi=80)
        self.fig.patch.set_facecolor('white')
        
        # Create subplots
        self.ax1 = self.fig.add_subplot(221)  # Sales over time
        self.ax2 = self.fig.add_subplot(222)  # Stock levels
        self.ax3 = self.fig.add_subplot(223)  # Customer activity
        self.ax4 = self.fig.add_subplot(224)  # Messages
        
        # Configure subplots
        self.ax1.set_title("📈 Sales Over Time")
        self.ax1.set_ylabel("Total Sales")
        
        self.ax2.set_title("📦 Stock Levels")
        self.ax2.set_ylabel("Total Stock")
        
        self.ax3.set_title("👥 Customer Activity")
        self.ax3.set_ylabel("Active Customers")
        
        self.ax4.set_title("📨 Message Activity")
        self.ax4.set_ylabel("Messages/Step")
        
        self.fig.tight_layout()
        
        # Embed in tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, parent)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        
    def create_activity_tab(self):
        # Live activity log
        log_frame = ttk.LabelFrame(self.activity_frame, text="🔴 Live Activity Feed", padding=10)
        log_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.activity_text = scrolledtext.ScrolledText(
            log_frame, height=20, width=80, 
            font=('Courier', 10), wrap='word'
        )
        self.activity_text.pack(fill='both', expand=True)
        
        # Add some initial content
        self.log_activity("🎬 Welcome to Bookstore Management System!")
        self.log_activity("📚 System initialized with ontology and agents")
        self.log_activity("🎯 Ready to start simulation...")
        
    def create_analytics_tab(self):
        # Detailed analytics will be shown here
        analytics_label = ttk.Label(self.analytics_frame, 
                                   text="📊 Detailed Analytics\n(Will populate during simulation)",
                                   font=('Arial', 14))
        analytics_label.pack(pady=50)
        
    def log_activity(self, message):
        """Add a message to the activity log"""
        timestamp = time.strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"
        
        self.activity_text.insert(tk.END, formatted_message)
        self.activity_text.see(tk.END)
        
        # Store for later analysis
        self.activity_log.append((timestamp, message))
        
    def start_simulation(self):
        """Start the simulation in a separate thread"""
        if not self.simulation_running:
            self.simulation_running = True
            self.start_btn.config(state='disabled')
            self.stop_btn.config(state='normal')
            
            # Start simulation thread
            self.sim_thread = threading.Thread(target=self.run_simulation)
            self.sim_thread.daemon = True
            self.sim_thread.start()
            
            self.log_activity("🚀 Simulation started!")
            
    def stop_simulation(self):
        """Stop the simulation"""
        self.simulation_running = False
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.log_activity("⏹️ Simulation stopped!")
        
    def run_simulation(self):
        """Main simulation loop (simplified for GUI demo)"""
        # Initialize virtual bookstore
        self.initialize_virtual_bookstore()
        
        step = 0
        while self.simulation_running and step < 200:
            step += 1
            self.current_step = step
            
            # Simulate one step of bookstore activity
            self.simulate_step()
            
            # Update data for charts
            self.update_simulation_data()
            
            # Wait based on speed setting
            speed = self.speed_var.get()
            time.sleep(1.0 / speed)
            
        if step >= 200:
            self.log_activity("🎉 Simulation completed! (200 steps)")
            self.simulation_running = False
            
    def initialize_virtual_bookstore(self):
        """Initialize the virtual bookstore with sample data"""
        self.books = [
            {"title": "The Great Gatsby", "price": 15.99, "stock": 20, "sales": 0, "genre": "Fiction"},
            {"title": "Dune", "price": 18.50, "stock": 15, "sales": 0, "genre": "Sci-Fi"},
            {"title": "1984", "price": 14.25, "stock": 25, "sales": 0, "genre": "Fiction"},
            {"title": "Sherlock Holmes", "price": 12.50, "stock": 18, "sales": 0, "genre": "Mystery"},
            {"title": "Pride and Prejudice", "price": 13.99, "stock": 22, "sales": 0, "genre": "Romance"},
        ]
        
        self.customers = [
            {"id": f"Customer_{i}", "balance": random.uniform(50, 200), 
             "purchases": 0, "preferred_genre": random.choice(["Fiction", "Sci-Fi", "Mystery", "Romance"])}
            for i in range(20)
        ]
        
        self.employees = [
            {"id": f"Employee_{i}", "restocks": 0} for i in range(3)
        ]
        
        self.total_messages = 0
        self.log_activity("🏪 Virtual bookstore initialized!")
        self.log_activity(f"📚 {len(self.books)} books in catalog")
        self.log_activity(f"👥 {len(self.customers)} customers ready to shop")
        self.log_activity(f"👨‍💼 {len(self.employees)} employees managing inventory")
        
    def simulate_step(self):
        """Simulate one step of bookstore activity"""
        step_messages = 0
        
        # Customer activities
        for customer in self.customers:
            if random.random() < 0.3:  # 30% chance to try buying
                available_books = [b for b in self.books if b["stock"] > 0]
                if available_books:
                    # Prefer books of preferred genre
                    preferred_books = [b for b in available_books if b["genre"] == customer["preferred_genre"]]
                    book_to_buy = random.choice(preferred_books if preferred_books else available_books)
                    
                    if customer["balance"] >= book_to_buy["price"]:
                        # Make the purchase!
                        customer["balance"] -= book_to_buy["price"]
                        customer["purchases"] += 1
                        book_to_buy["stock"] -= 1
                        book_to_buy["sales"] += 1
                        step_messages += 1
                        
                        self.log_activity(
                            f"💳 {customer['id']} bought '{book_to_buy['title']}' "
                            f"for ${book_to_buy['price']:.2f}"
                        )
                        self.log_activity(
                            f"   💰 Balance: ${customer['balance']:.2f} | "
                            f"📦 Stock remaining: {book_to_buy['stock']}"
                        )
                        
                        # Check if restock needed
                        if book_to_buy["stock"] <= 3:
                            employee = random.choice(self.employees)
                            restock_amount = random.randint(10, 20)
                            book_to_buy["stock"] += restock_amount
                            employee["restocks"] += 1
                            step_messages += 1
                            
                            self.log_activity(
                                f"🔄 {employee['id']} restocked '{book_to_buy['title']}' "
                                f"(+{restock_amount} books)"
                            )
        
        self.total_messages += step_messages
        
        # Log step summary every 10 steps
        if self.current_step % 10 == 0:
            total_sales = sum(book["sales"] for book in self.books)
            total_revenue = sum(book["sales"] * book["price"] for book in self.books)
            self.log_activity(
                f"📊 Step {self.current_step}: {total_sales} sales, "
                f"${total_revenue:.2f} revenue, {step_messages} messages"
            )
            
    def update_simulation_data(self):
        """Update data for real-time display"""
        # Calculate current metrics
        total_sales = sum(book["sales"] for book in self.books)
        total_revenue = sum(book["sales"] * book["price"] for book in self.books)
        total_stock = sum(book["stock"] for book in self.books)
        active_customers = len([c for c in self.customers if c["purchases"] > 0])
        total_restocks = sum(emp["restocks"] for emp in self.employees)
        
        # Update metrics display
        self.metrics_vars['total_sales'].set(str(total_sales))
        self.metrics_vars['total_revenue'].set(f"${total_revenue:.2f}")
        self.metrics_vars['active_customers'].set(f"{active_customers}/20")
        self.metrics_vars['total_stock'].set(str(total_stock))
        self.metrics_vars['messages_sent'].set(str(self.total_messages))
        self.metrics_vars['restocks_done'].set(str(total_restocks))
        
        # Store data for charts
        self.sales_data.append(total_sales)
        self.stock_data.append(total_stock)
        
    def update_display(self):
        """Update the GUI display (called periodically)"""
        # Update step counter
        self.step_label.config(text=f"Step: {self.current_step}")
        
        # Update charts if simulation is running
        if self.simulation_running and len(self.sales_data) > 1:
            self.update_charts()
            
        # Schedule next update
        self.root.after(500, self.update_display)  # Update every 500ms
        
    def update_charts(self):
        """Update the real-time charts"""
        # Clear previous plots
        self.ax1.clear()
        self.ax2.clear()
        self.ax3.clear()
        self.ax4.clear()
        
        # Plot sales data
        if len(self.sales_data) > 1:
            x_data = list(range(len(self.sales_data)))
            self.ax1.plot(x_data, list(self.sales_data), 'b-', linewidth=2)
            self.ax1.set_title("📈 Sales Over Time")
            self.ax1.set_ylabel("Total Sales")
            self.ax1.grid(True, alpha=0.3)
            
            # Plot stock data
            self.ax2.plot(x_data, list(self.stock_data), 'g-', linewidth=2)
            self.ax2.set_title("📦 Stock Levels")
            self.ax2.set_ylabel("Total Stock")
            self.ax2.grid(True, alpha=0.3)
            
            # Plot customer activity (mock data for demo)
            active_data = [random.randint(15, 20) for _ in range(len(x_data))]
            self.ax3.plot(x_data, active_data, 'r-', linewidth=2)
            self.ax3.set_title("👥 Customer Activity")
            self.ax3.set_ylabel("Active Customers")
            self.ax3.grid(True, alpha=0.3)
            
            # Plot message activity (mock data for demo)
            msg_data = [random.randint(5, 15) for _ in range(len(x_data))]
            self.ax4.bar(x_data[-10:], msg_data[-10:], alpha=0.7, color='orange')
            self.ax4.set_title("📨 Message Activity")
            self.ax4.set_ylabel("Messages/Step")
            
        self.fig.tight_layout()
        self.canvas.draw()

def main():
    """Main function to run the GUI"""
    root = tk.Tk()
    app = BookstoreGUI(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("Application terminated by user")

if __name__ == "__main__":
    main()
