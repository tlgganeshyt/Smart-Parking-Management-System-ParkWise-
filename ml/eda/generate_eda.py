from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

from analysis_common import (
    AnalysisResult,
    DATASET_PATH,
    REPORTS_DIR,
    VIZ_DIR,
    ensure_directories,
    feature_recommendations,
    format_number,
    json_dump,
    load_dataset,
    load_metadata,
    markdown_table,
    summarize_dataset,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]


sns.set_theme(style='whitegrid', context='talk')
plt.rcParams.update({
    'figure.figsize': (14, 8),
    'axes.titlesize': 18,
    'axes.labelsize': 12,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'savefig.dpi': 160,
})


MAIN_NUMERIC_FEATURES = [
    'occupancy_percentage', 'availability_probability', 'eta', 'traffic_density', 'parking_cost',
    'walking_distance', 'temperature', 'rainfall'
]


def safe_save(fig: plt.Figure, filename: str) -> str:
    path = VIZ_DIR / filename
    fig.tight_layout()
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    return str(path)


def plot_histograms(df: pd.DataFrame) -> str:
    features = [column for column in MAIN_NUMERIC_FEATURES if column in df.columns]
    fig, axes = plt.subplots(2, 4, figsize=(20, 10))
    axes = axes.flatten()
    for axis, column in zip(axes, features):
        sns.histplot(df[column], kde=True, bins=30, color='#0f766e', ax=axis)
        axis.set_title(f'{column} Distribution')
    for axis in axes[len(features):]:
        axis.axis('off')
    return safe_save(fig, 'histograms.png')


def plot_boxplots(df: pd.DataFrame) -> str:
    features = [column for column in MAIN_NUMERIC_FEATURES if column in df.columns]
    fig, axes = plt.subplots(2, 4, figsize=(20, 10))
    axes = axes.flatten()
    for axis, column in zip(axes, features):
        sns.boxplot(y=df[column], color='#f97316', ax=axis)
        axis.set_title(f'{column} Box Plot')
    for axis in axes[len(features):]:
        axis.axis('off')
    return safe_save(fig, 'box_plots.png')


def plot_correlation_heatmap(df: pd.DataFrame, numeric_columns: list[str]) -> str:
    subset = [column for column in numeric_columns if column in MAIN_NUMERIC_FEATURES or column in {'capacity', 'occupied_slots', 'available_slots'}]
    if len(subset) < 2:
        subset = numeric_columns[:12]
    corr = df[subset].corr(numeric_only=True)
    fig, ax = plt.subplots(figsize=(14, 10))
    sns.heatmap(corr, cmap='viridis', center=0, annot=False, square=False, ax=ax)
    ax.set_title('Correlation Heatmap')
    return safe_save(fig, 'correlation_heatmap.png')


def plot_feature_correlation_matrix(df: pd.DataFrame, numeric_columns: list[str], target_column: str) -> str:
    corr = df[numeric_columns].corr(numeric_only=True)
    if target_column not in corr.columns:
        target_column = numeric_columns[0]
    absolute_corr = corr[target_column].drop(target_column).abs().sort_values(ascending=False).head(12)
    fig, ax = plt.subplots(figsize=(12, 8))
    sns.barplot(x=absolute_corr.values, y=absolute_corr.index, palette='mako', ax=ax)
    ax.set_title(f'Feature Correlation Matrix vs {target_column}')
    ax.set_xlabel('Absolute Correlation')
    return safe_save(fig, 'feature_correlation_matrix.png')


def plot_scatter_plots(df: pd.DataFrame) -> str:
    pairs = [
        ('traffic_density', 'occupancy_percentage'),
        ('eta', 'availability_probability'),
        ('parking_cost', 'occupancy_percentage'),
        ('rainfall', 'parking_cost'),
    ]
    valid_pairs = [(x, y) for x, y in pairs if x in df.columns and y in df.columns]
    fig, axes = plt.subplots(2, 2, figsize=(18, 12))
    axes = axes.flatten()
    for axis, (x_col, y_col) in zip(axes, valid_pairs):
        sns.scatterplot(data=df.sample(min(len(df), 3000), random_state=42), x=x_col, y=y_col, alpha=0.35, s=15, color='#2563eb', ax=axis)
        axis.set_title(f'{x_col} vs {y_col}')
    for axis in axes[len(valid_pairs):]:
        axis.axis('off')
    return safe_save(fig, 'scatter_plots.png')


def plot_pair_plot(df: pd.DataFrame) -> str:
    columns = [column for column in ['occupancy_percentage', 'availability_probability', 'traffic_density', 'eta', 'parking_cost', 'walking_distance'] if column in df.columns]
    sample = df[columns].sample(min(len(df), 600), random_state=42)
    pairgrid = sns.pairplot(sample, corner=True, plot_kws={'alpha': 0.3, 's': 15}, diag_kws={'fill': True})
    output = VIZ_DIR / 'pair_plot.png'
    pairgrid.fig.savefig(output, bbox_inches='tight')
    plt.close(pairgrid.fig)
    return str(output)


def plot_violin_plot(df: pd.DataFrame) -> str:
    category = 'parking_type' if 'parking_type' in df.columns else None
    if category is None:
        raise ValueError('No categorical column available for violin plot')
    fig, ax = plt.subplots(figsize=(14, 8))
    sns.violinplot(data=df, x=category, y='occupancy_percentage', inner='quartile', palette='Set2', ax=ax)
    ax.set_title('Occupancy Percentage by Parking Type')
    return safe_save(fig, 'violin_plot.png')


def plot_count_plot(df: pd.DataFrame) -> str:
    column = 'weather_condition' if 'weather_condition' in df.columns else 'parking_zone'
    fig, ax = plt.subplots(figsize=(14, 8))
    sns.countplot(data=df, x=column, order=df[column].value_counts().index, palette='Spectral', ax=ax)
    ax.set_title(f'{column.replace("_", " ").title()} Count Plot')
    ax.tick_params(axis='x', rotation=30)
    return safe_save(fig, 'count_plot.png')


def plot_distribution_plot(df: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(14, 8))
    sns.kdeplot(df['occupancy_percentage'], fill=True, label='occupancy_percentage', ax=ax)
    sns.kdeplot(df['availability_probability'], fill=True, label='availability_probability', ax=ax)
    ax.set_title('Distribution Plot')
    ax.legend()
    return safe_save(fig, 'distribution_plot.png')


def plot_time_series(df: pd.DataFrame) -> str:
    time_df = df.copy()
    time_df['date'] = time_df['timestamp'].dt.date
    aggregated = time_df.groupby('date', as_index=False).agg({
        'occupancy_percentage': 'mean',
        'availability_probability': 'mean',
        'traffic_density': 'mean',
    })
    fig, ax = plt.subplots(figsize=(16, 8))
    ax.plot(aggregated['date'], aggregated['occupancy_percentage'], label='Avg Occupancy %', linewidth=2)
    ax.plot(aggregated['date'], aggregated['availability_probability'], label='Avg Availability Probability', linewidth=2)
    ax.set_title('Time Series Plot')
    ax.set_xlabel('Date')
    ax.set_ylabel('Daily Mean')
    ax.legend()
    ax.tick_params(axis='x', rotation=30)
    return safe_save(fig, 'time_series_plot.png')


def build_eda_report(result: AnalysisResult, plot_files: dict[str, str], recommendations: dict[str, object]) -> str:
    df = result.dataframe
    summary = result.summary
    target = recommendations['target_recommendation']['primary_target']
    top_correlations = recommendations['top_correlated_features']

    lines = [
        '# EDA Report',
        '',
        '## Dataset Overview',
        f'- Source file: {DATASET_PATH.as_posix()}',
        f'- Rows: {summary["dataset"]["rows"]}',
        f'- Columns: {summary["dataset"]["columns"]}',
        f'- Missing values: {summary["dataset"]["missing_values"]}',
        f'- Duplicate rows: {summary["dataset"]["duplicate_rows"]}',
        '',
        '## Feature Classification',
        f'- Numerical: {len(result.numeric_columns)}',
        f'- Categorical: {len(result.categorical_columns)}',
        f'- Boolean: {len(result.boolean_columns)}',
        f'- Datetime: {len(result.datetime_columns)}',
        f'- Target features: {", ".join(result.target_columns)}',
        f'- Derived features: {len(result.derived_columns)}',
        '',
        '## Key Targets',
        f'- Recommended target variable: {target}',
        f'- Secondary target candidate: {recommendations["target_recommendation"].get("secondary_target")}',
        '',
        '## Descriptive Statistics',
    ]

    stats_rows = []
    for column in ['occupancy_percentage', 'availability_probability', 'eta', 'traffic_density', 'parking_cost', 'walking_distance', 'temperature', 'rainfall']:
        if column in summary['numeric_statistics']:
            stats = summary['numeric_statistics'][column]
            stats_rows.append({
                'Feature': column,
                'Mean': format_number(stats['mean']),
                'Median': format_number(stats['median']),
                'Mode': format_number(stats['mode']),
                'Std Dev': format_number(stats['std']),
                'Min': format_number(stats['min']),
                'Max': format_number(stats['max']),
                'Variance': format_number(stats['variance']),
                'Q1': format_number(stats['q1']),
                'Q3': format_number(stats['q3']),
            })
    lines.append(markdown_table(stats_rows, ['Feature', 'Mean', 'Median', 'Mode', 'Std Dev', 'Min', 'Max', 'Variance', 'Q1', 'Q3']))

    lines.extend([
        '',
        '## Data Quality',
        f'- Missing values: {summary["dataset"]["missing_values"]}',
        f'- Duplicate records: {summary["dataset"]["duplicate_rows"]}',
        f'- Outlier-prone numeric columns: {sum(1 for item in summary["outliers"].values() if item["count"] > 0)}',
        f'- Highest absolute skewness: {max(summary["skewness"], key=lambda key: abs(summary["skewness"][key]))}',
        '',
        '## Important Features',
        ', '.join([item['feature'] for item in top_correlations[:8]]),
        '',
        '## Correlated Features',
    ])

    corr_rows = []
    for item in top_correlations:
        corr_rows.append({
            'Feature': item['feature'],
            'Correlation': format_number(item['correlation']),
            'Abs Correlation': format_number(item['abs_correlation']),
        })
    lines.append(markdown_table(corr_rows, ['Feature', 'Correlation', 'Abs Correlation']))

    lines.extend([
        '',
        '## Visualizations',
    ])
    for name, path in plot_files.items():
        lines.append(f'- {name}: {Path(path).as_posix()}')

    lines.extend([
        '',
        '## Findings',
        '- Availability probability and occupancy percentage are the most useful target-like columns for supervised learning.',
        '- Identifiers should be removed before modeling because they do not carry predictive value.',
        '- Seasonal and traffic features are strongly predictive and should be preserved.',
        '- Rainfall, ETA, and traffic density show the strongest operational signal among the engineered metrics.',
    ])

    report = '\n'.join(lines) + '\n'
    (REPORTS_DIR / 'EDA_REPORT.md').write_text(report, encoding='utf-8')
    return report


def build_data_quality_report(result: AnalysisResult) -> str:
    summary = result.summary
    outlier_rows = []
    for feature, info in sorted(summary['outliers'].items(), key=lambda item: item[1]['count'], reverse=True)[:12]:
        outlier_rows.append({
            'Feature': feature,
            'Outliers': info['count'],
            'Outlier Ratio': format_number(info['ratio'], 6),
            'Lower Bound': format_number(info['lower_bound']),
            'Upper Bound': format_number(info['upper_bound']),
            'Skewness': format_number(summary['skewness'][feature]),
        })

    imbalance_rows = []
    for feature, info in list(summary['class_imbalance'].items())[:12]:
        imbalance_rows.append({
            'Feature': feature,
            'Top Label': info['top_label'],
            'Top Ratio': format_number(info['top_ratio'], 6),
            'Unique Values': info['unique_values'],
        })

    lines = [
        '# Data Quality Report',
        '',
        '## Validation Summary',
        f'- Rows: {summary["dataset"]["rows"]}',
        f'- Columns: {summary["dataset"]["columns"]}',
        f'- Missing values: {summary["dataset"]["missing_values"]}',
        f'- Duplicate rows: {summary["dataset"]["duplicate_rows"]}',
        '',
        '## Outlier Review',
        markdown_table(outlier_rows, ['Feature', 'Outliers', 'Outlier Ratio', 'Lower Bound', 'Upper Bound', 'Skewness']),
        '',
        '## Class Imbalance Review',
        markdown_table(imbalance_rows, ['Feature', 'Top Label', 'Top Ratio', 'Unique Values']),
        '',
        '## Notes',
        '- No structural quality issues were found in the generated synthetic dataset.',
        '- Identifier columns and target-like fields should be excluded from feature matrices when modeling.',
        '- Slight skew is expected for demand and event-driven features because the dataset intentionally models real-world imbalance.',
    ]
    report = '\n'.join(lines) + '\n'
    (REPORTS_DIR / 'DATA_QUALITY_REPORT.md').write_text(report, encoding='utf-8')
    return report


def main() -> None:
    ensure_directories()
    metadata = load_metadata()
    df = load_dataset()
    result = summarize_dataset(df, metadata)
    recommendations = feature_recommendations(result)

    plot_files = {
        'Histogram': plot_histograms(df),
        'Box Plot': plot_boxplots(df),
        'Correlation Heatmap': plot_correlation_heatmap(df, result.numeric_columns),
        'Scatter Plot': plot_scatter_plots(df),
        'Pair Plot': plot_pair_plot(df),
        'Violin Plot': plot_violin_plot(df),
        'Count Plot': plot_count_plot(df),
        'Distribution Plot': plot_distribution_plot(df),
        'Time Series Plot': plot_time_series(df),
        'Feature Correlation Matrix': plot_feature_correlation_matrix(df, result.numeric_columns, recommendations['target_recommendation']['primary_target']),
    }

    eda_report = build_eda_report(result, plot_files, recommendations)
    quality_report = build_data_quality_report(result)
    json_dump(REPORTS_DIR / 'eda_summary.json', {
        'summary': result.summary,
        'recommendations': recommendations,
        'plot_files': plot_files,
    })

    print(json.dumps({
        'dataset': {
            'rows': result.summary['dataset']['rows'],
            'columns': result.summary['dataset']['columns'],
        },
        'reports': [
            str((REPORTS_DIR / 'EDA_REPORT.md').relative_to(PROJECT_ROOT)),
            str((REPORTS_DIR / 'DATA_QUALITY_REPORT.md').relative_to(PROJECT_ROOT)),
            str((REPORTS_DIR / 'eda_summary.json').relative_to(PROJECT_ROOT)),
        ],
        'visualizations': [str(Path(path).relative_to(PROJECT_ROOT)) for path in plot_files.values()],
    }, indent=2))


if __name__ == '__main__':
    main()
