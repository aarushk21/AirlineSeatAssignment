from enum import Enum
from typing import List, Optional
from dataclasses import dataclass

class SeatPreference(Enum):
    """Enum for seat preferences"""
    WINDOW = "window"
    AISLE = "aisle"
    MIDDLE = "middle"
    NO_PREFERENCE = "no_preference"

class LoyaltyTier(Enum):
    """Enum for loyalty tiers"""
    PLATINUM = 4
    GOLD = 3
    SILVER = 2
    BRONZE = 1
    NONE = 0

@dataclass
class Customer:
    """Represents a customer with their preferences and group information"""
    customer_id: str
    name: str
    loyalty_tier: LoyaltyTier
    seat_preference: SeatPreference
    group_id: Optional[str] = None  # None for individual travelers
    group_size: int = 1
    is_group_leader: bool = False
    
    def __post_init__(self):
        """Validate customer data after initialization"""
        if self.group_id is not None and self.group_size < 2:
            raise ValueError("Group size must be at least 2 if group_id is provided")
        if self.is_group_leader and self.group_id is None:
            raise ValueError("Group leader must have a group_id")
    
    def get_priority_score(self) -> int:
        """Calculate priority score based on loyalty tier and group status"""
        base_score = self.loyalty_tier.value * 10
        
        # Group leaders get additional priority
        if self.is_group_leader:
            base_score += 5
        
        # Larger groups get higher priority (but with diminishing returns)
        if self.group_size > 1:
            # More significant bonus for larger groups
            group_bonus = min(self.group_size * 2, 8)
            base_score += group_bonus
        
        # Bonus for customers with specific preferences (easier to satisfy)
        if self.seat_preference != SeatPreference.NO_PREFERENCE:
            base_score += 2
        
        # Additional bonus for window preference (most popular)
        if self.seat_preference == SeatPreference.WINDOW:
            base_score += 1
        
        return base_score
    
    def __str__(self):
        group_info = f" (Group: {self.group_id}, Size: {self.group_size})" if self.group_id else ""
        return f"{self.name} - {self.loyalty_tier.name} - {self.seat_preference.value}{group_info}"
