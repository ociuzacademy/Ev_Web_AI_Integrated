"""Feature engineering for the charging demand model.

One row = one charging time slot at one station, for one charger type, on one
date. The model predicts the probability that the slot gets booked.

Features
--------
Calendar     : slot start hour (+ sin/cos), day of week, weekend, month,
               Indian national holiday flag
Charger      : fast/slow charger flag, price, price relative to the station
History      : how often similar slots were booked in the past, computed only
               from dates *before* the slot (no peeking at the answer):
                 - station booking rate, last 28 days
                 - this slot (station + charger + time), last 8 weeks
                 - this slot on the same weekday, last 12 weeks
                 - was the same slot booked exactly 1 week earlier
"""
import re
from datetime import date, timedelta

from django.utils import timezone

import numpy as np
import pandas as pd

FEATURES = [
    'hour', 'hour_sin', 'hour_cos', 'dow', 'is_weekend', 'month', 'is_holiday',
    'is_fast', 'price', 'price_rel',
    'station_rate_28d', 'slot_rate_8w', 'slot_dow_rate_12w', 'booked_last_week',
]

FEATURE_LABELS = {
    'hour': 'Time of day',
    'hour_sin': 'Time of day (cyclic)',
    'hour_cos': 'Time of day (cyclic 2)',
    'dow': 'Day of week',
    'is_weekend': 'Weekend',
    'month': 'Month',
    'is_holiday': 'Public holiday',
    'is_fast': 'Fast charger',
    'price': 'Price',
    'price_rel': 'Price vs. station average',
    'station_rate_28d': 'Station busyness (28 days)',
    'slot_rate_8w': 'Same slot history (8 weeks)',
    'slot_dow_rate_12w': 'Same slot & weekday (12 weeks)',
    'booked_last_week': 'Booked same time last week',
}

# Fixed-date national holidays in India (month, day).
NATIONAL_HOLIDAYS = {(1, 1), (1, 26), (5, 1), (8, 15), (10, 2), (12, 25)}

FAST_WORDS = ('fast', 'dc', 'ccs', 'chademo', 'rapid', 'super', 'level 3', 'level3')

SMOOTHING = 5.0  # strength of the prior when a slot has little history

_TIME_RE = re.compile(r'(\d{1,2})\s*[:.]\s*(\d{2})')


def slot_start_hour(label):
    """'17:30 - 18:00' -> 17.5. Returns None if no time is found."""
    m = _TIME_RE.search(str(label or ''))
    if not m:
        return None
    h, mnt = int(m.group(1)), int(m.group(2))
    if h > 23 or mnt > 59:
        return None
    return h + mnt / 60.0


def is_fast_charger(name):
    text = str(name or '').lower()
    return int(any(word in text for word in FAST_WORDS))


def is_holiday(d):
    return int((d.month, d.day) in NATIONAL_HOLIDAYS)


def add_calendar_features(df):
    """df needs columns: date (datetime64), slot_hour, chargertype_name, price."""
    df['hour'] = df['slot_hour'].astype(float)
    df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
    df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
    df['dow'] = df['date'].dt.dayofweek
    df['is_weekend'] = (df['dow'] >= 5).astype(int)
    df['month'] = df['date'].dt.month
    df['is_holiday'] = [is_holiday(d) for d in df['date'].dt.date]
    df['is_fast'] = df['chargertype_name'].map(is_fast_charger).astype(int)
    df['price'] = df['price'].astype(float)
    station_mean_price = df.groupby('station_id')['price'].transform('mean').replace(0, np.nan)
    df['price_rel'] = (df['price'] / station_mean_price).fillna(1.0)
    return df


def _window_rate(history_daily, targets, key_cols, days, prior):
    """Smoothed booking rate in [end - days, end) for every target row.

    history_daily: key_cols + date + booked + n   (one row per key per day)
    targets      : key_cols + end (datetime64, exclusive end of the window)
    """
    out = np.full(len(targets), prior, dtype=float)
    if history_daily.empty or targets.empty:
        return out
    window = np.timedelta64(days, 'D')
    hist_groups = {k: g for k, g in history_daily.groupby(key_cols, sort=False)}
    for key, idx in targets.groupby(key_cols, sort=False).groups.items():
        g = hist_groups.get(key)
        if g is None:
            continue
        g = g.sort_values('date')
        dates = g['date'].values
        cum_b = np.concatenate([[0.0], np.cumsum(g['booked'].values, dtype=float)])
        cum_n = np.concatenate([[0.0], np.cumsum(g['n'].values, dtype=float)])
        ends = targets.loc[idx, 'end'].values
        hi = np.searchsorted(dates, ends, side='left')
        lo = np.searchsorted(dates, ends - window, side='left')
        b = cum_b[hi] - cum_b[lo]
        n = cum_n[hi] - cum_n[lo]
        out[targets.index.get_indexer(idx)] = (b + SMOOTHING * prior) / (n + SMOOTHING)
    return out


def add_history_features(targets, history, prior, origin=None):
    """Add the history features to `targets`.

    targets : rows to describe (station_id, chargertype_id, slot_hour, date)
    history : past slots with a known outcome (same columns + booked)
    origin  : None while training (each row only sees dates before itself);
              today's date when forecasting (rows only see data before today).
    """
    targets = targets.reset_index(drop=True)
    targets['date'] = pd.to_datetime(targets['date'])
    if origin is None:
        end = targets['date']
    else:
        end = targets['date'].where(targets['date'] < origin, origin)
    targets['end'] = end

    hist = history.copy()
    hist['date'] = pd.to_datetime(hist['date'])
    hist['dow'] = hist['date'].dt.dayofweek
    targets['dow'] = targets['date'].dt.dayofweek

    def daily(keys):
        return (hist.groupby(keys + ['date'], sort=False)['booked']
                .agg(['sum', 'count']).rename(columns={'sum': 'booked', 'count': 'n'}).reset_index())

    st_keys = ['station_id']
    slot_keys = ['station_id', 'chargertype_id', 'slot_hour']
    dow_keys = slot_keys + ['dow']

    targets['station_rate_28d'] = _window_rate(daily(st_keys), targets, st_keys, 28, prior)
    targets['slot_rate_8w'] = _window_rate(daily(slot_keys), targets, slot_keys, 56, prior)
    targets['slot_dow_rate_12w'] = _window_rate(daily(dow_keys), targets, dow_keys, 84, prior)

    # Same slot exactly 7 days earlier: 1 booked, 0 free, -1 unknown/no slot.
    last = hist[slot_keys + ['date', 'booked']].copy()
    last['date'] = last['date'] + pd.Timedelta(days=7)
    last = last.groupby(slot_keys + ['date'], as_index=False)['booked'].max()
    targets = targets.merge(last.rename(columns={'booked': 'booked_last_week'}),
                            on=slot_keys + ['date'], how='left')
    if origin is not None:
        unknown = (targets['date'] - pd.Timedelta(days=7)) >= origin
        targets.loc[unknown, 'booked_last_week'] = np.nan
    targets['booked_last_week'] = targets['booked_last_week'].fillna(-1).astype(float)
    return targets.drop(columns=['end'])


def _empty_history():
    """Empty history frame with proper dtypes (so .dt and merges still work)."""
    return pd.DataFrame({
        'station_id': pd.Series(dtype='int64'),
        'chargertype_id': pd.Series(dtype='int64'),
        'chargertype_name': pd.Series(dtype='object'),
        'price': pd.Series(dtype='float64'),
        'date': pd.Series(dtype='datetime64[ns]'),
        'slot_hour': pd.Series(dtype='float64'),
        'booked': pd.Series(dtype='int64'),
    })


def load_slot_history(until=None):
    """All station time slots from the database as a DataFrame.

    Only dates before `until` (default: today) are returned, because only those
    have a final booked/unbooked outcome.
    """
    from evcareapp.models import tbl_station_timeslot

    until = until or timezone.localdate()
    rows = tbl_station_timeslot.objects.filter(date__lt=until).values(
        'station_id', 'chargertype_id', 'chargertype__chargertype', 'chargertype__price',
        'date', 'timeslot__timeslot', 'status',
    )
    df = pd.DataFrame.from_records(list(rows))
    if df.empty:
        return _empty_history()
    df = df.rename(columns={
        'chargertype__chargertype': 'chargertype_name',
        'chargertype__price': 'price',
    })
    df['slot_hour'] = df['timeslot__timeslot'].map(slot_start_hour)
    df = df.dropna(subset=['slot_hour'])
    df['date'] = pd.to_datetime(df['date'])
    df['booked'] = (df['status'].str.lower() == 'booked').astype(int)
    return df[['station_id', 'chargertype_id', 'chargertype_name', 'price', 'date', 'slot_hour', 'booked']]


def build_training_frame(history):
    """Feature matrix for every past slot (each row sees only earlier dates)."""
    prior = float(history['booked'].mean()) if len(history) else 0.3
    frame = add_history_features(history.copy(), history, prior, origin=None)
    frame = add_calendar_features(frame)
    return frame, prior


def date_range(start, days):
    return [start + timedelta(days=i) for i in range(days)]
