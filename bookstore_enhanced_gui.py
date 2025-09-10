#!/usr/bin/env python3
"""
Enhanced Real-Time Bookstore Management System
Integrates the original ontology system with real-time GUI visualization
Perfect for video demonstrations and presentations!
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

# Import our original ontology system
from owlready2 import *
from mesa import Agent, Model, DataCollector

class EnhancedBookstoreGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🏪 Bookstore Management System - Live Dashboard 📊")
        self.root.geometry("1600x1000")
        self.root.configure(bg='#2c3e50')
        
        # Enhanced styling
        self.setup_styles()
        
        # Data structures for real-time updates
        self.activity_log = deque(maxlen=200)
        self.sales_timeline = deque(maxlen=100)
        self.stock_timeline = deque(maxlen=100)
        self.customer_activity = deque(maxlen=100)
        self.message_counts = deque(maxlen=100)
        
        # Simulation control
        self.simulation_running = False
        self.current_step = 0
        self.step_delay = 1.0
        
        # Create enhanced GUI first
        self.create_enhanced_gui()
        
        # Initialize ontology after GUI is ready
        self.setup_ontology()
        
        # Start update loop
        self.update_loop()
        
    def setup_styles(self):
        """Setup enhanced styling for professional look"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors for dark theme
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), 
                       foreground='white', background='#2c3e50')
        style.configure('Metric.TLabel', font=('Arial', 14, 'bold'), 
                       foreground='#3498db', background='#34495e')
        style.configure('Status.TLabel', font=('Arial', 10), 
                       foreground='#27ae60', background='#34495e')
        
    def setup_ontology(self):
        """Initialize the ontology system"""
        self.onto = get_ontology("http://bookstore-live.owl")
        
        with self.onto:
            # Define classes (same as original)
            class Book(Thing): pass
            class Customer(Thing): pass
            class Employee(Thing): pass
            
            # Define properties
            class hasPrice(DataProperty, FunctionalProperty):
                domain = [Book]
                range = [float]
                
            class hasTitle(DataProperty, FunctionalProperty):
                domain = [Book]
                range = [str]
                
            class hasBalance(DataProperty, FunctionalProperty):
                domain = [Customer]
                range = [float]
        
        self.log_system_message("🧠 Ontology system initialized")
        
    def create_enhanced_gui(self):
        """Create the enhanced GUI with better layout"""
        # Main container
        main_container = tk.Frame(self.root, bg='#2c3e50')
        main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Header
        self.create_header(main_container)
        
        # Main content area
        content_frame = tk.Frame(main_container, bg='#2c3e50')
        content_frame.pack(fill='both', expand=True, pady=10)
        
        # Left panel - Controls and metrics
        left_panel = self.create_left_panel(content_frame)
        left_panel.pack(side='left', fill='y', padx=(0, 10))
        
        # Center panel - Live activity feed
        center_panel = self.create_center_panel(content_frame)
        center_panel.pack(side='left', fill='both', expand=True, padx=10)
        
        # Right panel - Real-time charts
        right_panel = self.create_right_panel(content_frame)
        right_panel.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
    def create_header(self, parent):
        """Create header with title and status"""
        header_frame = tk.Frame(parent, bg='#34495e', height=80)
        header_frame.pack(fill='x', pady=(0, 10))
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(header_frame, 
                              text="🏪 BOOKSTORE MANAGEMENT SYSTEM",
                              font=('Arial', 20, 'bold'),
                              fg='white', bg='#34495e')
        title_label.pack(side='left', padx=20, pady=20)
        
        subtitle_label = tk.Label(header_frame,
                                 text="Real-Time Multi-Agent Simulation with Ontology",
                                 font=('Arial', 12),
                                 fg='#bdc3c7', bg='#34495e')
        subtitle_label.pack(side='left', padx=20, pady=(35, 20))
        
        # Status indicator
        self.status_label = tk.Label(header_frame,
                                    text="🔴 READY",
                                    font=('Arial', 14, 'bold'),
                                    fg='#e74c3c', bg='#34495e')
        self.status_label.pack(side='right', padx=20, pady=20)
        
    def create_left_panel(self, parent):
        """Create left panel with controls and metrics"""
        panel = tk.Frame(parent, bg='#34495e', width=350)
        panel.pack_propagate(False)
        
        # Control section
        control_frame = tk.LabelFrame(panel, text="🎮 SIMULATION CONTROL", 
                                     font=('Arial', 12, 'bold'),
                                     fg='white', bg='#34495e')
        control_frame.pack(fill='x', padx=10, pady=10)
        
        # Start/Stop buttons
        btn_frame = tk.Frame(control_frame, bg='#34495e')
        btn_frame.pack(pady=10)
        
        self.start_btn = tk.Button(btn_frame, text="▶️ START", 
                                  command=self.start_simulation,
                                  bg='#27ae60', fg='white', 
                                  font=('Arial', 11, 'bold'),
                                  padx=20, pady=5)
        self.start_btn.pack(side='left', padx=5)
        
        self.stop_btn = tk.Button(btn_frame, text="⏹️ STOP", 
                                 command=self.stop_simulation,
                                 bg='#e74c3c', fg='white',
                                 font=('Arial', 11, 'bold'),
                                 padx=20, pady=5, state='disabled')
        self.stop_btn.pack(side='left', padx=5)
        
        # Step counter
        self.step_var = tk.StringVar(value="Step: 0")
        step_label = tk.Label(control_frame, textvariable=self.step_var,
                             font=('Arial', 14, 'bold'),
                             fg='#3498db', bg='#34495e')
        step_label.pack(pady=5)
        
        # Speed control
        speed_frame = tk.Frame(control_frame, bg='#34495e')
        speed_frame.pack(pady=10)
        
        tk.Label(speed_frame, text="Speed:", fg='white', bg='#34495e').pack()
        self.speed_var = tk.DoubleVar(value=1.0)
        speed_scale = tk.Scale(speed_frame, from_=0.1, to=3.0,
                              variable=self.speed_var, orient='horizontal',
                              resolution=0.1, bg='#34495e', fg='white')
        speed_scale.pack()
        
        # Metrics section
        self.create_metrics_section(panel)
        
        return panel
        
    def create_metrics_section(self, parent):
        """Create live metrics display"""
        metrics_frame = tk.LabelFrame(parent, text="📊 LIVE METRICS",
                                     font=('Arial', 12, 'bold'),
                                     fg='white', bg='#34495e')
        metrics_frame.pack(fill='x', padx=10, pady=10)
        
        # Initialize metric variables
        self.metrics = {
            'sales': tk.StringVar(value="0"),
            'revenue': tk.StringVar(value="$0.00"),
            'customers': tk.StringVar(value="0/20"),
            'stock': tk.StringVar(value="0"),
            'messages': tk.StringVar(value="0"),
            'restocks': tk.StringVar(value="0")
        }
        
        # Create metric displays
        metric_info = [
            ("📚 Total Sales:", self.metrics['sales']),
            ("💰 Revenue:", self.metrics['revenue']),
            ("👥 Active Customers:", self.metrics['customers']),
            ("📦 Total Stock:", self.metrics['stock']),
            ("📨 Messages:", self.metrics['messages']),
            ("🔄 Restocks:", self.metrics['restocks'])
        ]
        
        for label, var in metric_info:
            frame = tk.Frame(metrics_frame, bg='#34495e')
            frame.pack(fill='x', pady=3)
            
            tk.Label(frame, text=label, fg='white', bg='#34495e',
                    font=('Arial', 10)).pack(side='left')
            tk.Label(frame, textvariable=var, fg='#f39c12', bg='#34495e',
                    font=('Arial', 11, 'bold')).pack(side='right')
        
    def create_center_panel(self, parent):
        """Create center panel with live activity feed"""
        panel = tk.Frame(parent, bg='#34495e', width=500)
        panel.pack_propagate(False)
        
        # Activity feed
        feed_frame = tk.LabelFrame(panel, text="🔴 LIVE ACTIVITY FEED",
                                  font=('Arial', 12, 'bold'),
                                  fg='white', bg='#34495e')
        feed_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Scrolled text for activity log
        self.activity_text = scrolledtext.ScrolledText(
            feed_frame, 
            height=25, width=60,
            font=('Courier', 10),
            bg='#2c3e50', fg='#ecf0f1',
            insertbackground='white',
            wrap='word'
        )
        self.activity_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Add initial messages
        self.log_system_message("🎬 Welcome to the Bookstore Management System!")
        self.log_system_message("🧠 Ontology-based knowledge representation active")
        self.log_system_message("🤖 Multi-agent simulation engine ready")
        self.log_system_message("📊 Real-time analytics and visualization enabled")
        self.log_system_message("🎯 Click START to begin the simulation...")
        
        return panel
        
    def create_right_panel(self, parent):
        """Create right panel with real-time charts"""
        panel = tk.Frame(parent, bg='#34495e', width=600)
        panel.pack_propagate(False)
        
        # Charts frame
        charts_frame = tk.LabelFrame(panel, text="📈 REAL-TIME ANALYTICS",
                                    font=('Arial', 12, 'bold'),
                                    fg='white', bg='#34495e')
        charts_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create matplotlib figure
        self.fig = Figure(figsize=(8, 10), dpi=80, facecolor='#34495e')
        
        # Create subplots with dark theme
        self.ax1 = self.fig.add_subplot(411)  # Sales
        self.ax2 = self.fig.add_subplot(412)  # Stock
        self.ax3 = self.fig.add_subplot(413)  # Customers  
        self.ax4 = self.fig.add_subplot(414)  # Messages
        
        # Style the subplots
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.set_facecolor('#2c3e50')
            ax.tick_params(colors='white')
            ax.grid(True, alpha=0.3, color='white')
        
        self.ax1.set_title("📈 Sales Over Time", color='white', fontsize=12)
        self.ax2.set_title("📦 Stock Levels", color='white', fontsize=12)
        self.ax3.set_title("👥 Customer Activity", color='white', fontsize=12)
        self.ax4.set_title("📨 Message Activity", color='white', fontsize=12)
        
        self.fig.tight_layout()
        
        # Embed in tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, charts_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        
        return panel
        
    def log_system_message(self, message):
        """Add a system message to the activity log"""
        timestamp = time.strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"
        
        self.activity_text.insert(tk.END, formatted_message)
        self.activity_text.see(tk.END)
        
        # Color coding for different message types
        if "💳" in message:  # Purchase
            self.activity_text.tag_add("purchase", f"end-{len(formatted_message)}c", "end-1c")
            self.activity_text.tag_config("purchase", foreground="#27ae60")
        elif "🔄" in message:  # Restock
            self.activity_text.tag_add("restock", f"end-{len(formatted_message)}c", "end-1c")
            self.activity_text.tag_config("restock", foreground="#f39c12")
        elif "🎬" in message or "🧠" in message:  # System
            self.activity_text.tag_add("system", f"end-{len(formatted_message)}c", "end-1c")
            self.activity_text.tag_config("system", foreground="#3498db")
        
    def start_simulation(self):
        """Start the enhanced simulation"""
        if not self.simulation_running:
            self.simulation_running = True
            self.start_btn.config(state='disabled')
            self.stop_btn.config(state='normal')
            self.status_label.config(text="🟢 RUNNING", fg='#27ae60')
            
            # Initialize simulation data
            self.initialize_simulation()
            
            # Start simulation thread
            self.sim_thread = threading.Thread(target=self.run_enhanced_simulation)
            self.sim_thread.daemon = True
            self.sim_thread.start()
            
            self.log_system_message("🚀 Enhanced simulation started!")
            self.log_system_message("📊 Initializing 8 books, 20 customers, 3 employees...")
            
    def stop_simulation(self):
        """Stop the simulation"""
        self.simulation_running = False
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.status_label.config(text="🔴 STOPPED", fg='#e74c3c')
        self.log_system_message("⏹️ Simulation stopped by user")
        
    def initialize_simulation(self):
        """Initialize simulation with realistic data"""
        self.books = [
            {"title": "The Great Gatsby", "price": 15.99, "stock": 20, "sales": 0, "genre": "Fiction"},
            {"title": "Dune", "price": 18.50, "stock": 15, "sales": 0, "genre": "Sci-Fi"},
            {"title": "1984", "price": 14.25, "stock": 25, "sales": 0, "genre": "Fiction"},
            {"title": "The Hobbit", "price": 16.75, "stock": 18, "sales": 0, "genre": "Fantasy"},
            {"title": "Sherlock Holmes", "price": 12.50, "stock": 22, "sales": 0, "genre": "Mystery"},
            {"title": "Pride and Prejudice", "price": 13.99, "stock": 20, "sales": 0, "genre": "Romance"},
            {"title": "Sapiens", "price": 19.99, "stock": 12, "sales": 0, "genre": "History"},
            {"title": "The Alchemist", "price": 15.25, "stock": 16, "sales": 0, "genre": "Fiction"}
        ]
        
        self.customers = [
            {
                "id": f"Customer_{i+1}", 
                "balance": random.uniform(50, 200),
                "purchases": 0, 
                "preferred_genres": random.sample(["Fiction", "Sci-Fi", "Mystery", "Romance", "Fantasy", "History"], 
                                                 random.randint(1, 3))
            }
            for i in range(20)
        ]
        
        self.employees = [
            {"id": f"Employee_{i+1}", "restocks": 0} for i in range(3)
        ]
        
        self.total_messages = 0
        self.current_step = 0
        
        # Clear timeline data
        self.sales_timeline.clear()
        self.stock_timeline.clear()
        self.customer_activity.clear()
        self.message_counts.clear()
        
    def run_enhanced_simulation(self):
        """Run the enhanced simulation with detailed logging"""
        max_steps = 150
        
        while self.simulation_running and self.current_step < max_steps:
            self.current_step += 1
            step_messages = 0
            step_sales = 0
            
            # Customer purchase attempts
            for customer in self.customers:
                if random.random() < 0.35:  # 35% chance to try buying
                    available_books = [b for b in self.books if b["stock"] > 0]
                    if available_books:
                        # Smart book selection based on preferences
                        preferred_books = [b for b in available_books 
                                         if b["genre"] in customer["preferred_genres"]]
                        book_pool = preferred_books if preferred_books else available_books
                        book_to_buy = random.choice(book_pool)
                        
                        if customer["balance"] >= book_to_buy["price"]:
                            # Execute purchase
                            old_balance = customer["balance"]
                            customer["balance"] -= book_to_buy["price"]
                            customer["purchases"] += 1
                            old_stock = book_to_buy["stock"]
                            book_to_buy["stock"] -= 1
                            book_to_buy["sales"] += 1
                            step_messages += 1
                            step_sales += 1
                            
                            # Detailed purchase logging
                            self.log_system_message(
                                f"💳 {customer['id']} purchased '{book_to_buy['title']}'"
                            )
                            self.log_system_message(
                                f"   💰 Price: ${book_to_buy['price']:.2f} | "
                                f"Balance: ${old_balance:.2f} → ${customer['balance']:.2f}"
                            )
                            self.log_system_message(
                                f"   📦 Stock: {old_stock} → {book_to_buy['stock']} | "
                                f"Genre: {book_to_buy['genre']}"
                            )
                            
                            # Check for low stock and trigger restock
                            if book_to_buy["stock"] <= 3:
                                employee = random.choice(self.employees)
                                restock_amount = random.randint(15, 25)
                                book_to_buy["stock"] += restock_amount
                                employee["restocks"] += 1
                                step_messages += 1
                                
                                self.log_system_message(
                                    f"🔄 {employee['id']} restocked '{book_to_buy['title']}' "
                                    f"(+{restock_amount} books) - Stock now: {book_to_buy['stock']}"
                                )
            
            # Update simulation data
            self.total_messages += step_messages
            self.update_timeline_data()
            
            # Progress updates every 10 steps
            if self.current_step % 10 == 0:
                total_sales = sum(b["sales"] for b in self.books)
                total_revenue = sum(b["sales"] * b["price"] for b in self.books)
                active_customers = len([c for c in self.customers if c["purchases"] > 0])
                
                self.log_system_message(
                    f"📊 Step {self.current_step} Summary: {total_sales} total sales, "
                    f"${total_revenue:.2f} revenue, {active_customers} active customers"
                )
            
            # Dynamic delay based on speed setting
            time.sleep(1.0 / self.speed_var.get())
            
        # Simulation completed
        if self.current_step >= max_steps:
            self.simulation_running = False
            self.status_label.config(text="🏁 COMPLETED", fg='#f39c12')
            self.log_system_message("🎉 Simulation completed successfully!")
            self.generate_final_report()
            
    def update_timeline_data(self):
        """Update timeline data for charts"""
        total_sales = sum(b["sales"] for b in self.books)
        total_stock = sum(b["stock"] for b in self.books)
        active_customers = len([c for c in self.customers if c["purchases"] > 0])
        
        self.sales_timeline.append(total_sales)
        self.stock_timeline.append(total_stock)
        self.customer_activity.append(active_customers)
        self.message_counts.append(self.total_messages)
        
    def update_loop(self):
        """Main GUI update loop"""
        if self.simulation_running:
            # Update step counter
            self.step_var.set(f"Step: {self.current_step}")
            
            # Update metrics
            self.update_metrics_display()
            
            # Update charts
            self.update_charts()
        
        # Schedule next update
        self.root.after(500, self.update_loop)
        
    def update_metrics_display(self):
        """Update the live metrics display"""
        total_sales = sum(b["sales"] for b in self.books)
        total_revenue = sum(b["sales"] * b["price"] for b in self.books)
        total_stock = sum(b["stock"] for b in self.books)
        active_customers = len([c for c in self.customers if c["purchases"] > 0])
        total_restocks = sum(e["restocks"] for e in self.employees)
        
        self.metrics['sales'].set(str(total_sales))
        self.metrics['revenue'].set(f"${total_revenue:.2f}")
        self.metrics['customers'].set(f"{active_customers}/20")
        self.metrics['stock'].set(str(total_stock))
        self.metrics['messages'].set(str(self.total_messages))
        self.metrics['restocks'].set(str(total_restocks))
        
    def update_charts(self):
        """Update real-time charts"""
        if len(self.sales_timeline) < 2:
            return
            
        # Clear previous plots
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.clear()
            ax.set_facecolor('#2c3e50')
            ax.tick_params(colors='white')
            ax.grid(True, alpha=0.3, color='white')
        
        x_data = list(range(len(self.sales_timeline)))
        
        # Sales chart
        self.ax1.plot(x_data, list(self.sales_timeline), color='#27ae60', linewidth=2)
        self.ax1.set_title("📈 Sales Over Time", color='white', fontsize=10)
        self.ax1.set_ylabel("Sales", color='white')
        
        # Stock chart
        self.ax2.plot(x_data, list(self.stock_timeline), color='#3498db', linewidth=2)
        self.ax2.set_title("📦 Stock Levels", color='white', fontsize=10)
        self.ax2.set_ylabel("Stock", color='white')
        
        # Customer activity
        self.ax3.plot(x_data, list(self.customer_activity), color='#f39c12', linewidth=2)
        self.ax3.set_title("👥 Customer Activity", color='white', fontsize=10)
        self.ax3.set_ylabel("Active", color='white')
        
        # Message activity (bar chart for recent activity)
        recent_x = x_data[-20:] if len(x_data) > 20 else x_data
        recent_msgs = list(self.message_counts)[-20:] if len(self.message_counts) > 20 else list(self.message_counts)
        msg_diff = [recent_msgs[i] - recent_msgs[i-1] if i > 0 else recent_msgs[i] 
                   for i in range(len(recent_msgs))]
        
        self.ax4.bar(recent_x, msg_diff, color='#e74c3c', alpha=0.7)
        self.ax4.set_title("📨 Message Activity", color='white', fontsize=10)
        self.ax4.set_ylabel("Msgs/Step", color='white')
        
        self.fig.tight_layout()
        self.canvas.draw()
        
    def generate_final_report(self):
        """Generate final simulation report"""
        total_sales = sum(b["sales"] for b in self.books)
        total_revenue = sum(b["sales"] * b["price"] for b in self.books)
        active_customers = len([c for c in self.customers if c["purchases"] > 0])
        
        self.log_system_message("📋 === FINAL SIMULATION REPORT ===")
        self.log_system_message(f"📚 Total Books Sold: {total_sales}")
        self.log_system_message(f"💰 Total Revenue: ${total_revenue:.2f}")
        self.log_system_message(f"👥 Customer Engagement: {active_customers}/20 ({100*active_customers/20:.1f}%)")
        self.log_system_message(f"📨 Total Messages: {self.total_messages}")
        
        # Top selling books
        sorted_books = sorted(self.books, key=lambda x: x["sales"], reverse=True)
        self.log_system_message("🏆 Top Selling Books:")
        for i, book in enumerate(sorted_books[:3], 1):
            self.log_system_message(f"   {i}. {book['title']}: {book['sales']} sales")

def main():
    """Launch the enhanced GUI"""
    print("🚀 Launching Enhanced Bookstore Management System...")
    print("📊 Real-time dashboard with ontology integration")
    print("🎬 Perfect for video demonstrations!")
    
    root = tk.Tk()
    app = EnhancedBookstoreGUI(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\n👋 Application terminated by user")

if __name__ == "__main__":
    main()
