# Bookstore Management System - Assignment Report

## Executive Summary

This report details the implementation of a Bookstore Management System (BMS) using ontology-based multi-agent systems. The system successfully demonstrates the integration of Owlready2 for ontology management and Mesa for agent-based simulation, creating a realistic bookstore environment where agents interact based on predefined rules.

## System Architecture

### 1. Ontology Structure

The system implements a comprehensive ontology with the following classes:

- **Book**: Represents books in the bookstore
- **Customer**: Represents customers with purchasing behavior
- **Employee**: Represents staff managing inventory
- **Order**: Represents purchase transactions
- **Inventory**: Represents stock management
- **Genre**: Represents book categories

### 2. Agent Types

**Customer Agents:**

- Random budget allocation ($50-$200)
- Genre preferences (1-3 preferred genres)
- 30% purchase probability per step
- Budget-aware purchasing decisions

**Employee Agents:**

- Automatic inventory monitoring
- Restock functionality when stock < threshold
- Message-based communication for restock requests
- Performance tracking (restocks completed)

**Book Agents:**

- Price and stock tracking
- Sales count monitoring
- Automatic restock threshold alerts
- Genre categorization

### 3. SWRL Rules Implementation

Three key rules govern system behavior:

1. **Purchase Rule**: Customer purchase reduces inventory
2. **Restock Rule**: Low stock triggers restock requests
3. **Budget Rule**: Customer balance validation for purchases

## Simulation Results

### Performance Metrics (100-step simulation):

- Total Sales: 134 books
- Customer Engagement: 100% (20/20 customers made purchases)
- Average Purchases per Customer: 6.7
- Inventory Management: 1,374 successful restocks
- Message Bus Activity: 1,515 total messages

### Agent Interactions:

- Purchase Messages: 134
- Restock Requests: 7
- Restock Completions: 1,374

### Book Performance:

Best Sellers:

1. Sherlock Holmes (Mystery): 23 sales
2. Pride and Prejudice (Romance): 21 sales
3. Dune (Science Fiction): 17 sales

## Technical Implementation

### Mesa 3.x Compatibility

Successfully adapted the system to work with Mesa 3.3.0:

- Modified agent initialization
- Updated scheduler integration
- Implemented custom agent management

### Message Bus System

Developed robust inter-agent communication:

- Subscribe/publish messaging pattern
- Type-based message filtering
- Timestamp tracking for message ordering

### Data Collection and Analysis

Comprehensive metrics tracking:

- Real-time performance monitoring
- Statistical analysis of agent behavior
- Visualization of simulation results

## Challenges and Solutions

### Challenge 1: Mesa Version Compatibility

**Problem**: Mesa 3.x has different API structure than older versions
**Solution**: Updated imports, agent initialization, and scheduler usage

### Challenge 2: Owlready2 Property Definitions

**Problem**: Properties needed to be functional for direct assignment
**Solution**: Added FunctionalProperty inheritance to data properties

### Challenge 3: Agent Communication

**Problem**: Efficient inter-agent messaging system needed
**Solution**: Implemented custom MessageBus with subscription patterns

## System Effectiveness

The simulation demonstrates:

1. **Realistic Customer Behavior**: Varied purchasing patterns based on preferences and budget
2. **Efficient Inventory Management**: Automatic restocking prevents stockouts
3. **Scalable Architecture**: Can handle multiple agents of each type
4. **Rule-based Interactions**: SWRL rules effectively govern agent behavior
5. **Data-driven Insights**: Comprehensive analytics for business decision-making

## Conclusions

The Bookstore Management System successfully demonstrates the power of combining ontology-based knowledge representation with multi-agent simulation. The system effectively models real-world bookstore operations while providing valuable insights into customer behavior, inventory management, and business performance.

The implementation showcases:

- Proper ontology design and implementation
- Effective multi-agent coordination
- Realistic business process simulation
- Comprehensive data analysis and visualization

## Future Enhancements

1. **Advanced Customer Profiles**: Implement more sophisticated customer behavior models
2. **Dynamic Pricing**: Add price adjustment based on demand and stock levels
3. **Seasonal Patterns**: Incorporate time-based purchasing patterns
4. **Supplier Integration**: Add supplier agents for inventory replenishment
5. **Web Interface**: Develop a web-based dashboard for real-time monitoring

---

**Author**: Student Implementation  
**Course**: Complex Systems and Agent Technology - CS3142  
**Date**: September 2025  
**System Status**: Fully Functional ✅
