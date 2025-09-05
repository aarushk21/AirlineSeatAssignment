# Airline Seat Assignment System

A Python project that uses sorting algorithms and matrix operations to optimize airline seat assignments based on customer loyalty, group status, and seat preferences.

## Features

- **Multiple Sorting Algorithms**: Quick Sort, Merge Sort, Heap Sort, Bucket Sort, and a custom airline-optimized algorithm
- **Matrix-based Seat Management**: Uses NumPy matrices to represent airplane seat layouts
- **Customer Prioritization**: Considers loyalty tiers, group membership, and seat preferences
- **Group Assignment**: Keeps families and groups together when possible
- **Preference Matching**: Attempts to match customer seat preferences (window, aisle, middle)
- **Comprehensive Statistics**: Tracks assignment success rates and preference satisfaction

## Project Structure

```
AirlineSeatAssignment/
├── customer.py              # Customer class with preferences and loyalty tiers
├── airplane.py              # Airplane class with seat matrix and assignment logic
├── sorting_algorithms.py    # Collection of sorting algorithms
├── seat_assignment_engine.py # Main engine for seat assignment
├── main.py                  # Main application and demonstrations
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd AirlineSeatAssignment
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run the main application to see demonstrations:

```bash
python main.py
```

This will show:
- Sorting algorithm comparisons
- Seat assignment demonstrations
- Algorithm performance comparisons
- Interactive mode for custom scenarios

### Programmatic Usage

```python
from customer import Customer, LoyaltyTier, SeatPreference
from airplane import Airplane
from seat_assignment_engine import SeatAssignmentEngine

# Create an airplane
airplane = Airplane(rows=10, seats_per_row=6, configuration="3-3")

# Create customers
customers = [
    Customer("C001", "John Smith", LoyaltyTier.PLATINUM, SeatPreference.WINDOW),
    Customer("C002", "Sarah Johnson", LoyaltyTier.GOLD, SeatPreference.AISLE, "FAM001", 2, True),
    Customer("C003", "Mike Davis", LoyaltyTier.SILVER, SeatPreference.MIDDLE, "FAM001", 2, False),
]

# Create assignment engine
engine = SeatAssignmentEngine(airplane)
engine.add_customers(customers)

# Assign seats
result = engine.assign_seats("custom_airline_sort")

# View results
print(engine.get_assignment_summary())
airplane.print_seat_map()
```

## Key Components

### Customer Class
- **Loyalty Tiers**: Platinum, Gold, Silver, Bronze, None
- **Seat Preferences**: Window, Aisle, Middle, No Preference
- **Group Support**: Family/group identification and leadership
- **Priority Scoring**: Automatic calculation based on loyalty and group status

### Airplane Class
- **Seat Matrix**: NumPy array representing seat layout
- **Seat Types**: Automatic determination of window/aisle/middle seats
- **Group Assignment**: Logic to keep groups together
- **Visualization**: ASCII art seat map display

### Sorting Algorithms
- **Quick Sort**: Efficient general-purpose sorting
- **Merge Sort**: Stable sorting with guaranteed O(n log n) performance
- **Heap Sort**: In-place sorting with O(n log n) performance
- **Bucket Sort**: Linear time sorting for integer priorities
- **Custom Airline Sort**: Optimized for airline seat assignment priorities

### Seat Assignment Engine
- **Algorithm Selection**: Choose from multiple sorting algorithms
- **Group Handling**: Prioritizes keeping groups together
- **Preference Matching**: Attempts to satisfy customer seat preferences
- **Statistics Tracking**: Comprehensive assignment metrics
- **Comparison Tools**: Side-by-side algorithm performance analysis

## Algorithm Details

### Custom Airline Sort
The custom algorithm is specifically designed for airline seat assignment:

1. **Groups First**: Processes family/group customers before individuals
2. **Priority Within Groups**: Sorts group members by individual priority
3. **Group Ranking**: Uses the highest priority member's score for group ranking
4. **Individual Processing**: Handles individual customers after groups
5. **Stability**: Maintains consistent ordering for equal-priority customers

### Priority Scoring
Customer priority is calculated as:
- Base score = Loyalty tier value × 10
- Group leader bonus = +5 points
- Group size bonus = +1 point per additional member (max +3)

## Configuration Options

### Airplane Configuration
- **Rows**: Number of seat rows
- **Seats per Row**: Total seats per row
- **Configuration**: Seat layout (e.g., "3-3" for 6 seats with aisle in middle)

### Customer Attributes
- **Loyalty Tier**: Affects priority scoring
- **Seat Preference**: Window, Aisle, Middle, or No Preference
- **Group Membership**: Optional group ID and size
- **Group Leadership**: Special priority for group leaders

## Performance Considerations

- **Time Complexity**: O(n log n) for most sorting algorithms
- **Space Complexity**: O(n) for customer storage and seat matrix
- **Group Assignment**: O(n²) worst case for group seat finding
- **Preference Matching**: O(n) for seat preference checking

## Future Enhancements

- **Dynamic Pricing**: Integration with seat pricing algorithms
- **Real-time Updates**: Live seat assignment updates
- **Advanced Preferences**: More granular seat preferences
- **Performance Optimization**: Parallel processing for large datasets
- **Database Integration**: Persistent storage for customer data
- **Web Interface**: Browser-based seat assignment interface

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source and available under the MIT License.
