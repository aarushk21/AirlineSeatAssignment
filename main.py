#!/usr/bin/env python3
"""
Airline Seat Assignment System
Main application for demonstrating seat assignment using sorting algorithms and matrices
"""

from customer import Customer, LoyaltyTier, SeatPreference
from airplane import Airplane
from seat_assignment_engine import SeatAssignmentEngine
from sorting_algorithms import SortingAlgorithms
import random

def create_sample_customers() -> list[Customer]:
    """Create a sample set of customers for demonstration"""
    customers = [
        # High priority individual customers
        Customer("C001", "John Smith", LoyaltyTier.PLATINUM, SeatPreference.WINDOW),
        Customer("C002", "Sarah Johnson", LoyaltyTier.GOLD, SeatPreference.AISLE),
        Customer("C003", "Mike Davis", LoyaltyTier.SILVER, SeatPreference.MIDDLE),
        
        # Family groups
        Customer("C004", "Alice Brown", LoyaltyTier.GOLD, SeatPreference.WINDOW, "FAM001", 3, True),
        Customer("C005", "Bob Brown", LoyaltyTier.SILVER, SeatPreference.AISLE, "FAM001", 3, False),
        Customer("C006", "Charlie Brown", LoyaltyTier.BRONZE, SeatPreference.WINDOW, "FAM001", 3, False),
        
        Customer("C007", "Diana Wilson", LoyaltyTier.PLATINUM, SeatPreference.AISLE, "FAM002", 2, True),
        Customer("C008", "Eve Wilson", LoyaltyTier.GOLD, SeatPreference.WINDOW, "FAM002", 2, False),
        
        # More individual customers
        Customer("C009", "Frank Miller", LoyaltyTier.BRONZE, SeatPreference.NO_PREFERENCE),
        Customer("C010", "Grace Lee", LoyaltyTier.SILVER, SeatPreference.AISLE),
        Customer("C011", "Henry Taylor", LoyaltyTier.GOLD, SeatPreference.WINDOW),
        Customer("C012", "Ivy Chen", LoyaltyTier.PLATINUM, SeatPreference.MIDDLE),
        
        # Large family group
        Customer("C013", "Jack Anderson", LoyaltyTier.SILVER, SeatPreference.WINDOW, "FAM003", 4, True),
        Customer("C014", "Kate Anderson", LoyaltyTier.SILVER, SeatPreference.AISLE, "FAM003", 4, False),
        Customer("C015", "Liam Anderson", LoyaltyTier.BRONZE, SeatPreference.WINDOW, "FAM003", 4, False),
        Customer("C016", "Mia Anderson", LoyaltyTier.BRONZE, SeatPreference.MIDDLE, "FAM003", 4, False),
        
        # Additional customers
        Customer("C017", "Noah Garcia", LoyaltyTier.BRONZE, SeatPreference.NO_PREFERENCE),
        Customer("C018", "Olivia Martinez", LoyaltyTier.SILVER, SeatPreference.AISLE),
        Customer("C019", "Paul Rodriguez", LoyaltyTier.GOLD, SeatPreference.WINDOW),
        Customer("C020", "Quinn Thompson", LoyaltyTier.PLATINUM, SeatPreference.AISLE),
    ]
    
    return customers

def demonstrate_sorting_algorithms():
    """Demonstrate different sorting algorithms"""
    print("=" * 60)
    print("SORTING ALGORITHMS DEMONSTRATION")
    print("=" * 60)
    
    customers = create_sample_customers()
    
    # Show original order
    print("\nOriginal customer order:")
    for i, customer in enumerate(customers, 1):
        print(f"{i:2d}. {customer} (Priority: {customer.get_priority_score()})")
    
    # Compare different algorithms
    print("\n" + "=" * 40)
    print("COMPARING SORTING ALGORITHMS")
    print("=" * 40)
    
    algorithms = {
        "Quick Sort": SortingAlgorithms.quick_sort,
        "Merge Sort": SortingAlgorithms.merge_sort,
        "Heap Sort": SortingAlgorithms.heap_sort,
        "Bucket Sort": SortingAlgorithms.bucket_sort,
        "Custom Airline Sort": SortingAlgorithms.custom_airline_sort
    }
    
    for name, algorithm in algorithms.items():
        print(f"\n{name}:")
        sorted_customers = algorithm(customers.copy())
        for i, customer in enumerate(sorted_customers[:5], 1):  # Show top 5
            print(f"  {i}. {customer} (Priority: {customer.get_priority_score()})")
        if len(sorted_customers) > 5:
            print(f"  ... and {len(sorted_customers) - 5} more customers")

def demonstrate_seat_assignment():
    """Demonstrate seat assignment with different algorithms"""
    print("\n" + "=" * 60)
    print("SEAT ASSIGNMENT DEMONSTRATION")
    print("=" * 60)
    
    # Create airplane (smaller for demonstration)
    airplane = Airplane(rows=5, seats_per_row=6, configuration="3-3")
    engine = SeatAssignmentEngine(airplane)
    
    # Add customers
    customers = create_sample_customers()
    engine.add_customers(customers)
    
    print(f"\nAirplane Configuration: {airplane.rows} rows × {airplane.seats_per_row} seats")
    print(f"Total seats: {airplane.total_seats}")
    print(f"Total customers: {len(customers)}")
    
    # Show initial seat map
    airplane.print_seat_map()
    
    # Assign seats using custom airline sort
    print("\nAssigning seats using Custom Airline Sort...")
    result = engine.assign_seats("custom_airline_sort")
    
    if result["success"]:
        print("\nAssignment completed successfully!")
        print(f"Occupancy rate: {result['occupancy_rate']:.1%}")
        
        # Show statistics
        stats = result["statistics"]
        print(f"\nAssignment Statistics:")
        print(f"  Total customers: {stats['total_customers']}")
        print(f"  Assigned: {stats['assigned_customers']}")
        print(f"  Unassigned: {stats['unassigned_customers']}")
        print(f"  Groups assigned: {stats['groups_assigned']}")
        print(f"  Individuals assigned: {stats['individuals_assigned']}")
        print(f"  Preference satisfaction: {stats['preference_satisfaction_rate']}%")
        
        # Show final seat map
        airplane.print_seat_map()
        
        # Show assignment summary
        print(engine.get_assignment_summary())
    
    return engine

def compare_algorithms():
    """Compare different algorithms for seat assignment"""
    print("\n" + "=" * 60)
    print("ALGORITHM COMPARISON")
    print("=" * 60)
    
    airplane = Airplane(rows=4, seats_per_row=6, configuration="3-3")
    engine = SeatAssignmentEngine(airplane)
    
    # Use a subset of customers for comparison
    customers = create_sample_customers()[:12]  # First 12 customers
    engine.add_customers(customers)
    
    print(f"Comparing algorithms with {len(customers)} customers on a {airplane.rows}×{airplane.seats_per_row} plane")
    
    # Compare algorithms
    results = engine.compare_algorithms()
    
    print(f"\n{'Algorithm':<20} {'Assigned':<10} {'Unassigned':<12} {'Pref. Sat.':<12} {'Groups':<8}")
    print("-" * 70)
    
    for algorithm, stats in results.items():
        print(f"{algorithm:<20} {stats['assigned_customers']:<10} {stats['unassigned_customers']:<12} "
              f"{stats['preference_satisfaction_rate']}%{'':<7} {stats['groups_assigned']:<8}")

def interactive_demo():
    """Interactive demonstration mode"""
    print("\n" + "=" * 60)
    print("INTERACTIVE DEMONSTRATION")
    print("=" * 60)
    
    while True:
        print("\nOptions:")
        print("1. Show sorting algorithms")
        print("2. Demonstrate seat assignment")
        print("3. Compare algorithms")
        print("4. Create custom scenario")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            demonstrate_sorting_algorithms()
        elif choice == "2":
            demonstrate_seat_assignment()
        elif choice == "3":
            compare_algorithms()
        elif choice == "4":
            create_custom_scenario()
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

def create_custom_scenario():
    """Allow user to create a custom scenario"""
    print("\nCreating custom scenario...")
    
    try:
        rows = int(input("Enter number of rows: "))
        seats_per_row = int(input("Enter seats per row: "))
        configuration = input("Enter seat configuration (e.g., '3-3'): ")
        
        airplane = Airplane(rows, seats_per_row, configuration)
        engine = SeatAssignmentEngine(airplane)
        
        print(f"\nCreated airplane: {rows} rows × {seats_per_row} seats")
        airplane.print_seat_map()
        
        # Add some sample customers
        customers = create_sample_customers()[:8]  # Use first 8 customers
        engine.add_customers(customers)
        
        print(f"\nAdded {len(customers)} customers")
        
        # Assign seats
        result = engine.assign_seats()
        if result["success"]:
            print("\nAssignment completed!")
            airplane.print_seat_map()
            print(engine.get_assignment_summary())
        
    except ValueError as e:
        print(f"Invalid input: {e}")
    except Exception as e:
        print(f"Error: {e}")

def main():
    """Main function"""
    print("AIRLINE SEAT ASSIGNMENT SYSTEM")
    print("Using Sorting Algorithms and Matrix Operations")
    print("=" * 60)
    
    # Run demonstrations
    demonstrate_sorting_algorithms()
    demonstrate_seat_assignment()
    compare_algorithms()
    
    # Ask if user wants interactive mode
    response = input("\nWould you like to try the interactive mode? (y/n): ").strip().lower()
    if response in ['y', 'yes']:
        interactive_demo()

if __name__ == "__main__":
    main()
