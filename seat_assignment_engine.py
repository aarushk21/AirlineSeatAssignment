from typing import List, Dict, Tuple, Optional
import numpy as np
from customer import Customer, SeatPreference, LoyaltyTier
from airplane import Airplane
from sorting_algorithms import SortingAlgorithms

class SeatAssignmentEngine:
    """Main engine for managing seat assignments using sorting algorithms and matrix operations"""
    
    def __init__(self, airplane: Airplane):
        self.airplane = airplane
        self.customers: List[Customer] = []
        self.assignment_log: List[Dict] = []
    
    def add_customer(self, customer: Customer):
        """Add a customer to the assignment queue"""
        self.customers.append(customer)
    
    def add_customers(self, customers: List[Customer]):
        """Add multiple customers to the assignment queue"""
        self.customers.extend(customers)
    
    def assign_seats(self, algorithm: str = "custom_airline_sort") -> Dict:
        """
        Assign seats to all customers using the specified sorting algorithm
        
        Args:
            algorithm: Name of the sorting algorithm to use
            
        Returns:
            Dictionary with assignment results and statistics
        """
        if not self.customers:
            return {"success": False, "message": "No customers to assign"}
        
        # Get the sorting function
        sorting_functions = {
            "quick_sort": SortingAlgorithms.quick_sort,
            "merge_sort": SortingAlgorithms.merge_sort,
            "heap_sort": SortingAlgorithms.heap_sort,
            "bucket_sort": SortingAlgorithms.bucket_sort,
            "custom_airline_sort": SortingAlgorithms.custom_airline_sort
        }
        
        if algorithm not in sorting_functions:
            raise ValueError(f"Unknown algorithm: {algorithm}")
        
        # Sort customers by priority
        sorted_customers = sorting_functions[algorithm](self.customers.copy())
        
        # Group customers by group_id for batch assignment
        groups = self._group_customers(sorted_customers)
        
        # Track assignment statistics
        stats = {
            "total_customers": len(self.customers),
            "assigned_customers": 0,
            "unassigned_customers": 0,
            "groups_assigned": 0,
            "individuals_assigned": 0,
            "preference_matches": 0,
            "preference_mismatches": 0,
            "algorithm_used": algorithm
        }
        
        # Assign seats with improved fallback strategies
        for group_id, group_customers in groups.items():
            if group_id is None:
                # Individual customers - process ALL of them
                for customer in group_customers:
                    success = self._assign_individual(customer)
                    if success:
                        stats["individuals_assigned"] += 1
                        stats["assigned_customers"] += 1
                    else:
                        # Try fallback strategies for unassigned individual
                        success = self._try_fallback_assignment(customer)
                        if success:
                            stats["individuals_assigned"] += 1
                            stats["assigned_customers"] += 1
                        else:
                            stats["unassigned_customers"] += 1
            else:
                # Group assignment
                success = self._assign_group(group_customers)
                if success:
                    stats["groups_assigned"] += 1
                    stats["assigned_customers"] += len(group_customers)
                else:
                    # Try individual assignment for group members with fallbacks
                    for customer in group_customers:
                        success = self._assign_individual(customer)
                        if success:
                            stats["individuals_assigned"] += 1
                            stats["assigned_customers"] += 1
                        else:
                            # Try fallback strategies
                            success = self._try_fallback_assignment(customer)
                            if success:
                                stats["individuals_assigned"] += 1
                                stats["assigned_customers"] += 1
                            else:
                                stats["unassigned_customers"] += 1
        
        # Calculate preference match statistics
        stats.update(self._calculate_preference_stats())
        
        return {
            "success": True,
            "statistics": stats,
            "occupancy_rate": self.airplane.get_occupancy_rate(),
            "assignment_log": self.assignment_log
        }
    
    def _group_customers(self, customers: List[Customer]) -> Dict[Optional[str], List[Customer]]:
        """Group customers by their group_id"""
        groups = {}
        
        for customer in customers:
            group_id = customer.group_id
            if group_id not in groups:
                groups[group_id] = []
            groups[group_id].append(customer)
        
        return groups
    
    def _assign_group(self, group_customers: List[Customer]) -> bool:
        """Assign seats to a group of customers"""
        if not group_customers:
            return False
        
        # Try to assign group seats together
        success = self.airplane.assign_group_seats(group_customers)
        
        if success:
            # Log the assignment
            for customer in group_customers:
                if customer.customer_id in self.airplane.assigned_customers:
                    row, seat = self.airplane.assigned_customers[customer.customer_id]
                    self.assignment_log.append({
                        "customer_id": customer.customer_id,
                        "name": customer.name,
                        "group_id": customer.group_id,
                        "row": row,
                        "seat": seat,
                        "seat_type": self.airplane.seat_types[row, seat].value,
                        "preference_met": self._check_preference_match(customer, row, seat),
                        "assignment_type": "group"
                    })
        
        return success
    
    def _assign_individual(self, customer: Customer) -> bool:
        """Assign a seat to an individual customer"""
        # Try to find a seat matching their preference first
        preferred_seats = self.airplane.get_available_seats(customer.seat_preference)
        
        if preferred_seats:
            row, seat = preferred_seats[0]
            success = self.airplane.assign_seat(customer, row, seat)
        else:
            # Assign any available seat
            available_seats = self.airplane.get_available_seats()
            if available_seats:
                row, seat = available_seats[0]
                success = self.airplane.assign_seat(customer, row, seat)
            else:
                success = False
        
        if success:
            # Log the assignment
            row, seat = self.airplane.assigned_customers[customer.customer_id]
            self.assignment_log.append({
                "customer_id": customer.customer_id,
                "name": customer.name,
                "group_id": customer.group_id,
                "row": row,
                "seat": seat,
                "seat_type": self.airplane.seat_types[row, seat].value,
                "preference_met": self._check_preference_match(customer, row, seat),
                "assignment_type": "individual"
            })
        
        return success
    
    def _try_fallback_assignment(self, customer: Customer) -> bool:
        """Try various fallback strategies to assign a seat to an unassigned customer"""
        # Strategy 1: Try to find any available seat (ignoring preferences)
        available_seats = self.airplane.get_available_seats()
        if available_seats:
            # Choose the best available seat
            best_seat = self.airplane._select_best_seat(available_seats, customer)
            if best_seat:
                row, seat = best_seat
                success = self.airplane.assign_seat(customer, row, seat)
                if success:
                    # Log the assignment
                    self.assignment_log.append({
                        "customer_id": customer.customer_id,
                        "name": customer.name,
                        "group_id": customer.group_id,
                        "row": row,
                        "seat": seat,
                        "seat_type": self.airplane.seat_types[row, seat].value,
                        "preference_met": self._check_preference_match(customer, row, seat),
                        "assignment_type": "fallback"
                    })
                    return True
        
        # Strategy 2: Try to find seats in less preferred areas (back rows)
        for row in range(self.airplane.rows - 1, -1, -1):
            for seat in range(self.airplane.seats_per_row):
                if self.airplane.seat_matrix[row, seat] == 0:
                    success = self.airplane.assign_seat(customer, row, seat)
                    if success:
                        # Log the assignment
                        self.assignment_log.append({
                            "customer_id": customer.customer_id,
                            "name": customer.name,
                            "group_id": customer.group_id,
                            "row": row,
                            "seat": seat,
                            "seat_type": self.airplane.seat_types[row, seat].value,
                            "preference_met": self._check_preference_match(customer, row, seat),
                            "assignment_type": "fallback"
                        })
                        return True
        
        return False
    
    def _check_preference_match(self, customer: Customer, row: int, seat: int) -> bool:
        """Check if the assigned seat matches customer preference"""
        if customer.seat_preference == SeatPreference.NO_PREFERENCE:
            return True
        
        seat_type = self.airplane.seat_types[row, seat]
        
        if customer.seat_preference == SeatPreference.WINDOW:
            return seat_type.value == "W"
        elif customer.seat_preference == SeatPreference.AISLE:
            return seat_type.value == "A"
        elif customer.seat_preference == SeatPreference.MIDDLE:
            return seat_type.value == "M"
        
        return False
    
    def _calculate_preference_stats(self) -> Dict:
        """Calculate statistics about preference matching"""
        preference_matches = 0
        preference_mismatches = 0
        
        for log_entry in self.assignment_log:
            if log_entry["preference_met"]:
                preference_matches += 1
            else:
                preference_mismatches += 1
        
        total_assignments = preference_matches + preference_mismatches
        preference_satisfaction_rate = (preference_matches / total_assignments * 100) if total_assignments > 0 else 0
        
        return {
            "preference_matches": preference_matches,
            "preference_mismatches": preference_mismatches,
            "preference_satisfaction_rate": round(preference_satisfaction_rate, 2)
        }
    
    def get_assignment_summary(self) -> str:
        """Get a formatted summary of seat assignments"""
        if not self.assignment_log:
            return "No assignments made yet."
        
        summary = "Seat Assignment Summary:\n"
        summary += "=" * 50 + "\n"
        
        # Group by assignment type
        group_assignments = [log for log in self.assignment_log if log["assignment_type"] == "group"]
        individual_assignments = [log for log in self.assignment_log if log["assignment_type"] == "individual"]
        
        if group_assignments:
            summary += f"\nGroup Assignments ({len(group_assignments)} customers):\n"
            current_group = None
            for log in group_assignments:
                if log["group_id"] != current_group:
                    current_group = log["group_id"]
                    summary += f"\n  Group {current_group}:\n"
                summary += f"    {log['name']} - Row {log['row']}, Seat {log['seat']} ({log['seat_type']})"
                if log["preference_met"]:
                    summary += " ✓"
                else:
                    summary += " ✗"
                summary += "\n"
        
        if individual_assignments:
            summary += f"\nIndividual Assignments ({len(individual_assignments)} customers):\n"
            for log in individual_assignments:
                summary += f"  {log['name']} - Row {log['row']}, Seat {log['seat']} ({log['seat_type']})"
                if log["preference_met"]:
                    summary += " ✓"
                else:
                    summary += " ✗"
                summary += "\n"
        
        return summary
    
    def reset_assignments(self):
        """Reset all seat assignments"""
        self.airplane.seat_matrix.fill(0)
        self.airplane.assigned_customers.clear()
        self.assignment_log.clear()
    
    def compare_algorithms(self) -> Dict:
        """Compare different sorting algorithms for seat assignment"""
        if not self.customers:
            return {"error": "No customers to compare"}
        
        algorithms = ["quick_sort", "merge_sort", "heap_sort", "bucket_sort", "custom_airline_sort"]
        results = {}
        
        for algorithm in algorithms:
            # Reset assignments
            self.reset_assignments()
            
            # Run assignment with this algorithm
            result = self.assign_seats(algorithm)
            results[algorithm] = result["statistics"]
        
        return results
