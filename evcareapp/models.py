from django.db import models
from django.utils import timezone
from PIL import Image
import os
from django.conf import settings 
class tbl_register(models.Model):
    name=models.CharField(max_length=100,default="")
    email=models.CharField(max_length=100,default="")
    pswd=models.CharField(max_length=100,default="")
    phn=models.CharField(max_length=100,default="")
    plc=models.CharField(max_length=100,default="")
    adrs=models.CharField(max_length=100,default="")
    gender=models.CharField(max_length=100,default="")
    dob=models.CharField(max_length=100,default="")
    utype=models.CharField(max_length=100,default="")
    location=models.CharField(max_length=100,default="")
    v_model =models.CharField(max_length=100,default="")


class tbl_investor(models.Model):
    name=models.CharField(max_length=100,default="")
    email=models.CharField(max_length=100,default="")
    pswd=models.CharField(max_length=100,default="")
    phn=models.CharField(max_length=100,default="")
    plc=models.CharField(max_length=100,default="")
    gender=models.CharField(max_length=100,default="")
    adrs=models.CharField(max_length=100,default="")
    status=models.CharField(max_length=100,default="")
    location=models.CharField(max_length=100,default="")

class tbl_station(models.Model):
    name = models.CharField(max_length=100, default="")
    email = models.CharField(max_length=100, default="")
    pswd = models.CharField(max_length=100, default="")
    phn = models.CharField(max_length=100, default="")
    plc = models.CharField(max_length=100, default="")
    adrs = models.CharField(max_length=100, default="")
    status = models.CharField(max_length=100, default="")
    image = models.ImageField(upload_to='images', default='null.jpeg')
    location = models.CharField(max_length=100, default="")
    franchise = models.ForeignKey(tbl_investor, on_delete=models.CASCADE, null=True, default=None)

    
class tbl_service(models.Model):
    name=models.CharField(max_length=100,default="")
    email=models.CharField(max_length=100,default="")
    pswd=models.CharField(max_length=100,default="")
    phn=models.CharField(max_length=100,default="")
    plc=models.CharField(max_length=100,default="")
    adrs=models.CharField(max_length=100,default="")
    status=models.CharField(max_length=100,default="")
    image=models.ImageField(upload_to='images',default='null.jpeg')
    location=models.CharField(max_length=100,default="")
    
class tbl_servicetypes(models.Model):
    service=models.ForeignKey(tbl_service, on_delete=models.CASCADE)
    servicetype= models.CharField(max_length=100,default="")



class DeliveryBoy(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    password = models.CharField(max_length=100)
    image = models.ImageField(upload_to='delivery_boy_images/')
    geographical_area = models.CharField(max_length=100)
    licence_number = models.CharField(max_length=50)
    expiry_date = models.DateField()
    insurance_info = models.CharField(max_length=200)
    location=models.CharField(max_length=100,null=True)
    

    def __str__(self):
        return self.name
# class tbl_admin(models.Model):
#      email=models.CharField(max_length=100,default="")
#      pswd=models.CharField(max_length=100,default="")
     
class tbl_station_chargertypes(models.Model):
    station = models.ForeignKey(tbl_station, on_delete=models.CASCADE)
    price = models.IntegerField(default=0)
    chargertype = models.CharField(max_length=100,default="")
    
class tbl_timeslot(models.Model):
    timeslot = models.CharField(max_length=100)
    def __str__(self):
        return self.timeslot
    
class tbl_station_timeslot(models.Model):
    station = models.ForeignKey(tbl_station, on_delete=models.CASCADE)
    timeslot = models.ForeignKey(tbl_timeslot, on_delete=models.CASCADE)
    date = models.DateField()
    chargertype= models.ForeignKey(tbl_station_chargertypes, on_delete=models.CASCADE)
    status = models.CharField(max_length=100,default="unbooked")
    # FIX: the old save() deleted every timeslot older than yesterday each time
    # any slot was saved. Because bookings point to timeslots with CASCADE,
    # that silently wiped all booking history (and the revenue numbers built
    # on it). Past slots are now kept; pages only show upcoming dates anyway,
    # and the history is what the AI demand model learns from.


class tbl_station_booking(models.Model):
    user = models.ForeignKey(tbl_register, on_delete=models.CASCADE)
    station = models.ForeignKey(tbl_station, on_delete=models.CASCADE)
    date = models.DateField()
    chargertype = models.CharField(max_length=50, default="")
    timeslot = models.ForeignKey(tbl_station_timeslot, on_delete=models.CASCADE) 
    vehicle_model = models.CharField(max_length=20, default="")
    price = models.CharField(max_length=50, default="")
    status = models.CharField(max_length=50, default="pending")
    booking_id = models.CharField(max_length=50, default="1")
    booking_time = models.DateTimeField(default=timezone.now)  # Add booking_time field
    
from django.utils import timezone

class BookingIDReference(models.Model):
    booking = models.ForeignKey(tbl_station_booking, on_delete=models.CASCADE)
    timeslots = models.ManyToManyField(tbl_station_timeslot)
    user_id = models.ForeignKey(tbl_register, on_delete=models.CASCADE)  # Add user_id field
    price = models.DecimalField(max_digits=10, decimal_places=2)  # Add price field
    timestamp = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"BookingIDReference - Booking ID: {self.booking_id}"

class BookingReference(models.Model):
    booking_reference_id = models.AutoField(primary_key=True)
    booking_ids = models.ManyToManyField(BookingIDReference)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"BookingReference - Reference ID: {self.booking_reference_id}, Total Price: {self.total_price}"

    
class tbl_service_booking(models.Model):
    user=models.ForeignKey(tbl_register, on_delete=models.CASCADE,blank=True, null=True)
    service=models.ForeignKey(tbl_service,on_delete=models.CASCADE, blank=True,null=True)
    servicetype= models.ForeignKey(tbl_servicetypes, on_delete=models.CASCADE)
    vehicle_type=models.CharField(max_length=100, default='')
    time=models.CharField(max_length=100, default='')
    date=models.CharField(max_length=100, default='')
    status=models.CharField(max_length=100, default='')
    service_status=models.CharField(max_length=100, default='')

    
    
class tbl_category(models.Model):
    category = models.CharField(max_length=100, default="")
    image = models.ImageField(upload_to='category_images/', null=True, blank=True)
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.image:
            img = Image.open(self.image.path)
            # Resize the image to a fixed size (300x300) without antialiasing
            img = img.resize((300, 300), Image.BOX)
            # Save the resized image back to the same path
            img.save(self.image.path)

    
class tbl_product(models.Model):
    name=models.CharField(max_length=250)
    brand = models.CharField(max_length=250)
    description = models.TextField(blank=True )
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='products', blank=True)
    stock = models.IntegerField()
    available = models.BooleanField(default=True)
    service = models.ForeignKey(tbl_service, on_delete=models.CASCADE)
    category = models.ForeignKey(tbl_category, on_delete=models.CASCADE)

class tbl_cart(models.Model):
    quantity = models.CharField(max_length=100, default='')
    date = models.CharField(max_length=100, default='')
    total_price = models.CharField(max_length=100, default='')
    status = models.CharField(max_length=100, default='')
    product= models.ForeignKey( tbl_product, on_delete=models.CASCADE, blank=True, null=True)
    user = models.ForeignKey(tbl_register, on_delete=models.CASCADE, blank=True, null=True)
    
class tbl_order(models.Model):
    user_id = models.ForeignKey(tbl_register, on_delete=models.CASCADE,blank=True, null=True)
    cart_id = models.ForeignKey(tbl_cart, on_delete=models.CASCADE,blank=True, null=True)
    product_id = models.ForeignKey(tbl_product, on_delete=models.CASCADE,blank=True, null=True)
    total = models.CharField(max_length=30, default='')
    date = models.CharField(max_length=100, default='')
    time = models.CharField(max_length=100, default='')
    payment_status = models.CharField(max_length=30, default='')
    order_id = models.CharField(max_length=100, default='')
    order_status = models.CharField(max_length=30, default='Not Delivered')
    delivery_boy = models.ForeignKey(DeliveryBoy, on_delete=models.CASCADE, null=True, blank=True)
    
    
# class tbl_station_order(models.Model):
#     user_id = models.ForeignKey(tbl_register, on_delete=models.CASCADE,blank=True, null=True)
#     booking_id = models.CharField(max_length=30, default='')
#     date = models.CharField(max_length=100, default='')
#     time = models.CharField(max_length=100, default='')
#     payment_status = models.CharField(max_length=30, default='')
#     order_id = models.CharField(max_length=100, default='')
#     order_status = models.CharField(max_length=30, default='Not Delivered')
    
    
from django.utils import timezone

class AllottedWork(models.Model):
    order = models.ForeignKey(tbl_order, on_delete=models.CASCADE,blank=True, null=True)
    delivery_boy = models.ForeignKey(DeliveryBoy, on_delete=models.CASCADE,blank=True, null=True)
    delivery_date = models.CharField(max_length=50,default=timezone.now)  # Set default value to current date
    delivery_status = models.CharField(max_length=50, choices=(
        ('Pending', 'Pending'), 
        ('Delivered', 'Delivered'),
        ('Undelivered', 'Undelivered'),  # Corrected spelling for 'Undelivered'
    ), default='Pending')



    
class tbl_payment(models.Model):
    user_id = models.ForeignKey(tbl_register, on_delete=models.CASCADE,blank=True, null=True)
    # product_id = models.ForeignKey(tbl_shopdetails, on_delete=models.CASCADE,blank=True, null=True)
    order_id = models.ForeignKey(tbl_order, on_delete=models.CASCADE,blank=True, null=True)
    date = models.CharField(max_length=100, default='')
    total_amt = models.CharField(max_length=100, default='')
    card_name = models.CharField(max_length=100, default='')
    card_number = models.CharField(max_length=100, default='')
    card_date = models.CharField(max_length=100, default='')
    card_cvv = models.CharField(max_length=100, default='')
    card_expdate = models.CharField(max_length=100, default='')
    pay_status = models.CharField(max_length=100, default='')
    
class tbl_station_payment(models.Model):
    user_id = models.ForeignKey(tbl_register, on_delete=models.CASCADE,blank=True, null=True)
    # product_id = models.ForeignKey(tbl_shopdetails, on_delete=models.CASCADE,blank=True, null=True)
    booking = models.ForeignKey(tbl_station_booking, on_delete=models.CASCADE,blank=True, null=True)
    date = models.CharField(max_length=100, default='')
    total_amt = models.CharField(max_length=100, default='')
    card_name = models.CharField(max_length=100, default='')
    card_number = models.CharField(max_length=100, default='')
    card_date = models.CharField(max_length=100, default='')
    card_cvv = models.CharField(max_length=100, default='')
    card_expdate = models.CharField(max_length=100, default='')
    pay_status = models.CharField(max_length=100, default='')


# class Cart(models.Model):
#     user = models.ForeignKey(tbl_register, on_delete=models.CASCADE, blank=True, null=True)
#     date_added = models.DateField(auto_now_add=True)

#     class Meta:
#         db_table = 'Cart'
#         ordering = ['date_added']

# class CartItem(models.Model):
#     product = models.ForeignKey(tbl_product, on_delete=models.CASCADE)
#     cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
#     quantity = models.IntegerField()
#     date = models.DateTimeField(auto_now_add=True)  # Changed to DateTimeField
#     total_price = models.DecimalField(max_digits=10, decimal_places=2)  # Example for total_price as a decimal field
#     status = models.CharField(max_length=100, default='')
#     class Meta:
#         db_table = 'CartItem'

#     def sub_total(self):
#         return self.product.price * self.quantity

#     def __str__(self):
#         return '{}'.format(self.product)


# models.py
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

class MonthlyBooking(models.Model):
    station = models.ForeignKey(tbl_station, on_delete=models.CASCADE)
    month = models.CharField(max_length=20)
    total_revenue=models.CharField(max_length=20)
    year = models.IntegerField()
    total_bookings = models.IntegerField(default=0)


class StationCost(models.Model):
    station = models.ForeignKey('tbl_station', on_delete=models.CASCADE)
    year = models.PositiveIntegerField()
    month = models.CharField(max_length=20)
    electricity_cost = models.DecimalField(max_digits=10, decimal_places=2)
    maintenance_cost = models.DecimalField(max_digits=10, decimal_places=2)
    operational_cost = models.DecimalField(max_digits=10, decimal_places=2)
    other_expenses = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)  # Add this field

    def save(self, *args, **kwargs):
        # Calculate the total cost before saving
        self.total_cost = self.calculate_total_cost()
        super().save(*args, **kwargs)

    def calculate_total_cost(self):
    # Perform the calculation for total cost
        # FIX: other_expenses is optional; float(None) used to crash the save.
        total_cost = (float(self.electricity_cost or 0) + float(self.maintenance_cost or 0)
                      + float(self.operational_cost or 0) + float(self.other_expenses or 0))
        return total_cost

    def __str__(self):
        return f"{self.year} - {self.month} - Total Cost: {self.total_cost}"


class Investment(models.Model):
    station = models.ForeignKey('tbl_station', on_delete=models.CASCADE)
    investor = models.ForeignKey('tbl_investor', on_delete=models.CASCADE, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2) 
    time_period = models.IntegerField()
    date = models.DateTimeField(default=timezone.now, editable=False)  # Use DateTimeField with auto_now_add
    pay_status = models.CharField(max_length=100, default='pending')
    maturity_date = models.DateTimeField(null=True, blank=True)
    estimated_balance = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    def save(self, *args, **kwargs):
        # FIX: the old version only called super().save() for brand-new rows,
        # so every later update (e.g. marking an investment as paid) was lost.
        if self.estimated_balance is None and self.amount is not None:
            self.estimated_balance = self.amount
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Investment {self.pk} - Station ID {self.station_id}"


class tbl_resources(models.Model):
    station = models.ForeignKey('tbl_station', on_delete=models.CASCADE)
    chargertypes = models.CharField(max_length=500)
    total_parking_spaces = models.PositiveIntegerField(default=0)
    charging_spaces = models.PositiveIntegerField(default=0)
    restrooms_available = models.BooleanField(default=False)
    wifi_available = models.BooleanField(default=False)
    
class tbl_station_stocks(models.Model):
    station = models.ForeignKey('tbl_station', on_delete=models.CASCADE)
    # Charging Stations
    total_charging_stations = models.PositiveIntegerField(default=0)
    fast_chargers = models.PositiveIntegerField(default=0)
    standard_chargers = models.PositiveIntegerField(default=0)
    # Charging Cables
    charging_cables_available = models.PositiveIntegerField(default=0)
    type1_cables = models.PositiveIntegerField(default=0)
    type2_cables = models.PositiveIntegerField(default=0)
    ccs_cables = models.PositiveIntegerField(default=0)
    chademo_cables = models.PositiveIntegerField(default=0)
    # Power Capacity
    available_power_capacity_kw = models.DecimalField(max_digits=8, decimal_places=2)
    # Parking Spaces
    total_parking_spaces = models.PositiveIntegerField(default=0)
    charging_spaces = models.PositiveIntegerField(default=0)
    # Battery Swapping Station
    fully_charged_batteries_available = models.PositiveIntegerField(default=0)
    # EV-related Accessories
    adapters_available = models.PositiveIntegerField(default=0)
    rfid_cards_available = models.PositiveIntegerField(default=0)
    mobile_apps_available = models.PositiveIntegerField(default=0)
    # Amenities and Services
    convenience_store_available = models.BooleanField(default=False)
    restrooms_available = models.BooleanField(default=False)
    wifi_available = models.BooleanField(default=False)
    maintenance_services_available = models.BooleanField(default=False)
    # Maintenance Supplies
    basic_tools_available = models.BooleanField(default=False)
    
    

    
class tbl_add_stocks(models.Model):
    station = models.ForeignKey('tbl_station', on_delete=models.CASCADE)
    item    = models.CharField(max_length=100, default='')
    date=models.CharField(max_length=100, default='')
    no_of_items = models.PositiveIntegerField(default=0)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    
class tbl_notifications(models.Model):
    user_id= models.CharField(max_length=250, default=0)
    message = models.CharField(max_length=250, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    utype = models.CharField(max_length=100, default='')
    
class tbl_feedback_rating(models.Model):
    feedback = models.CharField(max_length=100, default='')
    ratings = models.IntegerField(default=0, blank=True, null=True)
    date = models.CharField(max_length=100, default='')
    user = models.CharField(max_length=100, default='')
    utype = models.CharField(max_length=100, default='')
    
class ProfitPercentageEntry(models.Model):
    station=models.ForeignKey(tbl_station, on_delete=models.CASCADE)  # Change the field type based on your actual station ID type
    year = models.IntegerField()
    profit = models.FloatField(default=0.0)
    profit_percentage = models.FloatField(default=0.0)

    def __str__(self):
        return f"{self.year} - Station ID {self.station_id}"
    

class Profit(models.Model):
    station=models.ForeignKey(tbl_station, on_delete=models.CASCADE)  # Change the field type based on your actual station ID type
    profit_percentage = models.FloatField(default=0.0)
    
class partnership_request(models.Model):
    station=models.ForeignKey(tbl_station, on_delete=models.CASCADE)
    franchise= models.ForeignKey(tbl_investor, on_delete= models.CASCADE)
    message = models.TextField()
    # website = models.CharField(max_length=100, default='')
    timestamp = models.DateTimeField(default=timezone.now)
    status=models.CharField(max_length=100, default='pending')
    
