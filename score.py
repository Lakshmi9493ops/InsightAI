def dashboard_score(df):
    """Simple data-quality score based on missing and duplicate records."""
    score = 100
    if len(df) == 0:
        return 0
    missing_ratio = float(df.isna().sum().sum()) / max(df.size, 1)
    duplicate_ratio = float(df.duplicated().sum()) / max(len(df), 1)
    score -= min(40, round(missing_ratio * 100))
    score -= min(30, round(duplicate_ratio * 100))
    return max(0, min(100, int(score)))
