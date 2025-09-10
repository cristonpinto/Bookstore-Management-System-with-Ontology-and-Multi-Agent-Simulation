# Bookstore Management System - User Guide

## Quick Start

### Prerequisites

- Python 3.11 or higher
- Virtual environment (recommended)

### Installation

1. Clone or download the project files
2. Navigate to the project directory
3. Create a virtual environment:
   ```bash
   python -m venv .venv
   ```
4. Activate the virtual environment:

   ```bash
   # Windows
   .venv\Scripts\activate

   # macOS/Linux
   source .venv/bin/activate
   ```

5. Install required packages:
   ```bash
   pip install owlready2 mesa matplotlib seaborn pandas numpy
   ```

### Running the Simulation

Execute the main file:

```bash
python bookstore_bms_complete.py
```

## System Features

### 1. Ontology-Based Knowledge Representation

- **Book Ontology**: Title, author, genre, price, stock level
- **Customer Ontology**: Balance, preferences, purchase history
- **Employee Ontology**: Salary, restock performance
- **Relationship Modeling**: Customer-book purchases, employee-inventory management

### 2. Multi-Agent Simulation

- **20 Customer Agents**: Autonomous purchasing decisions
- **3 Employee Agents**: Inventory management and restocking
- **8 Book Agents**: Stock tracking and sales monitoring

### 3. SWRL Rules Engine

- **Purchase Validation**: Budget and stock availability checks
- **Inventory Management**: Automatic restock triggers
- **Business Logic**: Rule-based agent interactions

### 4. Message Bus Communication

- **Real-time Messaging**: Inter-agent communication
- **Event-driven Actions**: Purchase notifications, restock requests
- **Performance Tracking**: Message volume and types

### 5. Data Analytics and Visualization

- **Business Metrics**: Sales, revenue, customer engagement
- **Performance Charts**: Sales trends, stock levels, agent activity
- **Statistical Analysis**: Customer behavior, book popularity

## Configuration Options

### Simulation Parameters

Modify these values in the `run_simulation()` function:

- `steps`: Number of simulation steps (default: 100)
- `num_customers`: Number of customer agents (default: 20)
- `num_employees`: Number of employee agents (default: 3)

### Agent Behavior

Customize agent parameters in their respective classes:

- Customer purchase probability: `self.purchase_probability = 0.3`
- Book restock threshold: `self.restock_threshold = 3`
- Customer budget range: `random.uniform(50, 200)`

### Book Catalog

Add or modify books in the `books_data` list:

```python
books_data = [
    {"title": "Book Title", "author": "Author Name", "genre": "Genre", "price": 15.99},
    # Add more books here
]
```

## Understanding the Output

### Console Output

- **Initialization Messages**: System setup confirmation
- **Progress Updates**: Simulation step progress (every 20 steps)
- **Performance Metrics**: Final business statistics
- **Agent Activity**: Customer purchases, employee restocks

### Visualizations

The system generates two main visualization windows:

1. **Multi-panel Dashboard**: 6 charts showing various performance metrics
2. **Detailed Performance Analysis**: Comprehensive business summary

### Key Metrics Explained

- **Total Sales**: Number of books sold during simulation
- **Active Customers**: Customers who made at least one purchase
- **Stock Levels**: Remaining inventory across all books
- **Message Activity**: Inter-agent communication volume

## Troubleshooting

### Common Issues

**1. Import Errors**

- Ensure all required packages are installed
- Verify virtual environment is activated
- Check Python version compatibility

**2. Visualization Issues**

- Install Tkinter if missing: `pip install tk`
- For headless systems, modify visualization code to save files instead

**3. Memory Usage**

- For large simulations, reduce the number of steps or agents
- Monitor system resources during execution

**4. Performance Issues**

- Reduce visualization complexity for faster execution
- Adjust data collection frequency

### Getting Help

- Check the console output for error messages
- Verify all dependencies are properly installed
- Ensure Python environment is properly configured

## Advanced Usage

### Extending the System

1. **Add New Agent Types**: Create new classes inheriting from `Agent`
2. **Implement New Rules**: Add SWRL rules to the rules list
3. **Custom Metrics**: Extend the `DataCollector` with new model reporters
4. **Enhanced Visualizations**: Modify the visualization functions

### Research Applications

- **Customer Behavior Analysis**: Study purchasing patterns
- **Inventory Optimization**: Test different stocking strategies
- **Market Dynamics**: Simulate various market conditions
- **Agent Learning**: Implement adaptive agent behaviors

---

For technical support or questions about the implementation, refer to the assignment documentation or contact the development team.
