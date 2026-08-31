from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
METADATA_PATH = ROOT / 'metadata' / 'column_metadata.json'


@dataclass
class ValidationResult:
    rows: int
    columns: int
    missing_values: int
    duplicates: int
    invalid_ranges: int
    invalid_coordinates: int
    data_type_issues: int
    status: str


def load_metadata() -> list[dict[str, Any]]:
    with METADATA_PATH.open('r', encoding='utf-8') as file_handle:
        return json.load(file_handle)


def is_float(value: str) -> bool:
    try:
        float(value)
        return True
    except ValueError:
        return False


def is_int(value: str) -> bool:
    try:
        int(value)
        return '.' not in value and 'e' not in value.lower()
    except ValueError:
        return False


def is_bool(value: str) -> bool:
    return value.lower() in {'true', 'false'}


def check_range(column: str, value: str, row: dict[str, str]) -> tuple[bool, str | None]:
    if column in {'latitude'}:
        return (-90 <= float(value) <= 90, 'Invalid latitude')
    if column in {'longitude'}:
        return (-180 <= float(value) <= 180, 'Invalid longitude')
    if column in {'capacity', 'occupied_slots', 'available_slots', 'expected_crowd', 'predicted_occupancy'}:
        return (int(value) >= 0, f'{column} must be non-negative')
    if column == 'security_rating':
        return (1.0 <= float(value) <= 5.0, 'security_rating out of range')
    if column in {'humidity', 'occupancy_percentage'}:
        return (0.0 <= float(value) <= 100.0, f'{column} out of range')
    if column in {'traffic_density', 'road_congestion', 'availability_probability'}:
        return (0.0 <= float(value) <= 1.0, f'{column} out of range')
    if column in {'parking_cost', 'average_speed', 'eta', 'distance', 'walking_distance', 'temperature', 'rainfall', 'wind_speed', 'event_distance', 'preferred_distance', 'preferred_cost'}:
        return (float(value) >= 0.0, f'{column} must be non-negative')
    if column == 'available_slots':
        return (int(value) <= int(row['capacity']), 'available_slots exceeds capacity')
    if column == 'occupied_slots':
        return (int(value) <= int(row['capacity']), 'occupied_slots exceeds capacity')
    if column == 'month':
        return (1 <= int(value) <= 12, 'month out of range')
    if column == 'hour':
        return (0 <= int(value) <= 23, 'hour out of range')
    if column == 'minute':
        return (0 <= int(value) <= 59, 'minute out of range')
    if column == 'week':
        return (1 <= int(value) <= 53, 'week out of range')
    if column == 'day':
        return (1 <= int(value) <= 31, 'day out of range')
    return True, None


def infer_type_ok(column: str, value: str) -> bool:
    integer_columns = {'capacity', 'occupied_slots', 'available_slots', 'hour', 'minute', 'day', 'week', 'month', 'expected_crowd', 'predicted_occupancy'}
    float_columns = {'latitude', 'longitude', 'parking_cost', 'security_rating', 'traffic_density', 'average_speed', 'road_congestion', 'eta', 'distance', 'walking_distance', 'temperature', 'humidity', 'rainfall', 'wind_speed', 'event_distance', 'historical_occupancy', 'average_daily_occupancy', 'weekly_occupancy', 'monthly_occupancy', 'preferred_distance', 'preferred_cost', 'occupancy_percentage', 'availability_probability'}
    boolean_columns = {'covered_parking', 'ev_charging', 'accessibility', 'weekend', 'holiday', 'peak_hour', 'nearby_event', 'ev_vehicle'}
    if column in integer_columns:
        return is_int(value)
    if column in float_columns:
        return is_float(value)
    if column in boolean_columns:
        return is_bool(value)
    return True


def validate_dataset(input_path: Path) -> ValidationResult:
    metadata = load_metadata()
    expected_columns = [item['column'] for item in metadata]
    duplicate_tracker: set[tuple[str, str]] = set()
    duplicate_count = 0
    missing_values = 0
    invalid_ranges = 0
    invalid_coordinates = 0
    data_type_issues = 0
    row_count = 0

    with input_path.open('r', encoding='utf-8', newline='') as csv_file:
        reader = csv.DictReader(csv_file)
        actual_columns = reader.fieldnames or []
        if actual_columns != expected_columns:
            raise ValueError(f'Column mismatch. Expected {len(expected_columns)} columns, found {len(actual_columns)} columns.')

        for row in reader:
            row_count += 1
            key = (row['parking_id'], row['timestamp'])
            if key in duplicate_tracker:
                duplicate_count += 1
            else:
                duplicate_tracker.add(key)

            for column, value in row.items():
                if value == '':
                    missing_values += 1
                    continue
                if not infer_type_ok(column, value):
                    data_type_issues += 1
                    continue
                ok, _ = check_range(column, value, row)
                if not ok:
                    invalid_ranges += 1
                if column in {'latitude', 'longitude'}:
                    invalid_coordinates += 0 if ok else 1

            if not (-90 <= float(row['latitude']) <= 90 and -180 <= float(row['longitude']) <= 180):
                invalid_coordinates += 1

    status = 'PASS' if all(count == 0 for count in [missing_values, duplicate_count, invalid_ranges, invalid_coordinates, data_type_issues]) else 'FAIL'
    return ValidationResult(
        rows=row_count,
        columns=len(expected_columns),
        missing_values=missing_values,
        duplicates=duplicate_count,
        invalid_ranges=invalid_ranges,
        invalid_coordinates=invalid_coordinates,
        data_type_issues=data_type_issues,
        status=status,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Validate synthetic ParkSense AI datasets.')
    parser.add_argument('--input', type=str, required=True, help='Path to the generated CSV file')
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = validate_dataset(Path(args.input))
    print(json.dumps(result.__dict__, indent=2))
    raise SystemExit(0 if result.status == 'PASS' else 1)


if __name__ == '__main__':
    main()