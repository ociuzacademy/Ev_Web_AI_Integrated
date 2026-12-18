# utils.py
from .models import MonthlyBooking
from django.utils import timezone


def update_monthly_booking(booking):
    station = booking.station  # Assuming you have a 'station' field in your booking model

    # Get current month and year
    now = timezone.now()
    month = now.strftime('%B')  # Full month name
    year = now.year

    # Check if a MonthlyBooking entry exists for the current month and year
    monthly_booking, created = MonthlyBooking.objects.get_or_create(
        station=station,
        month=month,
        year=year,
    )

    # Increment the total_bookings count
    monthly_booking.total_bookings += 1
    monthly_booking.save()
