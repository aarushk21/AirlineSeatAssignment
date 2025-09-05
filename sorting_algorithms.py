from typing import List, Callable, Dict
from customer import Customer, LoyaltyTier
import random

class SortingAlgorithms:
    """Collection of sorting algorithms for customer prioritization"""
    
    @staticmethod
    def quick_sort(customers: List[Customer], key_func: Callable[[Customer], int] = None) -> List[Customer]:
        """Quick sort implementation for customer list"""
        if key_func is None:
            key_func = lambda c: c.get_priority_score()
        
        if len(customers) <= 1:
            return customers
        
        pivot = customers[len(customers) // 2]
        left = [c for c in customers if key_func(c) > key_func(pivot)]
        middle = [c for c in customers if key_func(c) == key_func(pivot)]
        right = [c for c in customers if key_func(c) < key_func(pivot)]
        
        return (SortingAlgorithms.quick_sort(left, key_func) + 
                middle + 
                SortingAlgorithms.quick_sort(right, key_func))
    
    @staticmethod
    def merge_sort(customers: List[Customer], key_func: Callable[[Customer], int] = None) -> List[Customer]:
        """Merge sort implementation for customer list"""
        if key_func is None:
            key_func = lambda c: c.get_priority_score()
        
        if len(customers) <= 1:
            return customers
        
        mid = len(customers) // 2
        left = SortingAlgorithms.merge_sort(customers[:mid], key_func)
        right = SortingAlgorithms.merge_sort(customers[mid:], key_func)
        
        return SortingAlgorithms._merge(left, right, key_func)
    
    @staticmethod
    def _merge(left: List[Customer], right: List[Customer], key_func: Callable[[Customer], int]) -> List[Customer]:
        """Helper method for merge sort"""
        result = []
        i = j = 0
        
        while i < len(left) and j < len(right):
            if key_func(left[i]) >= key_func(right[j]):
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        
        result.extend(left[i:])
        result.extend(right[j:])
        return result
    
    @staticmethod
    def heap_sort(customers: List[Customer], key_func: Callable[[Customer], int] = None) -> List[Customer]:
        """Heap sort implementation for customer list"""
        if key_func is None:
            key_func = lambda c: c.get_priority_score()
        
        def heapify(arr, n, i):
            largest = i
            left = 2 * i + 1
            right = 2 * i + 2
            
            if left < n and key_func(arr[left]) > key_func(arr[largest]):
                largest = left
            
            if right < n and key_func(arr[right]) > key_func(arr[largest]):
                largest = right
            
            if largest != i:
                arr[i], arr[largest] = arr[largest], arr[i]
                heapify(arr, n, largest)
        
        n = len(customers)
        
        # Build max heap
        for i in range(n // 2 - 1, -1, -1):
            heapify(customers, n, i)
        
        # Extract elements one by one
        for i in range(n - 1, 0, -1):
            customers[0], customers[i] = customers[i], customers[0]
            heapify(customers, i, 0)
        
        return customers
    
    @staticmethod
    def bucket_sort(customers: List[Customer], key_func: Callable[[Customer], int] = None) -> List[Customer]:
        """Bucket sort implementation for customer list"""
        if key_func is None:
            key_func = lambda c: c.get_priority_score()
        
        if not customers:
            return customers
        
        # Find max and min values
        max_val = max(key_func(c) for c in customers)
        min_val = min(key_func(c) for c in customers)
        
        # Create buckets
        bucket_count = max_val - min_val + 1
        buckets = [[] for _ in range(bucket_count)]
        
        # Distribute customers into buckets
        for customer in customers:
            index = key_func(customer) - min_val
            buckets[index].append(customer)
        
        # Sort each bucket and concatenate
        result = []
        for bucket in reversed(buckets):  # Reverse to get highest priority first
            if bucket:
                # Sort within bucket by name for stability
                bucket.sort(key=lambda c: c.name)
                result.extend(bucket)
        
        return result
    
    @staticmethod
    def custom_airline_sort(customers: List[Customer]) -> List[Customer]:
        """Custom sorting algorithm optimized for airline seat assignment"""
        # Group customers by group_id
        individual_customers = []
        group_customers = {}
        
        for customer in customers:
            if customer.group_id is None:
                individual_customers.append(customer)
            else:
                if customer.group_id not in group_customers:
                    group_customers[customer.group_id] = []
                group_customers[customer.group_id].append(customer)
        
        # Sort individual customers by priority score
        individual_customers.sort(key=lambda c: c.get_priority_score(), reverse=True)
        
        # Sort groups by the highest priority customer in each group
        sorted_groups = []
        for group_id, group_members in group_customers.items():
            # Sort group members by priority
            group_members.sort(key=lambda c: c.get_priority_score(), reverse=True)
            # Use the highest priority member's score for group ranking
            group_priority = group_members[0].get_priority_score()
            sorted_groups.append((group_priority, group_members))
        
        # Sort groups by priority
        sorted_groups.sort(key=lambda x: x[0], reverse=True)
        
        # Combine sorted individuals and groups
        result = []
        for _, group_members in sorted_groups:
            result.extend(group_members)
        result.extend(individual_customers)
        
        return result
    
    @staticmethod
    def compare_algorithms(customers: List[Customer]) -> Dict[str, List[Customer]]:
        """Compare different sorting algorithms on the same customer list"""
        algorithms = {
            'Quick Sort': SortingAlgorithms.quick_sort,
            'Merge Sort': SortingAlgorithms.merge_sort,
            'Heap Sort': SortingAlgorithms.heap_sort,
            'Bucket Sort': SortingAlgorithms.bucket_sort,
            'Custom Airline Sort': SortingAlgorithms.custom_airline_sort
        }
        
        results = {}
        for name, algorithm in algorithms.items():
            # Create a copy of the customer list for each algorithm
            customer_copy = customers.copy()
            results[name] = algorithm(customer_copy)
        
        return results
