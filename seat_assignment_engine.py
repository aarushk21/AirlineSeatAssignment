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
        Assign seats to all customers using the specified sorting algorithm with advanced optimization
        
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
        
        # Pre-analyze seat availability and customer preferences
        self._pre_analyze_seat_availability()
        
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
        
        # Apply post-assignment optimization
        self._optimize_assignments()
        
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
        """Assign seats to a group of customers with preference optimization"""
        if not group_customers:
            return False
        
        # Sort group members by preference difficulty (easier preferences first)
        group_customers = self._sort_by_preference_difficulty(group_customers)
        
        # Try to assign group seats together with preference optimization
        success = self.airplane.assign_group_seats_with_preferences(group_customers)
        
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
        """Assign a seat to an individual customer with enhanced preference matching"""
        # Try to find a seat matching their preference first
        preferred_seats = self.airplane.get_available_seats(customer.seat_preference)
        
        if preferred_seats:
            # Use enhanced seat selection that considers multiple factors
            best_seat = self.airplane._select_best_seat(preferred_seats, customer)
            row, seat = best_seat
            success = self.airplane.assign_seat(customer, row, seat)
        else:
            # Try alternative preferences before falling back to any seat
            success = self._try_alternative_preferences(customer)
            if not success:
                # Assign any available seat using best selection
                available_seats = self.airplane.get_available_seats()
                if available_seats:
                    best_seat = self.airplane._select_best_seat(available_seats, customer)
                    row, seat = best_seat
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
    
    def _sort_by_preference_difficulty(self, customers: List[Customer]) -> List[Customer]:
        """Sort customers by preference difficulty and priority (easier to satisfy first, but consider priority)"""
        def preference_difficulty_score(customer):
            # Lower score = easier to satisfy
            base_score = 0
            if customer.seat_preference == SeatPreference.NO_PREFERENCE:
                base_score = 0  # Easiest
            elif customer.seat_preference == SeatPreference.MIDDLE:
                base_score = 1  # Middle seats are usually easier to find
            elif customer.seat_preference == SeatPreference.AISLE:
                base_score = 2  # Aisle seats are moderately available
            elif customer.seat_preference == SeatPreference.WINDOW:
                base_score = 3  # Window seats are most limited
            else:
                base_score = 4
            
            # Adjust by priority - higher priority customers get processed first
            # even if their preference is harder to satisfy
            priority_adjustment = (100 - customer.get_priority_score()) / 100
            return base_score + priority_adjustment
        
        return sorted(customers, key=preference_difficulty_score)
    
    def _pre_analyze_seat_availability(self):
        """Pre-analyze seat availability to optimize assignment strategy"""
        # Count available seats by type
        self.seat_availability = {
            "window": len(self.airplane.get_available_seats(SeatPreference.WINDOW)),
            "aisle": len(self.airplane.get_available_seats(SeatPreference.AISLE)),
            "middle": len(self.airplane.get_available_seats(SeatPreference.MIDDLE)),
            "any": len(self.airplane.get_available_seats())
        }
        
        # Count customer preferences
        self.preference_demand = {
            "window": sum(1 for c in self.customers if c.seat_preference == SeatPreference.WINDOW),
            "aisle": sum(1 for c in self.customers if c.seat_preference == SeatPreference.AISLE),
            "middle": sum(1 for c in self.customers if c.seat_preference == SeatPreference.MIDDLE),
            "no_preference": sum(1 for c in self.customers if c.seat_preference == SeatPreference.NO_PREFERENCE)
        }
        
        # Calculate scarcity ratios
        self.scarcity_ratios = {}
        for seat_type in ["window", "aisle", "middle"]:
            if self.preference_demand[seat_type] > 0:
                self.scarcity_ratios[seat_type] = self.seat_availability[seat_type] / self.preference_demand[seat_type]
            else:
                self.scarcity_ratios[seat_type] = float('inf')
    
    def _try_alternative_preferences(self, customer: Customer) -> bool:
        """Try to assign customer to alternative preferences before falling back"""
        if customer.seat_preference == SeatPreference.NO_PREFERENCE:
            return False
        
        # Get alternative preferences in order of preference
        alt_preferences = self.airplane._get_alternative_preferences(customer.seat_preference)
        
        for alt_pref in alt_preferences:
            alt_seats = self.airplane.get_available_seats(alt_pref)
            if alt_seats:
                best_seat = self.airplane._select_best_seat(alt_seats, customer)
                row, seat = best_seat
                success = self.airplane.assign_seat(customer, row, seat)
                if success:
                    return True
        
        return False
    
    def _optimize_assignments(self):
        """Apply post-assignment optimization to improve preference satisfaction"""
        # Try multiple optimization strategies
        self._optimize_preference_swaps()
        self._optimize_group_rearrangements()
        self._optimize_priority_based_swaps()
    
    def _optimize_preference_swaps(self):
        """Try to swap seats to better match preferences"""
        # Find customers with unsatisfied preferences
        unsatisfied = []
        satisfied = []
        
        for log in self.assignment_log:
            customer = next((c for c in self.customers if c.customer_id == log["customer_id"]), None)
            if customer and not log["preference_met"]:
                unsatisfied.append((customer, log))
            elif customer and log["preference_met"]:
                satisfied.append((customer, log))
        
        # Try to swap unsatisfied customers with satisfied ones
        for unsatisfied_customer, unsatisfied_log in unsatisfied:
            for satisfied_customer, satisfied_log in satisfied:
                if self._can_swap_seats(unsatisfied_customer, satisfied_customer, 
                                      unsatisfied_log, satisfied_log):
                    self._perform_seat_swap(unsatisfied_customer, satisfied_customer,
                                          unsatisfied_log, satisfied_log)
                    # Update the lists
                    satisfied.remove((satisfied_customer, satisfied_log))
                    satisfied.append((unsatisfied_customer, unsatisfied_log))
                    break
    
    def _can_swap_seats(self, customer1: Customer, customer2: Customer, 
                       log1: Dict, log2: Dict) -> bool:
        """Check if two customers can swap seats to improve preference satisfaction"""
        # Don't swap if both are already satisfied
        if log1["preference_met"] and log2["preference_met"]:
            return False
        
        # Don't swap within the same group
        if customer1.group_id and customer1.group_id == customer2.group_id:
            return False
        
        # Check if swapping would improve satisfaction
        row1, seat1 = log1["row"], log1["seat"]
        row2, seat2 = log2["row"], log2["seat"]
        
        # Check if customer1 would be satisfied with customer2's seat
        customer1_satisfied_with_seat2 = self._check_preference_match(customer1, row2, seat2)
        customer2_satisfied_with_seat1 = self._check_preference_match(customer2, row1, seat1)
        
        # Only swap if it improves overall satisfaction
        current_satisfaction = (1 if log1["preference_met"] else 0) + (1 if log2["preference_met"] else 0)
        new_satisfaction = (1 if customer1_satisfied_with_seat2 else 0) + (1 if customer2_satisfied_with_seat1 else 0)
        
        return new_satisfaction > current_satisfaction
    
    def _perform_seat_swap(self, customer1: Customer, customer2: Customer,
                          log1: Dict, log2: Dict):
        """Perform a seat swap between two customers"""
        row1, seat1 = log1["row"], log1["seat"]
        row2, seat2 = log2["row"], log2["seat"]
        
        # Update seat matrix
        self.airplane.seat_matrix[row1, seat1] = customer2.customer_id
        self.airplane.seat_matrix[row2, seat2] = customer1.customer_id
        
        # Update assigned customers tracking
        self.airplane.assigned_customers[customer1.customer_id] = (row2, seat2)
        self.airplane.assigned_customers[customer2.customer_id] = (row1, seat1)
        
        # Update assignment logs
        log1["row"], log1["seat"] = row2, seat2
        log1["seat_type"] = self.airplane.seat_types[row2, seat2].value
        log1["preference_met"] = self._check_preference_match(customer1, row2, seat2)
        
        log2["row"], log2["seat"] = row1, seat1
        log2["seat_type"] = self.airplane.seat_types[row1, seat1].value
        log2["preference_met"] = self._check_preference_match(customer2, row1, seat1)
    
    def _optimize_group_rearrangements(self):
        """Try to rearrange group members to better satisfy preferences"""
        # Group assignments by group_id
        group_assignments = {}
        for log in self.assignment_log:
            if log["group_id"]:
                if log["group_id"] not in group_assignments:
                    group_assignments[log["group_id"]] = []
                group_assignments[log["group_id"]].append(log)
        
        # Try to optimize each group
        for group_id, group_logs in group_assignments.items():
            if len(group_logs) > 1:
                self._optimize_single_group(group_logs)
    
    def _optimize_single_group(self, group_logs: List[Dict]):
        """Optimize seating within a single group"""
        # Get all possible seat combinations for this group
        group_customers = []
        for log in group_logs:
            customer = next((c for c in self.customers if c.customer_id == log["customer_id"]), None)
            if customer:
                group_customers.append((customer, log))
        
        if len(group_customers) < 2:
            return
        
        # Try different arrangements within the group
        best_arrangement = None
        best_score = sum(1 for _, log in group_customers if log["preference_met"])
        
        # Generate permutations of customer-seat assignments
        from itertools import permutations
        seats = [(log["row"], log["seat"]) for _, log in group_customers]
        
        for perm in permutations(range(len(group_customers))):
            # Calculate score for this arrangement
            score = 0
            temp_arrangement = []
            
            for i, customer_idx in enumerate(perm):
                customer, _ = group_customers[customer_idx]
                row, seat = seats[i]
                if self._check_preference_match(customer, row, seat):
                    score += 1
                temp_arrangement.append((customer, row, seat))
            
            if score > best_score:
                best_score = score
                best_arrangement = temp_arrangement
        
        # Apply the best arrangement if it's better
        if best_arrangement:
            self._apply_group_arrangement(group_customers, best_arrangement)
    
    def _apply_group_arrangement(self, group_customers: List, best_arrangement: List):
        """Apply the best arrangement for a group"""
        for (customer, log), (new_customer, new_row, new_seat) in zip(group_customers, best_arrangement):
            if customer.customer_id == new_customer.customer_id:
                # Update the assignment
                old_row, old_seat = log["row"], log["seat"]
                
                # Update seat matrix
                self.airplane.seat_matrix[old_row, old_seat] = 0
                self.airplane.seat_matrix[new_row, new_seat] = customer.customer_id
                
                # Update assigned customers tracking
                self.airplane.assigned_customers[customer.customer_id] = (new_row, new_seat)
                
                # Update assignment log
                log["row"], log["seat"] = new_row, new_seat
                log["seat_type"] = self.airplane.seat_types[new_row, new_seat].value
                log["preference_met"] = self._check_preference_match(customer, new_row, new_seat)
    
    def _optimize_priority_based_swaps(self):
        """Optimize based on customer priority - higher priority customers get better seats"""
        # Sort customers by priority (highest first)
        priority_sorted = sorted(self.customers, key=lambda c: c.get_priority_score(), reverse=True)
        
        # Try to give higher priority customers better preference matches
        for high_priority_customer in priority_sorted:
            high_priority_log = next((log for log in self.assignment_log 
                                    if log["customer_id"] == high_priority_customer.customer_id), None)
            
            if not high_priority_log or high_priority_log["preference_met"]:
                continue
            
            # Try to find a better seat for this high-priority customer
            for other_log in self.assignment_log:
                if other_log["customer_id"] == high_priority_customer.customer_id:
                    continue
                
                other_customer = next((c for c in self.customers 
                                     if c.customer_id == other_log["customer_id"]), None)
                
                if not other_customer:
                    continue
                
                # Check if swapping would benefit the high-priority customer
                if (other_log["preference_met"] and 
                    self._check_preference_match(high_priority_customer, other_log["row"], other_log["seat"]) and
                    not self._check_preference_match(other_customer, high_priority_log["row"], high_priority_log["seat"])):
                    
                    # Only swap if the other customer's priority is lower
                    if other_customer.get_priority_score() < high_priority_customer.get_priority_score():
                        self._perform_seat_swap(high_priority_customer, other_customer,
                                              high_priority_log, other_log)
                        break
    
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
                    summary += " [MATCH]"
                else:
                    summary += " [NO MATCH]"
                summary += "\n"
        
        if individual_assignments:
            summary += f"\nIndividual Assignments ({len(individual_assignments)} customers):\n"
            for log in individual_assignments:
                summary += f"  {log['name']} - Row {log['row']}, Seat {log['seat']} ({log['seat_type']})"
                if log["preference_met"]:
                    summary += " [MATCH]"
                else:
                    summary += " [NO MATCH]"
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
