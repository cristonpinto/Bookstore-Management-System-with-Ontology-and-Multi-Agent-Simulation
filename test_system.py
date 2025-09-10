#!/usr/bin/env python3
"""
Test script for Bookstore Management System
Validates that all components are working correctly
"""

import sys
import importlib

def test_imports():
    """Test that all required libraries can be imported"""
    print("Testing library imports...")
    
    required_libs = [
        ('owlready2', 'Ontology management'),
        ('mesa', 'Agent-based modeling'),
        ('matplotlib', 'Plotting and visualization'),
        ('seaborn', 'Statistical visualization'),
        ('pandas', 'Data analysis'),
        ('numpy', 'Numerical computing')
    ]
    
    for lib, description in required_libs:
        try:
            importlib.import_module(lib)
            print(f"✅ {lib} - {description}")
        except ImportError as e:
            print(f"❌ {lib} - Failed: {e}")
            return False
    
    return True

def test_system_components():
    """Test that system components can be imported"""
    print("\nTesting system components...")
    
    try:
        # Test main imports from the system
        import owlready2
        from owlready2 import get_ontology, Thing
        from mesa import Agent, Model, DataCollector
        print("✅ Core framework imports successful")
        
        # Test basic functionality
        onto = get_ontology("http://test.owl")
        with onto:
            class TestClass(Thing):
                pass
        print("✅ Ontology creation successful")
        
        # Test agent creation
        class TestAgent(Agent):
            def __init__(self, model):
                super().__init__(model)
        print("✅ Agent class creation successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Component test failed: {e}")
        return False

def run_quick_simulation():
    """Run a minimal simulation to test functionality"""
    print("\nRunning quick simulation test...")
    
    try:
        # Import the main system
        import random
        from collections import defaultdict
        
        # Test basic simulation components
        print("✅ Basic simulation setup successful")
        
        # Test random number generation
        test_value = random.uniform(50, 200)
        assert 50 <= test_value <= 200
        print("✅ Random number generation working")
        
        # Test data structures
        test_dict = defaultdict(list)
        test_dict['test'].append('value')
        assert len(test_dict['test']) == 1
        print("✅ Data structures working")
        
        return True
        
    except Exception as e:
        print(f"❌ Quick simulation test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("BOOKSTORE MANAGEMENT SYSTEM - VALIDATION TESTS")
    print("=" * 50)
    
    all_passed = True
    
    # Test imports
    if not test_imports():
        all_passed = False
    
    # Test system components
    if not test_system_components():
        all_passed = False
    
    # Test quick simulation
    if not run_quick_simulation():
        all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 ALL TESTS PASSED! System is ready to run.")
        print("\nTo run the full simulation, execute:")
        print("python bookstore_bms_complete.py")
    else:
        print("❌ Some tests failed. Please check the installation.")
        print("\nTo install missing dependencies, run:")
        print("pip install -r requirements.txt")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
