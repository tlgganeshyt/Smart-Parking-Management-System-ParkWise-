from __future__ import annotations

import json
from pathlib import Path

from analysis_common import (
    REPORTS_DIR,
    ensure_directories,
    feature_recommendations,
    load_dataset,
    load_metadata,
    summarize_dataset,
)


def build_feature_engineering_report() -> str:
    metadata = load_metadata()
    df = load_dataset()
    result = summarize_dataset(df, metadata)
    recommendations = feature_recommendations(result)

    target = recommendations['target_recommendation']['primary_target']
    lines = [
        '# Feature Engineering Report',
        '',
        '## Recommended Target',
        f'- Primary target: {target}',
        f'- Target type: {recommendations["target_recommendation"]["target_type"]}',
        f'- Reason: {recommendations["target_recommendation"]["reason"]}',
        '',
        '## Encoding Strategy',
        '- One-hot encoding: parking_type, parking_zone, city, season, weather_condition, event_type, vehicle_type',
        '- Label encoding: only as a fallback for model-specific experiments where ordinal compression is explicitly needed',
        '- Boolean handling: keep boolean columns as binary indicators',
        '',
        '## Scaling Strategy',
        '- Scale numeric demand and distance features before linear, distance-based, or neural models',
        '- Suggested scaled features: ' + ', '.join(recommendations['features_to_scale']),
        '',
        '## Normalization Strategy',
        '- Normalize skewed or bounded positive features using log1p or min-max scaling where appropriate',
        '- Suggested normalization candidates: ' + ', '.join(recommendations['features_to_normalize']),
        '',
        '## Features to Remove',
        '- ' + ', '.join(recommendations['features_to_remove']),
        '',
        '## Derived Features',
    ]
    for item in recommendations['derived_feature_suggestions']:
        lines.append(f'- {item}')

    lines.extend([
        '',
        '## Time Features',
    ])
    for item in recommendations['time_feature_suggestions']:
        lines.append(f'- {item}')

    lines.extend([
        '',
        '## Rolling Features',
    ])
    for item in recommendations['rolling_feature_suggestions']:
        lines.append(f'- {item}')

    lines.extend([
        '',
        '## Interaction Features',
    ])
    for item in recommendations['interaction_feature_suggestions']:
        lines.append(f'- {item}')

    lines.extend([
        '',
        '## Model Candidates',
    ])
    for algorithm in recommendations['recommended_algorithms']:
        lines.append(f'- {algorithm}')

    lines.extend([
        '',
        '## Notes',
        '- The dataset is suitable for supervised regression on availability or occupancy signals.',
        '- Identifiers should stay out of the training matrix to avoid leakage and memorization.',
        '- Use time-based validation if you split by timestamp to preserve temporal structure.',
    ])

    report = '\n'.join(lines) + '\n'
    (REPORTS_DIR / 'FEATURE_ENGINEERING_REPORT.md').write_text(report, encoding='utf-8')
    top_features = [item['feature'] for item in recommendations['top_correlated_features'][:10]]
    (REPORTS_DIR / 'FEATURE_SELECTION.md').write_text('\n'.join([
        '# Feature Selection',
        '',
        '## Keep',
        '- ' + ', '.join(top_features),
        '',
        '## Remove',
        '- ' + ', '.join(recommendations['features_to_remove']),
        '',
        '## Encode',
        '- ' + ', '.join(recommendations['features_to_encode']),
    ]) + '\n', encoding='utf-8')
    return report


def main() -> None:
    ensure_directories()
    report = build_feature_engineering_report()
    print(json.dumps({
        'report': str((REPORTS_DIR / 'FEATURE_ENGINEERING_REPORT.md').relative_to(Path(__file__).resolve().parents[2])),
        'feature_selection': str((REPORTS_DIR / 'FEATURE_SELECTION.md').relative_to(Path(__file__).resolve().parents[2])),
        'preview_lines': report.splitlines()[:10],
    }, indent=2))


if __name__ == '__main__':
    main()
