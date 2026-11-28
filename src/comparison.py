"""Population-weighted county benchmarks for the atlas."""


def county_share(frame, group):
    """Report a county share only when all numerator/denominator pairs are known."""
    counts = frame[[group, "population"]]
    total = counts.population.sum()
    if counts.isna().any().any() or total <= 0:
        return float("nan")
    return 100 * counts[group].sum() / total
