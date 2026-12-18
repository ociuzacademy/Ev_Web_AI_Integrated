"""Tests for the bug fixes and the AI demand prediction.

Run with:  python manage.py test evcareapp
(set EVCARE_DB=sqlite to run them without MySQL)
"""
import os
import shutil
import tempfile
from datetime import timedelta

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone

from .auth_utils import PASSWORD_PLACEHOLDER, hash_password, is_hashed
from .models import (DeliveryBoy, MonthlyBooking, tbl_investor, tbl_notifications, tbl_order,
                     tbl_payment, tbl_product, tbl_register, tbl_service, tbl_service_booking,
                     tbl_servicetypes, tbl_category, tbl_station, tbl_station_booking,
                     tbl_station_chargertypes, tbl_station_timeslot, tbl_timeslot, tbl_cart)


# All fields the registration / profile forms send.
PROFILE = {'name': 'N', 'adrs': 'a', 'phn': '1', 'plc': 'p', 'gender': 'male', 'dob': '2000-01-01',
           'location': '10.52, 76.21', 'model': 'car'}


class BaseData(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = tbl_register.objects.create(name='U', email='u@x.com', pswd='123', utype='user',
                                               location='10.52, 76.21', v_model='car')
        cls.admin = tbl_register.objects.create(name='admin', email='admin@x.com', pswd='123', utype='admin')
        cls.station = tbl_station.objects.create(name='Near', email='s@x.com', pswd='123', status='approved',
                                                 location='10.53, 76.22')
        cls.far = tbl_station.objects.create(name='Far', email='far@x.com', pswd='123', status='approved',
                                             location='11.50, 76.21')
        cls.mid = tbl_station.objects.create(name='Mid', email='mid@x.com', pswd='123', status='approved',
                                             location='10.60, 76.21')
        cls.service = tbl_service.objects.create(name='Svc', email='svc@x.com', pswd='123', status='approved')
        cls.investor = tbl_investor.objects.create(name='Inv', email='inv@x.com', pswd='123', status='approved')
        cls.charger = tbl_station_chargertypes.objects.create(station=cls.station, chargertype='fast charger', price=300)
        for h in range(24):
            tbl_timeslot.objects.create(timeslot='%02d:00 - %02d:00' % (h, (h + 1) % 24))

    def login(self, email, pswd='123'):
        return self.client.post('/login/', {'email': email, 'pswd': pswd})


class AuthTests(BaseData):
    def test_plain_password_is_upgraded_to_hash(self):
        self.login('u@x.com')
        self.assertEqual(self.client.session['utype'], 'user')
        self.user.refresh_from_db()
        self.assertTrue(is_hashed(self.user.pswd))
        # still works after the upgrade
        self.client.get('/logout/')
        self.login('u@x.com')
        self.assertEqual(self.client.session['utype'], 'user')

    def test_wrong_password_rejected(self):
        resp = self.login('u@x.com', 'nope')
        self.assertIn(b'Invalid user Credentials', resp.content)
        self.assertNotIn('id', self.client.session)

    def test_registration_hashes_password(self):
        self.client.post('/user_register/', dict(PROFILE, email='new@x.com', pswd='secret'))
        self.assertTrue(is_hashed(tbl_register.objects.get(email='new@x.com').pswd))

    def test_duplicate_email_across_roles_blocked_for_service(self):
        self.client.post('/service_register/', {'name': 'S2', 'email': 's@x.com', 'pswd': 'x'})
        self.assertFalse(tbl_service.objects.filter(email='s@x.com').exists())

    def test_logout_does_not_recurse(self):
        self.login('u@x.com')
        resp = self.client.get('/logout/')
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn('id', self.client.session)

    def test_edit_profile_keeps_password_when_placeholder_sent(self):
        self.login('u@x.com')
        page = self.client.get('/user_edit_profile/')
        self.assertContains(page, PASSWORD_PLACEHOLDER)
        before = tbl_register.objects.get(id=self.user.id).pswd
        self.client.post('/user_edit_profile/', dict(PROFILE, email='u@x.com', pswd=PASSWORD_PLACEHOLDER))
        self.assertEqual(tbl_register.objects.get(id=self.user.id).pswd, before)
        self.client.get('/logout/')
        self.login('u@x.com')
        self.assertEqual(self.client.session['utype'], 'user')


class RoleAccessTests(BaseData):
    def test_anonymous_redirected_to_login(self):
        resp = self.client.get('/user_home/')
        self.assertIn(b'/login/', resp.content)

    def test_user_cannot_open_station_pages(self):
        self.login('u@x.com')
        resp = self.client.get('/station_home/')
        self.assertIn(b'do not have access', resp.content)
        self.assertEqual(self.client.get('/user_home/').status_code, 200)

    def test_station_cannot_open_admin_pages(self):
        self.login('s@x.com')
        self.assertIn(b'do not have access', self.client.get('/admin_home/').content)


class StationAndBookingTests(BaseData):
    def make_slots(self, day, hours):
        return [tbl_station_timeslot.objects.create(
            station=self.station, chargertype=self.charger, date=day,
            timeslot=tbl_timeslot.objects.get(timeslot__startswith='%02d:00' % h)) for h in hours]

    def test_station_list_sorted_by_real_distance(self):
        self.login('u@x.com')
        data = self.client.get('/user_view_stations/').context['data']
        self.assertEqual([d['name'] for d in data], ['Near', 'Mid', 'Far'])

    def test_saving_a_slot_keeps_booking_history(self):
        old_day = timezone.localdate() - timedelta(days=30)
        old = self.make_slots(old_day, [10])[0]
        tbl_station_booking.objects.create(user=self.user, station=self.station, date=old_day, timeslot=old)
        self.make_slots(timezone.localdate() + timedelta(days=1), [11])
        self.assertTrue(tbl_station_booking.objects.filter(timeslot=old).exists())

    def test_book_cancel_and_no_double_booking(self):
        day = timezone.localdate() + timedelta(days=1)
        a, b = self.make_slots(day, [9, 10])
        self.login('u@x.com')
        post = {'date': day.isoformat(), 'chargertype': self.charger.id,
                'timeslot_ids': f'{a.id},{b.id}', 'vehicle_model': 'car'}
        self.assertEqual(self.client.post(f'/user_book_station/{self.station.id}/', post).status_code, 200)
        a.refresh_from_db()
        self.assertEqual(a.status, 'booked')
        # same slots again -> refused
        self.assertEqual(self.client.post(f'/user_book_station/{self.station.id}/', post).status_code, 400)
        # a slot from another station is refused
        other_charger = tbl_station_chargertypes.objects.create(station=self.far, chargertype='t2', price=100)
        other = tbl_station_timeslot.objects.create(station=self.far, chargertype=other_charger, date=day,
                                                    timeslot=tbl_timeslot.objects.first())
        bad = dict(post, timeslot_ids=str(other.id))
        self.assertEqual(self.client.post(f'/user_book_station/{self.station.id}/', bad).status_code, 400)
        # cancel now works for "paid" bookings
        booking = tbl_station_booking.objects.filter(timeslot=a).first()
        self.client.get(f'/user_cancel_station_bookings/{booking.id}/')
        a.refresh_from_db()
        self.assertEqual(a.status, 'unbooked')

    def test_station_approves_whole_multi_slot_booking(self):
        day = timezone.localdate() + timedelta(days=1)
        slots = self.make_slots(day, [9, 10, 11])
        for s in slots:
            tbl_station_booking.objects.create(user=self.user, station=self.station, date=day, timeslot=s,
                                               booking_id='abc', status='paid')
        first = tbl_station_booking.objects.filter(booking_id='abc').first()
        self.login('s@x.com')
        self.client.get(f'/station_approve_bookings/{first.id}/')
        self.assertEqual(tbl_station_booking.objects.filter(booking_id='abc', status='approved').count(), 3)

    def test_statistics_only_for_logged_in_station(self):
        day = timezone.localdate() - timedelta(days=1)
        s = self.make_slots(day, [9])[0]
        s.status = 'booked'
        s.save()
        far_charger = tbl_station_chargertypes.objects.create(station=self.far, chargertype='t2', price=999)
        tbl_station_timeslot.objects.create(station=self.far, chargertype=far_charger, date=day,
                                            timeslot=tbl_timeslot.objects.first(), status='booked')
        self.login('s@x.com')
        ctx = self.client.get('/station_timeslot_statistics/').context
        self.assertEqual(ctx['overall_sum'], 300)


class PaymentAndServiceTests(BaseData):
    def test_card_number_masked_and_cvv_not_stored(self):
        cat = tbl_category.objects.create(category='c')
        prod = tbl_product.objects.create(name='p', brand='b', price=10, stock=5, service=self.service, category=cat)
        cart = tbl_cart.objects.create(user=self.user, product=prod, quantity='1', total_price='10', status='pending')
        tbl_order.objects.create(user_id=self.user, cart_id=cart, product_id=prod, order_id='O1', total='10')
        self.login('u@x.com')
        self.client.post('/user_payment/', {'order_id': 'O1', 'cardname': 'A', 'cardnumber': '4111111111111234',
                                            'carddate': '12/30', 'cardcvv': '123'})
        pay = tbl_payment.objects.get()
        self.assertEqual(pay.card_number, 'XXXX-XXXX-XXXX-1234')
        self.assertEqual(pay.card_cvv, '')

    def test_service_reject_notifies_user_by_id(self):
        st = tbl_servicetypes.objects.create(service=self.service, servicetype='battery')
        b = tbl_service_booking.objects.create(user=self.user, service=self.service, servicetype=st, status='pending')
        self.login('svc@x.com')
        self.client.get(f'/service_reject/{b.id}/')
        self.assertTrue(tbl_notifications.objects.filter(user_id=str(self.user.id), utype='user').exists())

    def test_admin_sees_approved_services(self):
        self.login('admin@x.com')
        self.assertIn(self.service, list(self.client.get('/admin_view_approved_services/').context['data']))


class DemandAITests(TestCase):
    """Generate demo history, train the model, and open the AI pages."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.tmp = tempfile.mkdtemp()
        cls.override = override_settings(DEMAND_MODEL_PATH=os.path.join(cls.tmp, 'm.joblib'))
        cls.override.enable()

    @classmethod
    def tearDownClass(cls):
        cls.override.disable()
        shutil.rmtree(cls.tmp, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        call_command('generate_demand_history', days=60, verbosity=0, stdout=open(os.devnull, 'w'))
        self.station = tbl_station.objects.filter(status='approved').first()
        tbl_register.objects.create(name='admin', email='admin@x.com', pswd=hash_password('a'), utype='admin')
        tbl_register.objects.create(name='U', email='u@x.com', pswd=hash_password('a'), utype='user',
                                    location='10.52, 76.21')

    def test_history_is_generated(self):
        self.assertGreater(tbl_station_timeslot.objects.filter(status='booked').count(), 100)
        self.assertTrue(MonthlyBooking.objects.filter(station=self.station).exists())

    def test_pages_work_before_and_after_training(self):
        # station page works even before a model exists (statistical fallback)
        self.client.post('/login/', {'email': self.station.email, 'pswd': 'demo123'})
        resp = self.client.get('/station_demand_forecast/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context['method'], 'statistical')

        # admin trains the model from the dashboard
        admin = self.client_class()
        admin.post('/login/', {'email': 'admin@x.com', 'pswd': 'a'})
        admin.post('/admin_demand_model/', {'action': 'retrain'})
        dash = admin.get('/admin_demand_model/')
        self.assertIsNotNone(dash.context['info'])
        self.assertGreater(dash.context['info']['metrics']['auc'], 0.6)

        resp = self.client.get('/station_demand_forecast/?days=3')
        self.assertEqual(resp.context['method'], 'model')
        summary = resp.context['summary']
        self.assertEqual(len(summary['days']), 3)
        # the generator puts the busiest weekday time in the evening
        evening = {'%02d:00' % h for h in range(16, 22)}
        self.assertTrue(any(summary['peak_hours'][0]['slot_label'].startswith(e) for e in evening))

        user = self.client_class()
        user.post('/login/', {'email': 'u@x.com', 'pswd': 'a'})
        page = user.get('/user_best_time_to_charge/', {'station': self.station.id,
                                                       'date': (timezone.localdate() + timedelta(days=1)).isoformat()})
        self.assertEqual(page.status_code, 200)
        self.assertEqual(len(page.context['rows']), 24 * 1)

    def test_clear_removes_demo_data(self):
        call_command('generate_demand_history', clear=True, stdout=open(os.devnull, 'w'))
        self.assertFalse(tbl_register.objects.filter(email__endswith='@demo.evcare').exists())
