# Leakage Review

- Target: availability_probability
- Excluded features: record_id, parking_id, parking_name, timestamp, occupied_slots, available_slots, occupancy_percentage, predicted_occupancy, historical_occupancy, average_daily_occupancy, weekly_occupancy, monthly_occupancy
- Reason: direct identifiers and occupancy-derived aggregates were removed to prevent leakage.
