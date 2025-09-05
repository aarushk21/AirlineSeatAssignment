#!/usr/bin/env python3
"""
Simple demonstration script for the Airline Seat Assignment System
"""

from customer import Customer, LoyaltyTier, SeatPreference
from airplane import Airplane
from seat_assignment_engine import SeatAssignmentEngine

def simple_demo():
    """Simple demonstration of the seat assignment system"""
    print("Simple Airline Seat Assignment Demo")
    print("=" * 40)
    
    # Create a small airplane
    airplane = Airplane(rows=3, seats_per_row=6, configuration="3-3")
    print(f"Created airplane: {airplane.rows} rows × {airplane.seats_per_row} seats")
    airplane.print_seat_map()
    
    # Create some customers
    customers = [
        # High priority individual
        Customer("C001", "Alice", LoyaltyTier.PLATINUM, SeatPreference.WINDOW),
        
        # Family group
        Customer("C002", "Bob", LoyaltyTier.GOLD, SeatPreference.AISLE, "FAM001", 2, True),
        Customer("C003", "Carol", LoyaltyTier.SILVER, SeatPreference.WINDOW, "FAM001", 2, False),
        
        # More individuals
        Customer("C004", "David", LoyaltyTier.BRONZE, SeatPreference.MIDDLE),
        Customer("C005", "Eve", LoyaltyTier.SILVER, SeatPreference.AISLE),
    ]
    
    print(f"\nCreated {len(customers)} customers:")
    for customer in customers:
        print(f"  {customer} (Priority: {customer.get_priority_score()})")
    
    # Create assignment engine
    engine = SeatAssignmentEngine(airplane)
    engine.add_customers(customers)
    
    # Assign seats
    print("\nAssigning seats...")
    result = engine.assign_seats("custom_airline_sort")
    
    if result["success"]:
        print("✅ Assignment successful!")
        print(f"Occupancy rate: {result['occupancy_rate']:.1%}")
        
        # Show final seat map
        airplane.print_seat_map()
        
        # Show assignment details
        print("\nAssignment Details:")
        for log in engine.assignment_log:
            status = "✓" if log["preference_met"] else "✗"
            print(f"  {log['name']} → Row {log['row']}, Seat {log['seat']} ({log['seat_type']}) {status}")
    else:
        print("❌ Assignment failed!")

if __name__ == "__main__":
    simple_demo()
