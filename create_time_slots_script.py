# create_time_slots_script.py
import os
import django
from django.utils import timezone

# Set the Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "evcare.settings")
django.setup()

from evcareapp.models import tbl_timeslot  # Replace 'evcareapp' with the name of your Django app

# script to create time slots for a specified time range with a 30-minute gap
def create_time_slots(start_time, end_time):
    # FIX: deleting tbl_timeslot cascades to every station slot AND every
    # booking that uses it, wiping all booking history (and the data the AI
    # model learns from). Only (re)create the list when it is safe.
    from evcareapp.models import tbl_station_timeslot
    if tbl_station_timeslot.objects.exists():
        print("Station time slots already exist; not deleting the time slot list "
              "(that would delete all bookings). Nothing changed.")
        return
    tbl_timeslot.objects.all().delete()

    # Create time slots with a 30-minute gap
    current_time = start_time
    while current_time < end_time:
        # Format the time as HH:MM
        from_time = current_time.strftime("%H:%M")
        
        # Increment time by 30 minutes to get the "to" time
        current_time += timezone.timedelta(minutes=60)
        
        to_time = current_time.strftime("%H:%M")

        # Create a new time slot object
        time_slot = f"{from_time} - {to_time}"
        tbl_timeslot.objects.create(timeslot=time_slot)

# Set the desired start and end times
start_time = timezone.datetime(2023, 1, 1, 0, 0)  # Example: 8:00 AM
end_time = timezone.datetime(2023, 1, 1, 23, 59)  # Example: 5:00 PM

# Call the function to create time slots
create_time_slots(start_time, end_time)
