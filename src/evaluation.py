"""Evaluation for "Untapped Sun": the test year 2025, training windows and the check for Canton Lucerne (G3).

Used by notebooks/04_evaluation.ipynb. The models and scores come from src/data_modeling.py.
"""
import pandas as pd

from src.data_preparation import ROOT, TZ

FEED_IN = ROOT / "data" / "external" / "pronovo"   # not in the repository, see load_feed_in()


def training_window(last_year, years):
    """The last `years` years (1.5 = 18 months) up to 31.12. of `last_year`, as a slice for .loc."""
    end = pd.Timestamp(f"{last_year + 1}-01-01", tz=TZ)
    start = end - pd.DateOffset(months=int(round(12 * years)))
    return slice(start, end - pd.Timedelta(hours=1))


def monthly_errors(prediction, truth):
    """MAE and mean error (bias) per month, both in % of the month's mean observed value."""
    ok = prediction.notna() & truth.notna()
    error, month = (prediction - truth)[ok], truth.index.month[ok]
    mean = truth[ok].groupby(month).mean()
    return pd.DataFrame({"MAE, %": error.abs().groupby(month).mean() / mean * 100,
                         "bias, %": error.groupby(month).mean() / mean * 100}).rename_axis("month")


def day_types(data, year):
    """Type of every day of `year`, judged afterwards with measured values (for the analysis, not a model input).

    fog day: Pilatus more than twice as bright as the Lucerne stations and at least 1.5 kWh/m² on Pilatus (EDA);
    snow on the panels: is_snow_cover_day (EDA); all others: other day.
    """
    d = data.loc[str(year)].resample("D").agg({"radiation_PIL": "mean", "radiation_mean": "mean", "is_snow_cover_day": "max"})
    kind = pd.Series("other day", index=d.index)
    kind[(d["radiation_PIL"] > 2 * d["radiation_mean"]) & (d["radiation_PIL"] * 24 / 1000 >= 1.5)] = "fog day"
    kind[d["is_snow_cover_day"].astype(bool)] = "snow on the panels"
    return kind


def snow_on_the_ground(data, year, min_cm=1):
    """True for every day of `year` with at least `min_cm` of snow at Luzern or Schüpfheim (measured from 2023).

    This is snow on the ground at two stations of the canton. It is not the same as a snow-cover day of the EDA,
    which is a day on which the national output fell below 35 % of what the sunlight explains.
    """
    depth = data.loc[str(year), ["snow_depth_LUZ", "snow_depth_SPF"]].resample("D").max()
    return (depth >= min_cm).any(axis=1)


def scores_by_group(predictions, truth, groups):
    """MAE and bias in % of the mean for every prediction, per group of hours (dict name -> boolean mask)."""
    rows = {}
    for name, mask in groups.items():
        t = truth[mask]
        row = {"days": int(mask.sum() / 24)}
        for label, p in predictions.items():
            row[f"{label}: MAE, %"] = (p[mask] - t).abs().mean() / t.mean() * 100 if len(t) else float("nan")
            row[f"{label}: bias, %"] = (p[mask] - t).mean() / t.mean() * 100 if len(t) else float("nan")
        rows[name] = row
    return pd.DataFrame(rows).T


def load_feed_in(folder=FEED_IN, canton="LU"):
    """Measured PV feed-in of one canton per hour in MW, or None if the files are not there.

    Source: Pronovo AG (pronovo.ch), load profiles of photovoltaics per canton, 15-minute values, one CSV per
    quarter named <yyyymm>_CH_PV_<canton>_Quartal_def.csv. The files may not be redistributed, so they are not in
    the repository: download them from pronovo.ch into data/external/pronovo/. Only the feed-in into the grid is
    measured (not the electricity used in the building), for the plants registered with Pronovo.
    The time stamp is the end of the 15 minutes in UTC; the result is indexed like our hourly table (start of the hour).
    """
    files = sorted(folder.glob(f"*_CH_PV_{canton}_Quartal_def.csv")) if folder.exists() else []
    if not files:
        return None
    parts = []
    for f in files:
        t = pd.read_csv(f, sep=";", skiprows=1, encoding="latin-1").iloc[:, :4]
        t.columns = ["utc", "local", "draw_kWh", "feed_in_kWh"]
        t.index = pd.to_datetime(t["utc"], format="%d.%m.%Y %H:%M", utc=True) - pd.Timedelta(minutes=15)
        parts.append(t["feed_in_kWh"])
    quarter_hours = pd.concat(parts).sort_index()
    quarter_hours = quarter_hours[~quarter_hours.index.duplicated()]
    return (quarter_hours.resample("h").sum(min_count=4) / 1000).tz_convert(TZ).rename("feed_in_MW")


def feed_in_coverage(folder=FEED_IN, canton="LU"):
    """Number of plants and their capacity in MVA behind the feed-in, as the source states it at the end of each month."""
    files = sorted(folder.glob(f"*_CH_PV_{canton}_Quartal_def.csv")) if folder.exists() else []
    rows = []
    for f in files:
        t = pd.read_csv(f, sep=";", skiprows=1, encoding="latin-1").iloc[:, :6]
        t.columns = ["utc", "local", "draw_kWh", "feed_in_kWh", "capacity_kVA", "plants"]
        t = t.dropna(subset=["plants"])
        month = (pd.to_datetime(t["utc"], format="%d.%m.%Y %H:%M", utc=True) - pd.Timedelta(minutes=15)).dt.tz_convert(TZ).dt.strftime("%Y-%m")
        rows.append(pd.DataFrame({"plants": t["plants"].astype(int).values, "capacity, MVA": (t["capacity_kVA"] / 1000).values}, index=month.values))
    return pd.concat(rows).rename_axis("month") if rows else None


def implausible_months(feed_in, estimate, threshold=0.3):
    """Months in which the measured feed-in is below `threshold` × our estimate (usually about 0.65): an error in the source."""
    both = pd.concat([feed_in, estimate], axis=1).dropna()
    monthly = both.groupby(both.index.strftime("%Y-%m")).sum()
    return list(monthly.index[monthly.iloc[:, 0] / monthly.iloc[:, 1] < threshold])
