"""Create realistic past booking history so the AI model has data to learn from.

A new project has almost no bookings, which is far too little to train a
model. This command fills the past N days with time slots and bookings that
follow believable patterns:

  * morning (7-10) and evening (17-21) peaks on weekdays, a midday peak on weekends
  * fast chargers busier than slow ones, pricier chargers slightly less busy
  * each station has its own popularity, plus slow growth over time
  * hotter months and public holidays change demand, with day-to-day noise

Slots that already exist in the database (real data) are never touched.
Demo bookings belong to demo users with emails ending in @demo.evcare, so
they are easy to recognise and remove (--clear).

Usage:
  python manage.py generate_demand_history                 # 180 days, all approved stations
  python manage.py generate_demand_history --days 365
  python manage.py generate_demand_history --stations 1 4
  python manage.py generate_demand_history --clear         # remove demo data only
"""
import calendar
import math
import random
from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Count
from django.utils import timezone

from evcareapp.ai.features import is_fast_charger, is_holiday, slot_start_hour
from evcareapp.auth_utils import hash_password
from evcareapp.models import (MonthlyBooking, tbl_register, tbl_station, tbl_station_booking,
                              tbl_station_chargertypes, tbl_station_timeslot, tbl_timeslot)

DEMO_DOMAIN = '@demo.evcare'

DEMO_STATIONS = [
    ('Green Charge Thrissur', 'thrissur', '10.5276, 76.2144'),
    ('VoltHub Kochi', 'kochi', '9.9312, 76.2673'),
    ('PowerPoint Palakkad', 'palakkad', '10.7867, 76.6548'),
]


def weekday_profile(hour):
    """Base chance (0-1) that a slot at this hour is booked on a weekday."""
    return (0.05
            + 0.42 * math.exp(-((hour - 8.5) ** 2) / (2 * 1.3 ** 2))
            + 0.22 * math.exp(-((hour - 13.0) ** 2) / (2 * 1.8 ** 2))
            + 0.62 * math.exp(-((hour - 18.5) ** 2) / (2 * 1.7 ** 2)))


def weekend_profile(hour):
    return (0.05
            + 0.48 * math.exp(-((hour - 12.5) ** 2) / (2 * 2.6 ** 2))
            + 0.35 * math.exp(-((hour - 18.0) ** 2) / (2 * 1.8 ** 2)))


SEASON = {1: 0.92, 2: 0.95, 3: 1.05, 4: 1.12, 5: 1.15, 6: 0.88,
          7: 0.85, 8: 0.9, 9: 0.95, 10: 1.0, 11: 1.03, 12: 1.08}


class Command(BaseCommand):
    help = 'Generate realistic past charging-slot history for training the demand model.'

    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=180, help='How many past days to fill (default 180).')
        parser.add_argument('--stations', type=int, nargs='*', help='Station IDs (default: all approved stations).')
        parser.add_argument('--seed', type=int, default=7, help='Random seed, for repeatable data.')
        parser.add_argument('--clear', action='store_true', help='Remove previously generated demo data and stop.')

    # ------------------------------------------------------------------ helpers
    def ensure_timeslots(self):
        if tbl_timeslot.objects.exists():
            return
        for h in range(24):
            tbl_timeslot.objects.create(timeslot='%02d:00 - %02d:00' % (h, (h + 1) % 24))
        self.stdout.write('Created 24 hourly time slots (none existed).')

    def ensure_stations(self, ids):
        if ids:
            stations = list(tbl_station.objects.filter(id__in=ids))
            missing = set(ids) - {s.id for s in stations}
            if missing:
                raise CommandError(f'Station(s) not found: {sorted(missing)}')
            return stations
        stations = list(tbl_station.objects.filter(status='approved'))
        if stations:
            return stations
        self.stdout.write('No approved stations found, creating 3 demo stations '
                          '(login password: demo123).')
        created = []
        for i, (name, place, loc) in enumerate(DEMO_STATIONS, 1):
            created.append(tbl_station.objects.create(
                name=name, email=f'station{i}{DEMO_DOMAIN}', pswd=hash_password('demo123'),
                phn='9000000%03d' % i, plc=place, adrs=place.title(), status='approved', location=loc,
            ))
        return created

    def ensure_chargers(self, station):
        chargers = list(tbl_station_chargertypes.objects.filter(station=station))
        if chargers:
            return chargers
        return [
            tbl_station_chargertypes.objects.create(station=station, chargertype='Type 2 (AC slow)', price=250),
            tbl_station_chargertypes.objects.create(station=station, chargertype='DC fast charger (CCS)', price=400),
        ]

    def demo_users(self, count=25):
        users = list(tbl_register.objects.filter(email__endswith=DEMO_DOMAIN, utype='user'))
        pw = hash_password('demo123')
        for i in range(len(users), count):
            users.append(tbl_register.objects.create(
                name=f'Demo User {i + 1}', email=f'user{i + 1}{DEMO_DOMAIN}', pswd=pw,
                phn='8000000%03d' % i, plc='Kerala', adrs='Kerala', gender='other',
                dob='1995-01-01', utype='user', location='10.5276, 76.2144',
                v_model=random.choice(['car', 'scooter', 'car', 'bike']),
            ))
        return users

    def clear(self):
        demo_users = tbl_register.objects.filter(email__endswith=DEMO_DOMAIN)
        booked_slot_ids = list(tbl_station_booking.objects.filter(user__in=demo_users)
                               .values_list('timeslot_id', flat=True))
        stations = list(tbl_station_booking.objects.filter(user__in=demo_users)
                        .values_list('station_id', flat=True).distinct())
        n_book = tbl_station_booking.objects.filter(user__in=demo_users).count()
        # Unbooked past slots created by the generator have no booking at all.
        today = timezone.localdate()
        real_slot_ids = tbl_station_booking.objects.exclude(user__in=demo_users).values_list('timeslot_id', flat=True)
        n_slots, _ = tbl_station_timeslot.objects.filter(
            station_id__in=stations, date__lt=today
        ).exclude(id__in=real_slot_ids).delete()
        tbl_station_timeslot.objects.filter(id__in=booked_slot_ids).delete()
        demo_users.delete()
        tbl_station.objects.filter(email__endswith=DEMO_DOMAIN).delete()
        for sid in stations:
            self.rebuild_monthly(sid)
        self.stdout.write(self.style.SUCCESS(
            f'Removed {n_book} demo bookings and {n_slots} generated past slots.'))

    def rebuild_monthly(self, station_id):
        """Recalculate MonthlyBooking for a station from the real booking rows."""
        rows = (tbl_station_booking.objects.filter(station_id=station_id)
                .values('date__year', 'date__month')
                .annotate(n=Count('id')))
        revenue = {}
        for b in tbl_station_booking.objects.filter(station_id=station_id).values('date', 'price'):
            key = (b['date'].year, b['date'].month)
            try:
                revenue[key] = revenue.get(key, 0) + float(b['price'] or 0)
            except ValueError:
                pass
        for r in rows:
            y, m = r['date__year'], r['date__month']
            MonthlyBooking.objects.update_or_create(
                station_id=station_id, year=y, month=calendar.month_name[m],
                defaults={'total_bookings': r['n'], 'total_revenue': str(int(revenue.get((y, m), 0)))},
            )

    # --------------------------------------------------------------------- main
    def handle(self, *args, **opts):
        if opts['clear']:
            with transaction.atomic():
                self.clear()
            return

        days = opts['days']
        if days < 30:
            raise CommandError('Use at least 30 days so the model has enough history.')
        rng = random.Random(opts['seed'])
        random.seed(opts['seed'])

        self.ensure_timeslots()
        catalog = []
        for ts in tbl_timeslot.objects.all():
            hour = slot_start_hour(ts.timeslot)
            if hour is not None:
                catalog.append((hour, ts))
        catalog.sort(key=lambda x: x[0])
        if not catalog:
            raise CommandError('No usable time slots found in tbl_timeslot.')

        today = timezone.localdate()
        start = today - timedelta(days=days)

        with transaction.atomic():
            stations = self.ensure_stations(opts['stations'])
            users = self.demo_users()
            total_slots = total_booked = 0

            for station in stations:
                chargers = self.ensure_chargers(station)
                popularity = rng.uniform(0.75, 1.25)
                existing = set(tbl_station_timeslot.objects.filter(
                    station=station, date__gte=start, date__lt=today
                ).values_list('date', 'chargertype_id', 'timeslot_id'))
                mean_price = sum(c.price for c in chargers) / len(chargers) or 1

                new_slots, slot_meta = [], []
                for i in range(days):
                    d = start + timedelta(days=i)
                    weekend = d.weekday() >= 5
                    day_noise = math.exp(rng.gauss(0, 0.18))           # busy/quiet days
                    growth = 0.8 + 0.4 * (i / days)                    # slow adoption growth
                    holiday = 0.75 if is_holiday(d) else 1.0
                    base_day = popularity * day_noise * growth * holiday * SEASON[d.month]
                    for c in chargers:
                        fast = 1.25 if is_fast_charger(c.chargertype) else 0.9
                        price_effect = (mean_price / c.price) ** 0.3 if c.price else 1.0
                        for hour, ts in catalog:
                            if (d, c.id, ts.id) in existing:
                                continue
                            prof = weekend_profile(hour) if weekend else weekday_profile(hour)
                            p = min(0.97, prof * base_day * fast * price_effect)
                            booked = rng.random() < p
                            new_slots.append(tbl_station_timeslot(
                                station=station, timeslot=ts, date=d, chargertype=c,
                                status='booked' if booked else 'unbooked'))
                            slot_meta.append((booked, d, c, hour))

                created = tbl_station_timeslot.objects.bulk_create(new_slots, batch_size=2000)
                # bulk_create returns PKs on PostgreSQL/SQLite/MariaDB 10.5+; refetch otherwise.
                if created and created[0].pk is None:
                    lookup = {(s.date, s.chargertype_id, s.timeslot_id): s.id for s in
                              tbl_station_timeslot.objects.filter(station=station, date__gte=start, date__lt=today)}
                    for s in created:
                        s.pk = s.id = lookup.get((s.date, s.chargertype_id, s.timeslot_id))

                bookings = []
                for slot, (booked, d, c, hour) in zip(created, slot_meta):
                    if not booked:
                        continue
                    made_at = timezone.make_aware(timezone.datetime(d.year, d.month, d.day)) \
                        - timedelta(days=rng.randint(0, 5), hours=rng.randint(0, 12))
                    user = rng.choice(users)
                    bookings.append(tbl_station_booking(
                        user=user, station=station, date=d, chargertype=c.chargertype,
                        timeslot=slot, vehicle_model=user.v_model or 'car', price=str(c.price),
                        status='completed', booking_id='demo%x' % rng.getrandbits(48),
                        booking_time=made_at,
                    ))
                tbl_station_booking.objects.bulk_create(bookings, batch_size=2000)
                self.rebuild_monthly(station.id)

                total_slots += len(created)
                total_booked += len(bookings)
                self.stdout.write(f'  {station.name}: {len(created):,} slots, {len(bookings):,} bookings')

        self.stdout.write(self.style.SUCCESS(
            f'Done: {total_slots:,} past slots and {total_booked:,} bookings over {days} days. '
            f'Next: python manage.py train_demand_model'))
