"""Pages for the AI charging demand prediction.

station_demand_forecast   - station owner: 7-day demand forecast, peak/quiet
                            hours, expected bookings & revenue, advice
user_best_time_to_charge  - EV user: least busy times to charge at a station
demand_model_dashboard    - admin: model accuracy, key signals, retrain button
"""
from datetime import datetime, timedelta

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .ai import forecast as fc
from .ai import model as demand_model
from .models import (tbl_register, tbl_station, tbl_station_chargertypes, tbl_station_timeslot)
from .views import _parse_latlon, haversine_distance


def _int_or_none(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


# ------------------------------------------------------------------ station
def station_demand_forecast(request):
    station_id = request.session.get('id')
    station = get_object_or_404(tbl_station, id=station_id)
    chargertypes = tbl_station_chargertypes.objects.filter(station=station)

    days = _int_or_none(request.GET.get('days')) or 7
    days = max(1, min(days, 14))
    chargertype_id = _int_or_none(request.GET.get('chargertype'))
    if chargertype_id and not chargertypes.filter(id=chargertype_id).exists():
        chargertype_id = None

    today = timezone.localdate()
    dates = [today + timedelta(days=i) for i in range(days)]
    result = fc.forecast_station(station.id, days=days, start=today, chargertype_id=chargertype_id)
    rows = result['rows']

    context = {
        'station': station,
        'chargertypes': chargertypes,
        'selected_chargertype': chargertype_id,
        'days': days,
        'day_options': [3, 7, 14],
        'dates': dates,
        'method': result['method'],
        'info': result['info'],
        'has_data': bool(rows),
    }
    if rows:
        summary = fc.summarize(rows, dates)
        summary['total_expected_revenue_fmt'] = format(summary['total_expected_revenue'], ',')
        for d in summary['days']:
            d['expected_revenue_fmt'] = format(d['expected_revenue'], ',')
        for h in summary['peak_hours'] + summary['quiet_hours']:
            h['advice'] = fc.suggestion(h['percent'] / 100)
        # High-demand slots the station has not opened for booking yet.
        to_open = sorted(
            (r for r in rows if r['status'] is None and r['level'] == 'high'),
            key=lambda r: (r['date'], r['slot_hour']),
        )
        context.update({
            'summary': summary,
            'grid': fc.heatmap(rows, dates),
            'to_open': to_open[:15],
            'to_open_count': len(to_open),
        })
    return render(request, 'station/station_demand_forecast.html', context)


# --------------------------------------------------------------------- user
def user_best_time_to_charge(request):
    user = get_object_or_404(tbl_register, id=request.session.get('id'))
    user_point = _parse_latlon(user.location)

    stations = []
    for s in tbl_station.objects.filter(status='approved'):
        point = _parse_latlon(s.location)
        dist = haversine_distance(user_point[0], user_point[1], point[0], point[1]) \
            if (point and user_point) else None
        stations.append({'id': s.id, 'name': s.name, 'plc': s.plc,
                         'distance': round(dist, 1) if dist is not None else None})
    stations.sort(key=lambda s: (s['distance'] is None, s['distance'] or 0))

    today = timezone.localdate()
    date_options = [today + timedelta(days=i) for i in range(7)]

    station_id = _int_or_none(request.GET.get('station')) or (stations[0]['id'] if stations else None)
    station = tbl_station.objects.filter(id=station_id, status='approved').first() if station_id else None
    try:
        chosen_date = datetime.strptime(request.GET.get('date', ''), '%Y-%m-%d').date()
    except ValueError:
        chosen_date = today
    if chosen_date not in date_options:
        chosen_date = today

    context = {
        'stations': stations,
        'station': station,
        'date_options': date_options,
        'chosen_date': chosen_date,
        'chargertypes': [],
        'selected_chargertype': None,
    }
    if not station:
        return render(request, 'user/user_best_time_to_charge.html', context)

    chargertypes = list(tbl_station_chargertypes.objects.filter(station=station))
    chargertype_id = _int_or_none(request.GET.get('chargertype'))
    if chargertype_id not in [c.id for c in chargertypes]:
        chargertype_id = chargertypes[0].id if chargertypes else None
    context.update({'chargertypes': chargertypes, 'selected_chargertype': chargertype_id})
    if not chargertype_id:
        return render(request, 'user/user_best_time_to_charge.html', context)

    result = fc.forecast_station(station.id, days=1, start=chosen_date, chargertype_id=chargertype_id)
    rows = result['rows']
    now = timezone.localtime()
    if chosen_date == today:
        # Do not suggest times that have already passed today.
        rows = [r for r in rows if r['slot_hour'] + 0.5 > now.hour + now.minute / 60]

    available = [r for r in rows if r['status'] == 'unbooked']
    best = sorted(available, key=lambda r: (r['probability'], r['slot_hour']))[:3]
    quiet_unopened = sorted((r for r in rows if r['status'] is None),
                            key=lambda r: (r['probability'], r['slot_hour']))[:3]
    busiest = sorted(rows, key=lambda r: r['probability'], reverse=True)[:3]

    context.update({
        'rows': rows,
        'best': best,
        'quiet_unopened': quiet_unopened,
        'busiest': busiest,
        'available_count': len(available),
        'method': result['method'],
    })
    return render(request, 'user/user_best_time_to_charge.html', context)


# -------------------------------------------------------------------- admin
def demand_model_dashboard(request):
    if request.method == 'POST' and request.POST.get('action') == 'retrain':
        try:
            bundle = demand_model.train(verbose=lambda *_: None)
            messages.success(request, 'Model retrained on %s time slots.' % format(bundle['rows'], ','))
        except ValueError as exc:
            messages.error(request, str(exc))
        return redirect('demand_model_dashboard')

    info = demand_model.model_info()
    today = timezone.localdate()
    past_slots = tbl_station_timeslot.objects.filter(date__lt=today).count()
    past_booked = tbl_station_timeslot.objects.filter(date__lt=today, status='booked').count()
    context = {
        'info': info,
        'past_slots': past_slots,
        'past_booked': past_booked,
        'past_slots_fmt': format(past_slots, ','),
        'past_booked_fmt': format(past_booked, ','),
        'importance': [f for f in (info or {}).get('importance', []) if f['percent'] >= 1],
        'trained_at': (info or {}).get('trained_at', '').replace('T', ' '),
        'stations': tbl_station.objects.filter(status='approved').count(),
        'min_rows': demand_model.MIN_ROWS,
    }
    if info and info.get('metrics'):
        m = info['metrics']
        context['accuracy_pct'] = round(m.get('accuracy', 0) * 100, 1)
        context['auc'] = round(m['auc'], 3) if 'auc' in m else None
        context['baseline_auc'] = round(m['baseline_auc'], 3) if 'baseline_auc' in m else None
    return render(request, 'admin/admin_demand_model.html', context)
