"""Turn the trained model into forecasts for pages.

forecast_station() returns, for one station, the predicted probability that
each time slot is booked on each of the next few days. If no model has been
trained yet, it falls back to a simple statistical estimate built from the
same history features, so the pages still work (and say so).
"""
from datetime import date, timedelta

from django.utils import timezone

import numpy as np
import pandas as pd

from evcareapp.models import tbl_station_chargertypes, tbl_station_timeslot, tbl_timeslot

from . import model as demand_model
from .features import (FEATURES, add_calendar_features, add_history_features,
                       load_slot_history, slot_start_hour)

HIGH = 0.65
LOW = 0.30


def demand_level(p):
    if p is None:
        return 'unknown'
    if p >= HIGH:
        return 'high'
    if p >= LOW:
        return 'medium'
    return 'low'


def suggestion(p):
    """Short, practical advice for a station owner."""
    level = demand_level(p)
    if level == 'high':
        return 'Peak time: keep all chargers open; a small peak price (+10%) is possible.'
    if level == 'medium':
        return 'Normal demand.'
    return 'Quiet time: good for offers or charger maintenance.'


def slot_catalog():
    """All configured time slots as [(hour, label)] sorted by start time."""
    slots = []
    for label in tbl_timeslot.objects.values_list('timeslot', flat=True):
        hour = slot_start_hour(label)
        if hour is not None:
            slots.append((hour, label))
    if not slots:
        slots = [(float(h), '%02d:00 - %02d:00' % (h, (h + 1) % 24)) for h in range(24)]
    # one label per start time
    unique = {}
    for hour, label in sorted(slots):
        unique.setdefault(hour, label)
    return sorted(unique.items())


def _history_for(station_id, today):
    history = load_slot_history(until=today)
    station_hist = history[history['station_id'] == station_id]
    prior = float(history['booked'].mean()) if len(history) else 0.3
    return station_hist, prior


def forecast_station(station_id, days=7, start=None, chargertype_id=None):
    """Forecast every slot of one station.

    Returns a dict:
      rows    : list of dicts (date, chargertype, slot label/hour, probability,
                level, actual slot status if the station already created it)
      method  : 'model' or 'statistical'
      info    : model metadata (or None)
    """
    today = timezone.localdate()
    start = start or today
    dates = [start + timedelta(days=i) for i in range(days)]

    chargers = tbl_station_chargertypes.objects.filter(station_id=station_id)
    if chargertype_id:
        chargers = chargers.filter(id=chargertype_id)
    chargers = list(chargers)
    catalog = slot_catalog()
    if not chargers:
        return {'rows': [], 'method': None, 'info': demand_model.model_info(), 'catalog': catalog}

    records = []
    for d in dates:
        for c in chargers:
            for hour, label in catalog:
                records.append({
                    'station_id': station_id, 'chargertype_id': c.id,
                    'chargertype_name': c.chargertype, 'price': c.price,
                    'date': pd.Timestamp(d), 'slot_hour': hour, 'slot_label': label,
                })
    targets = pd.DataFrame.from_records(records)

    history, prior = _history_for(station_id, today)
    frame = add_history_features(targets, history, prior, origin=pd.Timestamp(today))
    frame = add_calendar_features(frame)

    bundle = demand_model.load()
    if bundle:
        proba = bundle['model'].predict_proba(frame[FEATURES])[:, 1]
        method = 'model'
    else:
        # Fallback: blend of this slot's weekday history and recent history.
        proba = (0.6 * frame['slot_dow_rate_12w'] + 0.4 * frame['slot_rate_8w']).values
        method = 'statistical'
    frame['probability'] = np.clip(proba, 0, 1)

    # Real slot status for slots the station has already opened.
    existing = tbl_station_timeslot.objects.filter(
        station_id=station_id, date__in=dates, chargertype_id__in=[c.id for c in chargers],
    ).values('id', 'date', 'chargertype_id', 'timeslot__timeslot', 'status')
    status_map = {}
    for e in existing:
        hour = slot_start_hour(e['timeslot__timeslot'])
        if hour is not None:
            status_map[(e['date'], e['chargertype_id'], hour)] = (e['status'], e['id'])

    rows = []
    for r in frame.itertuples(index=False):
        d = r.date.date()
        status, slot_id = status_map.get((d, r.chargertype_id, r.slot_hour), (None, None))
        p = float(r.probability)
        rows.append({
            'date': d,
            'chargertype_id': r.chargertype_id,
            'chargertype': r.chargertype_name,
            'price': float(r.price),
            'slot_hour': r.slot_hour,
            'slot_label': r.slot_label,
            'probability': p,
            'percent': int(round(p * 100)),
            'level': demand_level(p),
            'status': status,          # 'booked' / 'unbooked' / None (not opened)
            'slot_id': slot_id,
        })
    return {'rows': rows, 'method': method, 'info': demand_model.model_info(), 'catalog': catalog}


def summarize(rows, dates):
    """Numbers for the station dashboard."""
    by_date = {d: [] for d in dates}
    for r in rows:
        by_date.setdefault(r['date'], []).append(r)

    days = []
    for d in dates:
        items = by_date.get(d, [])
        expected = sum(r['probability'] for r in items)
        revenue = sum(r['probability'] * r['price'] for r in items)
        peak = max(items, key=lambda r: r['probability']) if items else None
        days.append({
            'date': d,
            'expected_bookings': round(expected, 1),
            'expected_revenue': round(revenue),
            'peak_slot': peak['slot_label'] if peak else '-',
            'peak_percent': peak['percent'] if peak else 0,
            'already_booked': sum(1 for r in items if r['status'] == 'booked'),
        })

    # Average probability per time of day across the whole period.
    by_hour = {}
    for r in rows:
        by_hour.setdefault((r['slot_hour'], r['slot_label']), []).append(r['probability'])
    hourly = [
        {'slot_label': label, 'slot_hour': hour, 'percent': int(round(100 * np.mean(v))),
         'level': demand_level(float(np.mean(v)))}
        for (hour, label), v in sorted(by_hour.items())
    ]
    peak_hours = sorted(hourly, key=lambda h: h['percent'], reverse=True)[:5]
    quiet_hours = sorted(hourly, key=lambda h: h['percent'])[:5]

    return {
        'days': days,
        'hourly': hourly,
        'peak_hours': peak_hours,
        'quiet_hours': quiet_hours,
        'total_expected_bookings': round(sum(d['expected_bookings'] for d in days), 1),
        'total_expected_revenue': round(sum(d['expected_revenue'] for d in days)),
    }


def heatmap(rows, dates):
    """Grid of rows = time slots, columns = dates, value = average probability."""
    cells = {}
    for r in rows:
        cells.setdefault((r['slot_hour'], r['slot_label'], r['date']), []).append(r)
    slots = sorted({(r['slot_hour'], r['slot_label']) for r in rows})
    grid = []
    for hour, label in slots:
        line = []
        for d in dates:
            items = cells.get((hour, label, d), [])
            if items:
                p = float(np.mean([i['probability'] for i in items]))
                booked = sum(1 for i in items if i['status'] == 'booked')
                line.append({'percent': int(round(p * 100)), 'level': demand_level(p),
                             'booked': booked, 'total': len(items)})
            else:
                line.append({'percent': None, 'level': 'unknown', 'booked': 0, 'total': 0})
        grid.append({'slot_label': label, 'cells': line})
    return grid
