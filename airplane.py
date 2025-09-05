from typing import List, Dict, Tuple, Optional
from enum import Enum
import numpy as np
from customer import Customer, SeatPreference

class SeatType(Enum):
    """Enum for seat types"""
    WINDOW = "W"
    MIDDLE = "M"
    AISLE = "A"

class Airplane:
    """Represents an airplane with seat matrix and assignment logic"""
    
    def __init__(self, rows: int, seats_per_row: int, configuration: str = "3-3"):
        """
        Initialize airplane with seat configuration
        
        Args:
            rows: Number of rows
            seats_per_row: Number of seats per row
            configuration: Seat configuration (e.g., "3-3" for 6 seats per row)
        """
        self.rows = rows
        self.seats_per_row = seats_per_row
        self.configuration = configuration
        self.total_seats = rows * seats_per_row
        
        # Initialize seat matrix (rows x seats_per_row)
        # 0 = empty, customer_id = occupied
        self.seat_matrix = np.zeros((rows, seats_per_row), dtype=object)
        
        # Track seat types for each position
        self.seat_types = self._initialize_seat_types()
        
        # Track assigned customers
        self.assigned_customers: Dict[str, Tuple[int, int]] = {}  # customer_id -> (row, seat)
        
    def _initialize_seat_types(self) -> np.ndarray:
        """Initialize seat type matrix based on configuration"""
        seat_types = np.empty((self.rows, self.seats_per_row), dtype=object)
        
        # Parse configuration (e.g., "3-3" means 3 seats, aisle, 3 seats)
        config_parts = self.configuration.split('-')
        left_seats = int(config_parts[0])
        right_seats = int(config_parts[1]) if len(config_parts) > 1 else 0
        
        for row in range(self.rows):
            for seat in range(self.seats_per_row):
                if seat < left_seats:
                    # Left side seats
                    if seat == 0:
                        seat_types[row, seat] = SeatType.WINDOW
                    elif seat == left_seats - 1:
                        seat_types[row, seat] = SeatType.AISLE
                    else:
                        seat_types[row, seat] = SeatType.MIDDLE
                else:
                    # Right side seats
                    if seat == self.seats_per_row - 1:
                        seat_types[row, seat] = SeatType.WINDOW
                    elif seat == left_seats:
                        seat_types[row, seat] = SeatType.AISLE
                    else:
                        seat_types[row, seat] = SeatType.MIDDLE
        
        return seat_types
    
    def get_available_seats(self, seat_preference: SeatPreference = None) -> List[Tuple[int, int]]:
        """Get list of available seats, optionally filtered by preference"""
        available = []
        
        for row in range(self.rows):
            for seat in range(self.seats_per_row):
                if self.seat_matrix[row, seat] == 0:  # Empty seat
                    if seat_preference is None or self._matches_preference(row, seat, seat_preference):
                        available.append((row, seat))
        
        return available
    
    def _matches_preference(self, row: int, seat: int, preference: SeatPreference) -> bool:
        """Check if seat matches customer preference"""
        if preference == SeatPreference.NO_PREFERENCE:
            return True
        
        seat_type = self.seat_types[row, seat]
        
        if preference == SeatPreference.WINDOW:
            return seat_type == SeatType.WINDOW
        elif preference == SeatPreference.AISLE:
            return seat_type == SeatType.AISLE
        elif preference == SeatPreference.MIDDLE:
            return seat_type == SeatType.MIDDLE
        
        return False
    
    def assign_seat(self, customer: Customer, row: int, seat: int) -> bool:
        """Assign a seat to a customer"""
        if self.seat_matrix[row, seat] != 0:
            return False  # Seat already occupied
        
        self.seat_matrix[row, seat] = customer.customer_id
        self.assigned_customers[customer.customer_id] = (row, seat)
        return True
    
    def assign_group_seats(self, group_customers: List[Customer]) -> bool:
        """Assign seats for a group, trying to keep them together"""
        if not group_customers:
            return False
        
        group_size = len(group_customers)
        group_id = group_customers[0].group_id
        
        # Try to find consecutive seats in the same row
        for row in range(self.rows):
            for start_seat in range(self.seats_per_row - group_size + 1):
                # Check if all seats in this range are available
                if all(self.seat_matrix[row, start_seat + i] == 0 for i in range(group_size)):
                    # Assign seats to group members
                    for i, customer in enumerate(group_customers):
                        self.assign_seat(customer, row, start_seat + i)
                    return True
        
        # If no consecutive seats found, assign individually
        for customer in group_customers:
            self._assign_individual_seat(customer)
        
        return True
    
    def _assign_individual_seat(self, customer: Customer) -> bool:
        """Assign a single seat to a customer based on their preferences"""
        # First try to find a seat matching their preference
        preferred_seats = self.get_available_seats(customer.seat_preference)
        
        if preferred_seats:
            row, seat = preferred_seats[0]  # Take the first available preferred seat
            return self.assign_seat(customer, row, seat)
        
        # If no preferred seats available, assign any available seat
        available_seats = self.get_available_seats()
        if available_seats:
            row, seat = available_seats[0]
            return self.assign_seat(customer, row, seat)
        
        return False
    
    def get_seat_info(self, row: int, seat: int) -> Dict:
        """Get detailed information about a specific seat"""
        customer_id = self.seat_matrix[row, seat]
        seat_type = self.seat_types[row, seat]
        
        return {
            'row': row,
            'seat': seat,
            'customer_id': customer_id if customer_id != 0 else None,
            'seat_type': seat_type.value,
            'is_occupied': customer_id != 0
        }
    
    def get_occupancy_rate(self) -> float:
        """Calculate current occupancy rate"""
        occupied_seats = np.count_nonzero(self.seat_matrix)
        return occupied_seats / self.total_seats
    
    def print_seat_map(self):
        """Print a visual representation of the seat map"""
        print("\nSeat Map:")
        print("=" * (self.seats_per_row * 4 + 10))
        
        for row in range(self.rows):
            row_str = f"Row {row:2d}: "
            for seat in range(self.seats_per_row):
                if self.seat_matrix[row, seat] == 0:
                    row_str += f"[{self.seat_types[row, seat].value}] "
                else:
                    row_str += f"[X] "  # Occupied seat
            print(row_str)
        
        print("\nLegend: W=Window, M=Middle, A=Aisle, X=Occupied")
        print("=" * (self.seats_per_row * 4 + 10))
