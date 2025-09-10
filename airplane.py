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
        
        # Strategy 1: Try to find consecutive seats in the same row
        for row in range(self.rows):
            for start_seat in range(self.seats_per_row - group_size + 1):
                # Check if all seats in this range are available
                if all(self.seat_matrix[row, start_seat + i] == 0 for i in range(group_size)):
                    # Assign seats to group members
                    for i, customer in enumerate(group_customers):
                        self.assign_seat(customer, row, start_seat + i)
                    return True
        
        # Strategy 2: Try to find seats in adjacent rows (for larger groups)
        if group_size > 2:
            for start_row in range(self.rows - 1):
                for start_seat in range(self.seats_per_row):
                    # Try to assign group members in adjacent rows
                    assigned_count = 0
                    temp_assignments = []
                    
                    for i, customer in enumerate(group_customers):
                        row = start_row + (i // 2)  # Alternate between rows
                        seat = start_seat + (i % 2)  # Alternate between seats
                        
                        if (row < self.rows and seat < self.seats_per_row and 
                            self.seat_matrix[row, seat] == 0):
                            temp_assignments.append((customer, row, seat))
                            assigned_count += 1
                        else:
                            break
                    
                    # If we can assign all group members, commit the assignments
                    if assigned_count == group_size:
                        for customer, row, seat in temp_assignments:
                            self.assign_seat(customer, row, seat)
                        return True
        
        # Strategy 3: Try to find seats as close together as possible
        available_seats = self.get_available_seats()
        if len(available_seats) >= group_size:
            # Sort available seats by row, then by seat for better grouping
            available_seats.sort(key=lambda x: (x[0], x[1]))
            
            # Try to find seats that are as close together as possible
            best_assignment = None
            min_distance = float('inf')
            
            for i in range(len(available_seats) - group_size + 1):
                candidate_seats = available_seats[i:i + group_size]
                
                # Calculate total distance between seats
                total_distance = 0
                for j in range(len(candidate_seats) - 1):
                    row1, seat1 = candidate_seats[j]
                    row2, seat2 = candidate_seats[j + 1]
                    distance = abs(row2 - row1) + abs(seat2 - seat1)
                    total_distance += distance
                
                if total_distance < min_distance:
                    min_distance = total_distance
                    best_assignment = candidate_seats
            
            if best_assignment:
                for i, customer in enumerate(group_customers):
                    row, seat = best_assignment[i]
                    self.assign_seat(customer, row, seat)
                return True
        
        # Strategy 4: If all else fails, assign individually but try to keep preferences
        for customer in group_customers:
            self._assign_individual_seat(customer)
        
        return True
    
    def assign_group_seats_with_preferences(self, group_customers: List[Customer]) -> bool:
        """Assign seats for a group with preference optimization"""
        if not group_customers:
            return False
        
        group_size = len(group_customers)
        
        # Strategy 1: Try to find consecutive seats that satisfy as many preferences as possible
        best_assignment = None
        best_score = -1
        
        for row in range(self.rows):
            for start_seat in range(self.seats_per_row - group_size + 1):
                # Check if all seats in this range are available
                if all(self.seat_matrix[row, start_seat + i] == 0 for i in range(group_size)):
                    # Calculate preference satisfaction score for this assignment
                    score = 0
                    temp_assignments = []
                    
                    for i, customer in enumerate(group_customers):
                        seat_pos = start_seat + i
                        seat_type = self.seat_types[row, seat_pos]
                        
                        # Check preference match
                        if self._matches_preference(row, seat_pos, customer.seat_preference):
                            score += 10  # Perfect match
                        else:
                            # Check if it's an alternative preference
                            alt_prefs = self._get_alternative_preferences(customer.seat_preference)
                            if any(self._matches_preference(row, seat_pos, alt_pref) for alt_pref in alt_prefs[:2]):
                                score += 5  # Good alternative
                            else:
                                score += 1  # At least assigned
                        
                        temp_assignments.append((customer, row, seat_pos))
                    
                    if score > best_score:
                        best_score = score
                        best_assignment = temp_assignments
        
        # If we found a good assignment, use it
        if best_assignment:
            for customer, row, seat in best_assignment:
                self.assign_seat(customer, row, seat)
            return True
        
        # Strategy 2: Try to find seats in adjacent rows with preference optimization
        if group_size > 2:
            for start_row in range(self.rows - 1):
                for start_seat in range(self.seats_per_row):
                    score = 0
                    temp_assignments = []
                    assigned_count = 0
                    
                    for i, customer in enumerate(group_customers):
                        row = start_row + (i // 2)
                        seat = start_seat + (i % 2)
                        
                        if (row < self.rows and seat < self.seats_per_row and 
                            self.seat_matrix[row, seat] == 0):
                            
                            # Calculate preference score
                            if self._matches_preference(row, seat, customer.seat_preference):
                                score += 10
                            else:
                                alt_prefs = self._get_alternative_preferences(customer.seat_preference)
                                if any(self._matches_preference(row, seat, alt_pref) for alt_pref in alt_prefs[:2]):
                                    score += 5
                                else:
                                    score += 1
                            
                            temp_assignments.append((customer, row, seat))
                            assigned_count += 1
                        else:
                            break
                    
                    if assigned_count == group_size and score > best_score:
                        best_score = score
                        best_assignment = temp_assignments
        
        # If we found a good assignment, use it
        if best_assignment:
            for customer, row, seat in best_assignment:
                self.assign_seat(customer, row, seat)
            return True
        
        # Strategy 3: Fall back to individual assignment with preferences
        for customer in group_customers:
            self._assign_individual_seat(customer)
        
        return True
    
    def _assign_individual_seat(self, customer: Customer) -> bool:
        """Assign a single seat to a customer based on their preferences"""
        # Strategy 1: Try to find a seat matching their exact preference
        preferred_seats = self.get_available_seats(customer.seat_preference)
        
        if preferred_seats:
            # Choose the best seat based on multiple criteria
            best_seat = self._select_best_seat(preferred_seats, customer)
            row, seat = best_seat
            return self.assign_seat(customer, row, seat)
        
        # Strategy 2: If no exact preference match, try alternative preferences
        alternative_preferences = self._get_alternative_preferences(customer.seat_preference)
        
        for alt_preference in alternative_preferences:
            alt_seats = self.get_available_seats(alt_preference)
            if alt_seats:
                best_seat = self._select_best_seat(alt_seats, customer)
                row, seat = best_seat
                return self.assign_seat(customer, row, seat)
        
        # Strategy 3: If no preferred seats available, assign any available seat
        available_seats = self.get_available_seats()
        if available_seats:
            best_seat = self._select_best_seat(available_seats, customer)
            row, seat = best_seat
            return self.assign_seat(customer, row, seat)
        
        return False
    
    def _get_alternative_preferences(self, preference: SeatPreference) -> List[SeatPreference]:
        """Get alternative preferences based on the original preference"""
        if preference == SeatPreference.WINDOW:
            return [SeatPreference.AISLE, SeatPreference.MIDDLE, SeatPreference.NO_PREFERENCE]
        elif preference == SeatPreference.AISLE:
            return [SeatPreference.WINDOW, SeatPreference.MIDDLE, SeatPreference.NO_PREFERENCE]
        elif preference == SeatPreference.MIDDLE:
            return [SeatPreference.AISLE, SeatPreference.WINDOW, SeatPreference.NO_PREFERENCE]
        else:
            return [SeatPreference.WINDOW, SeatPreference.AISLE, SeatPreference.MIDDLE]
    
    def _select_best_seat(self, available_seats: List[Tuple[int, int]], customer: Customer) -> Tuple[int, int]:
        """Select the best seat from available options based on multiple criteria"""
        if not available_seats:
            return None
        
        # Score each seat based on multiple factors
        scored_seats = []
        
        for row, seat in available_seats:
            score = 0
            
            # Factor 1: Row preference (prefer front rows) - increased weight
            score += (self.rows - row) * 3
            
            # Factor 2: Seat type preference - increased weight
            seat_type = self.seat_types[row, seat]
            if customer.seat_preference != SeatPreference.NO_PREFERENCE:
                if self._matches_preference(row, seat, customer.seat_preference):
                    score += 20  # Perfect match - much higher weight
                else:
                    # Check if it's an alternative preference
                    alt_prefs = self._get_alternative_preferences(customer.seat_preference)
                    if any(self._matches_preference(row, seat, alt_pref) for alt_pref in alt_prefs[:1]):
                        score += 10  # First alternative - good weight
                    elif any(self._matches_preference(row, seat, alt_pref) for alt_pref in alt_prefs[1:2]):
                        score += 5   # Second alternative - moderate weight
                    else:
                        score += 1   # No match - minimal weight
            
            # Factor 3: Avoid middle seats if possible (unless specifically requested)
            if seat_type == SeatType.MIDDLE and customer.seat_preference != SeatPreference.MIDDLE:
                score -= 3  # Increased penalty
            
            # Factor 4: Prefer window/aisle seats over middle
            if seat_type in [SeatType.WINDOW, SeatType.AISLE]:
                score += 2  # Increased bonus
            
            # Factor 5: Prefer seats closer to the front of the plane
            if row < self.rows // 2:  # Front half of plane
                score += 3
            
            # Factor 6: Consider seat availability in the row (prefer rows with more available seats)
            row_availability = sum(1 for s in range(self.seats_per_row) if self.seat_matrix[row, s] == 0)
            score += row_availability * 0.5  # Slight bonus for more available seats in row
            
            # Factor 7: Prefer seats that don't break up potential groups
            # Check if this seat would break up a potential group assignment
            if seat > 0 and seat < self.seats_per_row - 1:  # Not at edges
                left_empty = self.seat_matrix[row, seat - 1] == 0
                right_empty = self.seat_matrix[row, seat + 1] == 0
                if left_empty and right_empty:
                    score += 1  # Bonus for not breaking up potential groups
            
            scored_seats.append((score, row, seat))
        
        # Sort by score (highest first) and return the best seat
        scored_seats.sort(key=lambda x: x[0], reverse=True)
        return scored_seats[0][1], scored_seats[0][2]
    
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
