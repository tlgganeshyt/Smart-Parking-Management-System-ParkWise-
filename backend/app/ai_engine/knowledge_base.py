"""
Knowledge Base Module for Smart Parking Management System.
Defines vehicle dimension profiles, facility standards, clearance rules, and compatibility matrices.
"""

VEHICLE_PROFILES = {
    "Bike": {
        "min_length": 1.5,
        "max_length": 2.5,
        "min_width": 0.6,
        "max_width": 1.0,
        "compatible_slot_types": ["Bike", "Compact", "Standard"],
    },
    "Car": {
        "min_length": 3.8,
        "max_length": 4.9,
        "min_width": 1.6,
        "max_width": 1.9,
        "compatible_slot_types": ["Standard", "Large", "EV enabled", "Accessible"],
    },
    "SUV": {
        "min_length": 4.6,
        "max_length": 5.4,
        "min_width": 1.8,
        "max_width": 2.1,
        "compatible_slot_types": ["Standard", "Large", "EV enabled"],
    },
    "Truck": {
        "min_length": 5.0,
        "max_length": 7.0,
        "min_width": 2.0,
        "max_width": 2.5,
        "compatible_slot_types": ["Large"],
    },
}

DEFAULT_PREFERENCES = {
    "compatibility": 30,
    "accessibility": 20,
    "congestion": 20,
    "proximity": 30,
}
