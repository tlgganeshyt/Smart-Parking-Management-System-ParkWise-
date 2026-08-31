# Generation Rules

## Record Construction Rules

- Every generated row must represent a plausible parking context.
- Occupancy must remain within capacity constraints.
- Latitude and longitude must remain within valid coordinate ranges.
- Costs must be non-negative.
- Probability fields must remain normalized.

## Correlation Rules

- Weather and traffic influence occupancy.
- Events influence demand pressure.
- Season and holiday rules influence zone-specific behavior.
- User preferences influence availability probability and ranking readiness.

## Scale Rules

- The generator must support 10K, 50K, 100K, and 500K record outputs.
- Generation must be reproducible with a seed.