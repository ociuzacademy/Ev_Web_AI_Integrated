from django.shortcuts import render,redirect,get_object_or_404,reverse
from.models import*
from django.http import HttpResponse, HttpResponseBadRequest,HttpResponseRedirect, HttpResponseServerError
from math import radians, sin, cos, sqrt, atan2
from datetime import datetime
from django.contrib import messages
from .utils import update_monthly_booking
from django.db.models import Subquery,OuterRef
from django.http import JsonResponse, Http404
from django.db import transaction
from .auth_utils import (hash_password, verify_password, password_for_update,
                         mask_passwords, mask_card_number, PASSWORD_PLACEHOLDER)


def _email_taken(email, exclude=None):
    """True if any account type already uses this email."""
    checks = [
        (tbl_register, 'user'), (tbl_station, 'station'), (tbl_service, 'service'),
        (tbl_investor, 'investor'), (DeliveryBoy, 'delivery'),
    ]
    for model, role in checks:
        qs = model.objects.filter(email=email)
        if exclude and exclude[0] == role:
            qs = qs.exclude(id=exclude[1])
        if qs.exists():
            return True
    return False


def index(request):
    return render(request,'index.html')


def login(request):
    # FIX: passwords are now checked against a hash (old plain-text passwords
    # are still accepted once and then upgraded). The hard-coded
    # admin@gmail.com / 123 shortcut was removed; the admin account in
    # tbl_register is used instead. The role is stored in the session so the
    # RoleAccessMiddleware can stop users from opening other roles' pages.
    if request.method == "POST":
        pswd = request.POST.get('pswd', '')
        email = request.POST.get('email', '').strip()

        candidates = [
            (tbl_register.objects.filter(email=email, utype="admin"), 'pswd', 'admin', 'admin/admin_home.html'),
            (tbl_register.objects.filter(email=email, utype="user"), 'pswd', 'user', 'user/user_home.html'),
            (tbl_station.objects.filter(email=email, status='approved'), 'pswd', 'station', 'station/station_home.html'),
            (tbl_service.objects.filter(email=email, status__iexact="approved"), 'pswd', 'service', 'service/service_home.html'),
            (DeliveryBoy.objects.filter(email=email), 'password', 'delivery', 'delivery/delivery_home.html'),
            (tbl_investor.objects.filter(email=email, status="approved"), 'pswd', 'investor', 'franchise/investor_home.html'),
        ]
        for queryset, field, utype, template in candidates:
            for account in queryset:
                if verify_password(account, field, pswd):
                    request.session.cycle_key()
                    request.session['id'] = account.id
                    request.session['utype'] = utype
                    return render(request, template)

        txt = """<script>alert("Invalid user Credentials....");window.location='/';</script>"""
        return HttpResponse(txt)
    else:
        return render(request, "login.html")




def logout(request):
    # FIX: the old code called logout(request) inside itself, which recursed
    # forever (RecursionError) whenever a logged-in person clicked Log Out.
    request.session.flush()
    return render(request,'index.html')


# ..........user.......

     
def user_home(request):
    return render(request,'user/user_home.html')



def user_register(request):
    error_message = None
    registration_success = False

    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        pswd = request.POST.get('pswd')
        adrs = request.POST.get('adrs')
        phn = request.POST.get('phn')
        plc = request.POST.get('plc')
        gender = request.POST.get('gender')
        dob = request.POST.get('dob')
        location = request.POST.get('location')
        model = request.POST.get('model')

        if _email_taken(email):
            error_message = "Email already exists. Please use a different email."
        else:
            tbl_register(name=name, email=email, pswd=hash_password(pswd), adrs=adrs, phn=phn, dob=dob, gender=gender, plc=plc, utype="user", location=location,v_model=model).save()
            registration_success = True

    return render(request, 'user_register.html', {'error_message': error_message, 'registration_success': registration_success})

def user_profile(request):
    id=request.session['id']
    data=tbl_register.objects.all().filter(id=id)
    return render(request,'user/user_profile.html',{'data':data})





def user_edit_profile(request):
    id=request.session['id']
    if request.method=='POST':
        name=request.POST.get('name')
        email=request.POST.get('email')
        pswd=request.POST.get('pswd')
        adrs=request.POST.get('adrs')
        phn=request.POST.get('phn')
        plc=request.POST.get('plc')
        gender=request.POST.get('gender')
        dob=request.POST.get('dob')
        location=request.POST.get('location')
        model=request.POST.get('model')
        current = tbl_register.objects.get(id=id)
        pswd = password_for_update(pswd, current.pswd)
        tbl_register.objects.all().filter(id=id).update(name=name,email=email,pswd=pswd,adrs=adrs,phn=phn,dob=dob,gender=gender,plc=plc,location=location,v_model=model)
        return HttpResponseRedirect('/user_profile/')
    else:
        data=mask_passwords(list(tbl_register.objects.all().filter(id=id)))
        return render(request,'user/user_edit_profile.html',{'data':data})



def user_view_services(request):
    id=request.session['id']
    if request.method=='POST':
        location=request.POST.get('location')
        tbl_register.objects.all().filter(id=id).update(location=location)
        return HttpResponseRedirect('/user_view_services/')
    myid = request.session.get('id')
    data = []
    user = tbl_register.objects.get(id=myid)
    lat_str, lon_str = user.location.split(',')
    user_lat = float(lat_str)
    user_lon = float(lon_str)
        
    user_lat = radians(user_lat)
    user_lon = radians(user_lon)

    for service in tbl_service.objects.all().filter(status="approved"):
        service_coordinates = service.location.split(',')
       
        if len(service_coordinates) != 2:
            continue

        try:
            service_lat = float(service_coordinates[0])
            service_lon = float(service_coordinates[1])
        except ValueError:
            continue

        service_lat = radians(service_lat)
        service_lon = radians(service_lon)

        dlon = service_lon - user_lon
        dlat = service_lat - user_lat
        a = sin(dlat/2)**2 + cos(user_lat) * cos(service_lat) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        distance = round(6371 * c, 2)
        formatted_distance = "{:.1f} km".format(distance)

        data.append({
        "id": service.id,
        "image": service.image.url, 
        "name": service.name, 
        "email": service.email, 
        "phn": service.phn, 
        "plc": service.plc,
        "adrs": service.adrs, 
        "distance_km": formatted_distance,
    })
        for service in tbl_service.objects.all().filter(status="approved"):
            print('Image URL:', service.image.url)
    data.sort(key=lambda x: x["distance_km"], reverse=False)
    print('.....',data)
    return render(request, 'user/user_view_services.html', {'data': data})



def _parse_latlon(value):
    """'lat, lon' -> (lat, lon) floats, or None if the text is not valid."""
    try:
        lat_str, lon_str = str(value).split(',')
        return float(lat_str), float(lon_str)
    except (ValueError, AttributeError):
        return None


def user_view_stations(request):
    id=request.session['id']
    if request.method=='POST':
        location=request.POST.get('location')
        tbl_register.objects.all().filter(id=id).update(location=location)
        return HttpResponseRedirect('/user_view_stations/')

    user = tbl_register.objects.get(id=id)
    user_point = _parse_latlon(user.location)

    data = []
    for station in tbl_station.objects.all().filter(status="approved"):
        station_point = _parse_latlon(station.location)
        if station_point and user_point:
            distance = haversine_distance(user_point[0], user_point[1], station_point[0], station_point[1])
            formatted_distance = "{:.1f} km".format(distance)
        else:
            # FIX: a missing/invalid location used to crash the whole page.
            distance = float('inf')
            formatted_distance = "N/A"

        data.append({
            "id": station.id,
            "image": station.image,
            "name": station.name,
            "email": station.email,
            "phn": station.phn,
            "plc": station.plc,
            "adrs": station.adrs,
            "distance_km": formatted_distance,
            "_distance": distance,
        })

    # FIX: the list was sorted by the distance *text* ("10.0 km" came before
    # "2.0 km"). It is now sorted by the real number.
    data.sort(key=lambda x: x["_distance"])
    return render(request, 'user/user_view_stations.html', {'data': data})

from datetime import datetime


from datetime import datetime
from django.utils import timezone

from django.shortcuts import render
from django.http import JsonResponse

from .models import BookingIDReference  # Import the BookingIDReference model

from django.db import transaction
from uuid import uuid4
def user_book_station(request, station_id):
    if request.method == 'POST':
        try:
            user_id = request.session.get('id')
            selected_date = request.POST.get('date')
            selected_chargertype_id = request.POST.get('chargertype')
            selected_timeslot_ids = request.POST.get('timeslot_ids')  # Get the selected timeslot IDs
            vehicle_model = request.POST.get('vehicle_model')
            # Convert timeslot IDs from string to list
            selected_timeslot_ids = [int(id) for id in selected_timeslot_ids.split(',')]

            selected_date = datetime.strptime(selected_date, "%Y-%m-%d").date()
            selected_chargertype = get_object_or_404(tbl_station_chargertypes, id=selected_chargertype_id)
            
            # Check if any timeslots are selected
            if not selected_timeslot_ids:
                return JsonResponse({'error': 'No timeslots selected'}, status=400)
            
            # FIX: slots are now locked inside a transaction and must belong to
            # this station, charger type and date. Before, two people could
            # book the same slot at the same moment, or post slot IDs from a
            # different station.
            with transaction.atomic():
                selected_timeslots = list(tbl_station_timeslot.objects.select_for_update().filter(
                    id__in=selected_timeslot_ids, status="unbooked", station_id=station_id,
                    chargertype_id=selected_chargertype.id, date=selected_date,
                ))
                if len(selected_timeslots) != len(set(selected_timeslot_ids)):
                    return JsonResponse({'error': 'Invalid or booked timeslots selected'}, status=400)
                for timeslot in selected_timeslots:
                    timeslot.status = 'booked'
                    timeslot.save()

                # Calculate the price per session based on the selected charger type
                price_per_session = selected_chargertype.price  # Assuming the price is stored in the 'price' field of the charger type model
            
                # Create bookings for the selected timeslots
                booking_ids = []  # List to store the IDs of created bookings
                booking_id = uuid4().hex
                for timeslot in selected_timeslots:
                    booking = tbl_station_booking(
                        user_id=user_id,
                        station_id=station_id,
                        date=selected_date,
                        chargertype=selected_chargertype.chargertype,
                        price=price_per_session,  # Use the calculated price per session
                        vehicle_model=vehicle_model,
                        timeslot=timeslot,
                        booking_id=booking_id,
                        status="paid"
                        # Add other fields as needed
                    )
                    booking.save()

                    # Create a new BookingIDReference instance for each booking and save it
                    booking_ref = BookingIDReference.objects.create(
                        booking=booking,
                        user_id=tbl_register.objects.get(id=user_id),  # Fetch the tbl_register instance using user_id
                        price=price_per_session,  # Save the price per session
                    )
                    booking_ids.append(booking_ref.id)  # Append the ID to the list

                    # Update MonthlyBooking table
                    update_monthly_booking(booking)

            # Success flag indicating successful booking
            booking_success = True

            # Calculate the total price
            total_price = len(selected_timeslots) * price_per_session

            # Pass the total price and booking IDs to the booking page
            chargertypes = tbl_station_chargertypes.objects.filter(station_id=station_id)
            station_name = tbl_station.objects.get(id=station_id).name
            context = {
            'station_name': station_name,
            'selected_timeslots': selected_timeslots,
            'total_price': total_price,
            'booking_date': selected_date,
            'booking_id': booking_id,
            'booking_success': booking_success,  # Include booking success flag in context
            }

            return render(request, 'user/user_book_station_more.html', context)
     
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    # Render the booking page for GET requests
    chargertypes = tbl_station_chargertypes.objects.filter(station_id=station_id)
    context = {
        'chargertypes': chargertypes,
    }
    return render(request, 'user/user_book_station.html', context)



def user_station_payment(request, booking_id):
    if request.method == 'POST':
        user_id = request.session.get('id')

        if not booking_id:
            error_message = "Booking ID is missing"
            return render(request, 'user/user_booking_summary.html', {'error': error_message})

        amount = request.POST.get("subtotal")
        current_date = date.today()
        now = datetime.now()
        current_time = now.strftime("%H:%M:%S")

        user = get_object_or_404(tbl_register, id=user_id)

        # # Create the order using the provided booking ID
        # tbl_station_order.objects.create(
        #     user_id=user,
        #     booking_id=booking_id,
        #     date=current_date,
        #     time=current_time,
        #     total=amount,
        #     payment_status='pending'
        # )

        # Redirect to the payment page with the booking ID included in the URL
        return render(request, 'user/payment_success.html')

    else:
        return render(request, 'user/user_payment_station.html')



def user_cancel_station_bookings(request, booking_id):
    # FIX: bookings are created with status "paid", but only "pending" ones
    # could be cancelled, so the Cancel button never worked. A user can also
    # only cancel their own booking now.
    booking = get_object_or_404(tbl_station_booking, id=booking_id, user_id=request.session.get('id'))

    if booking.status in ('pending', 'paid'):
        # Update the status of the booked timeslot to "unbooked"
        timeslot = booking.timeslot
        timeslot.status = 'unbooked'
        timeslot.save()
        # Delete the booking
        booking.delete()
        # Create a cancellation notification for the station
        user_name = booking.user.name  # Replace 'user' with the actual field name in your model
        timeslot_name = booking.timeslot.timeslot
        booking_date = booking.date.strftime("%Y-%m-%d")  # Format the date as needed

        # Create the notification message
        message = f'{user_name} has canceled the booking for the timeslot "{timeslot_name}" on {booking_date}.'
        notification = tbl_notifications.objects.create(user_id=booking.station_id, message=message,utype="station")

        # Update MonthlyBooking table by decreasing the total_bookings count
        update_monthly_booking(booking, decrement=True)

        # Set a success message
        messages.success(request, 'Booking canceled successfully!')
    else:
        # Set an error message
        messages.error(request, 'Cannot cancel booking. Please contact the station.')

    return HttpResponseRedirect(reverse('user_view_station_bookings'))  # Redirect to the user's booking list or any other page

def user_cancel_service_bookings(request, booking_id):
    booking = get_object_or_404(tbl_service_booking, id=booking_id, user_id=request.session.get('id'))
    # Check if the booking is cancellable (e.g., status is 'pending')
    if booking.status == 'pending':
        # Delete the booking from the table
        booking.delete()
        # Optionally, you can add a success message
        messages.success(request, 'Booking canceled successfully!')
    else:
        # Optionally, you can add a warning message if the booking is not cancellable
        messages.warning(request, 'Cannot cancel a booking that is not pending')
    # Redirect to the view showing all service bookings
    return HttpResponseRedirect(reverse('user_view_service_bookings'))
    

from datetime import datetime

def update_monthly_booking(booking, decrement=False):
    station = booking.station  # Assuming you have a 'station' field in your booking model
    booking_date = booking.date  # Assuming you have a 'date' field in your booking model

    # Extract month and year from the booking date
    month = booking_date.strftime('%B')  # Full month name
    year = booking_date.year

    # Check if a MonthlyBooking entry exists for the current month and year
    monthly_booking, created = MonthlyBooking.objects.get_or_create(
        station=station,
        month=month,
        year=year,
    )

    # Update the total_bookings count based on the decrement flag
    if decrement:
        monthly_booking.total_bookings = max(0, monthly_booking.total_bookings - 1)
    else:
        monthly_booking.total_bookings += 1

    monthly_booking.save()

def user_book_service(request, service_id):
    user_id = request.session.get('id')
    servicetypes = tbl_servicetypes.objects.filter(service_id=service_id)
    print('servicetypes')
    service = tbl_service.objects.get(id=service_id)
    if request.method == 'POST':
        servicetype_id = request.POST.get('servicetype_id')
        vehicle_type = request.POST.get('vehicle_type')
        time = request.POST.get('time')
        date = request.POST.get('date')
        booking = tbl_service_booking(
            user_id=user_id,
            service_id=service_id,
            servicetype_id=servicetype_id,
            vehicle_type=vehicle_type,
            time=time,
            date=date,
            status='pending',
            service_status='pending'
        )
        booking.save()

        # Send notification to tbl_notifications
        service_id = service.id  # Assuming station is a ForeignKey in tbl_service
        message = f'New service booking at {service.name} on {booking.date} at{booking.time}.'
        tbl_notifications.objects.create(user_id=service_id, message=message,utype="service")

        alert_message = "service booked successfully"

        return render(request, 'user/user_book_service.html',{'servicetypes':servicetypes,'service_id':service_id,'service':service,'alert_message': alert_message} )

    return render(request, 'user/user_book_service.html',{'servicetypes':servicetypes,'service_id':service_id,'service':service} )

# def user_station_payment_details(request, booking_id):
#     booking = get_object_or_404(tbl_station_booking, id=booking_id)

#     context = {
#         'booking': booking,
#     }
#     return render(request, 'user/user_station_payment_details.html', context)


# from django.http import Http404


# def user_station_payment(request, booking_id):
#     if request.method == 'GET':
#         # Assuming you need to pass some context data to the template
#         context = {
#             'order_id': booking_id,  # Use the booking_id as the order_id
#             # Add any other context data you need
#         }
#         return render(request, 'user_station_payment.html', context)

#     elif request.method == 'POST':
#         cardname = request.POST.get('cardname', '')
#         cardnumber = request.POST.get('cardnumber', '')
#         carddate = request.POST.get('carddate', '')
#         cardcvv = request.POST.get('cardcvv', '')
#         order_id = request.POST.get('order_id')
#         print(order_id)

#         try:
#             # Retrieve the corresponding tbl_order instance
#             order_instance = tbl_order.objects.get(id=order_id)
#         except tbl_order.DoesNotExist:
#             raise Http404("Order not found")  # Raise Http404 exception if the order is not found

#         # Assuming you have a UserPayment model to store payment information
#         user_payment = tbl_payment(
#             card_name=cardname,
#             card_number=cardnumber,
#             card_date=carddate,
#             card_cvv=cardcvv,
#             order_id=order_instance.id,  # Use order_instance.id to get the order ID as a number
#         )
#         user_payment.save()

#         # Update the status of the corresponding timeslot to "payed"
#         timeslot_instance = order_instance.timeslot  # Assuming there is a ForeignKey to tbl_timeslot in tbl_order
#         timeslot_instance.status = 'payed'
#         timeslot_instance.save()

#         messages.success(request, 'Payment successful!')
#         return redirect('success_page')  # Redirect to a success page


    
    
    # Redirect to a success page
# def payment_details(request, booking_id):
#     booking = get_object_or_404(tbl_booking, id=booking_id)

#     if request.method == 'POST':
#         booking.status = 'booked'
#         booking.save()
#         # Redirect to a success page
#         return HttpResponseRedirect(reverse('payment_success'))
#     context = {
#         'booking': booking,
#     }
#     return render(request, 'user/user_station_payment.html', context)



def get_available_timeslots(request):
    if request.method == 'GET':
        chargertype_id = request.GET.get('chargertype_id')
        date = request.GET.get('date')

        timeslots = tbl_station_timeslot.objects.filter(
            chargertype_id=chargertype_id,
            date=date,
            status="unbooked"
        ).values('id', 'timeslot__timeslot')

        return JsonResponse(list(timeslots), safe=False)


def user_view_service_bookings(request):
    user_id = request.session.get('id')
    print(user_id)
    user = tbl_register.objects.get(id=user_id)
    # Assuming tbl_booking has a foreign key to tbl_register named 'user'
    bookings = tbl_service_booking.objects.filter(user=user)
    return render(request, 'user/user_view_service_bookings.html', {'user': user, 'service_bookings': bookings})



def user_view_category(request):
    categories = tbl_category.objects.all()
    return render(request, 'user/user_view_category.html', {'categories': categories})

from django.db.models import Q

def user_view_products(request, category_id):
    category = get_object_or_404(tbl_category, pk=category_id)

    search_query = request.GET.get('q', '')
    products = tbl_product.objects.filter(category=category)
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(brand__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    return render(request, 'user/user_view_products.html', {'products': products, 'category': category, 'search_query': search_query})


def user_view_product_details(request,product_id):
    data=tbl_product.objects.all().filter(id=product_id)
    print('data',data)
    return render(request,'user/user_view_product_details.html',{'data':data})

from datetime import date
from django.utils import timezone

from django.utils import timezone

from django.utils import timezone

def add_to_cart(request, product_id):
    myid = request.session['id']
    pid = tbl_product.objects.get(id=product_id)
    uid = tbl_register.objects.get(id=myid)
    try:
        number = int(request.GET.get('number', 1))
    except ValueError:
        number = 0
    if number < 1:
        return render(request, 'user/user_view_product_details.html',
                      {'data': tbl_product.objects.filter(id=product_id), 'error': 'Please enter a valid quantity'})

    current_date = date.today()

    # Check if the requested quantity is available
    if int(pid.stock) < number:
        error_message = "Requested Quantity is Not Available"
        # FIX: the product was missing from the page, so it rendered empty.
        return render(request, 'user/user_view_product_details.html',
                      {'data': tbl_product.objects.filter(id=product_id), 'error': error_message})

    # Check if the product is already in the user's cart
    existing_cart_entry = tbl_cart.objects.filter(user_id=uid.id, product_id=product_id, status='pending').first()

    if existing_cart_entry:
        # If the product is already in the cart, update the quantity
        existing_cart_entry.quantity = int(existing_cart_entry.quantity) + number
        existing_cart_entry.total_price = float(existing_cart_entry.total_price) + float(pid.price) * number
        existing_cart_entry.save()
    else:
        # If the product is not in the cart, create a new cart entry
        total = float(pid.price) * number
        new_cart_entry = tbl_cart(
            quantity=number,
            user_id=uid.id,
            status='pending',
            date=current_date,
            product_id=product_id,
            total_price=total
        )
        new_cart_entry.save()
        print(f"New cart entry created: {pid.service.name}")

    # Update the stock quantity in the tbl_product
    new_qty = pid.stock - number
    print(f"New Quantity: {new_qty}")  # Add this line to check the new quantity
    tbl_product.objects.filter(id=pid.id).update(stock=new_qty)

    # If the stock quantity becomes zero or less, send a notification to the corresponding service centers
    if new_qty <= 0:

            # Create a notification entry for each service center
            notification = tbl_notifications(
                user_id=pid.service.id,
                message=f"Please restock {pid.name}.",
                created_at=timezone.now(),
                utype='service'
            )
            notification.save()
            print(f"Notification sent: {notification.message}")  # Add this line to check if the notification is sent

    # Check if the cart entry has been marked as completed (paid) and remove it
    if existing_cart_entry and existing_cart_entry.status == 'paid':
        # Capture the quantity before deleting
        deleted_quantity = existing_cart_entry.quantity
        existing_cart_entry.delete()
        
        # Increase the stock by the deleted quantity
        pid.stock += deleted_quantity
        pid.save()

    return HttpResponseRedirect('/user_cartpage/')

    
def user_cartpage(request):
    myid = request.session.get('id')
    cart_entries = tbl_cart.objects.filter(user_id=myid, status='pending')
    sum1 = 0
    product_instance = None  # Initialize product_instance to None before the loop
    for entry in cart_entries:
        a = entry.total_price
        sum1 += float(a)
        # Accessing tbl_product instance associated with the cart entry
        product_instance = entry.product

    # Check if the cart is empty
    is_cart_empty = not cart_entries

    return render(request, 'user/user_cartpage.html', {'var': cart_entries, 'sum': sum1, 'product': product_instance, 'is_cart_empty': is_cart_empty})


def user_orders(request):
    user_id = request.session.get('id')
    print(user_id)
    data = tbl_order.objects.filter(user_id=user_id, payment_status='paid').select_related('product_id', 'cart_id')
    print(data)
    return render(request, 'user/user_orders.html', {'data': data})

from django.shortcuts import get_object_or_404

def delete_cart(request):
    cart_id = request.GET.get('id')
    cart_entry = get_object_or_404(tbl_cart, id=cart_id, user_id=request.session.get('id'), status='pending')
    deleted_quantity = int(cart_entry.quantity)
    product = cart_entry.product
    cart_entry.delete()
    if product:
        product.stock += deleted_quantity
        product.save()
    return HttpResponseRedirect('/user_cartpage/')

from datetime import datetime
import uuid


def cart_product_payment(request):
    if request.method == 'POST':
        user_id = request.session.get('id')
        product_ids = request.POST.getlist('product_id')
        cart_id = request.POST.get('cart_id')

        if not product_ids or not cart_id:
            error_message = "Your Cart Is Empty"
            return render(request, 'user/user_cartpage.html', {'error': error_message})

        amount = request.POST["subtotal"]
        current_date = date.today()
        now = datetime.now()
        current_time = now.strftime("%H:%M:%S")

        user = get_object_or_404(tbl_register, id=user_id)
        cart = get_object_or_404(tbl_cart, id=cart_id)

        order_id = str(uuid.uuid4().int)[:10]

        # Create the order and update the status of cart items corresponding to the selected products
        for product_id in product_ids:
            product = get_object_or_404(tbl_product, id=product_id)

            order = tbl_order.objects.create(
                cart_id=cart,
                user_id=user,
                product_id=product,
                date=current_date,
                time=current_time,
                total=amount,
                payment_status='paid',
                order_id=order_id
            )

            # Update the status of the corresponding cart item
            tbl_cart.objects.filter(user=user, product=product).update(status='paid')

        return render(request, 'user/user_payment.html', {"order_id": order_id})
    else:
        return render(request, 'user/user_payment.html')


def user_payment(request):
    if request.method == 'POST':
        user_id = request.session.get('id')
        order_ids = request.POST.getlist('order_id')
        cardname = request.POST['cardname']
        cardnumber = request.POST['cardnumber']
        carddate = request.POST['carddate']
        cardcvv = request.POST['cardcvv']

        user = get_object_or_404(tbl_register, id=user_id)

        for order_id in order_ids:
            orders = tbl_order.objects.filter(order_id=order_id)

            for order in orders:
                # FIX: the full card number and CVV were saved in the database.
                # Storing a CVV is never allowed (PCI-DSS); only the last 4
                # digits of the card are kept now.
                tbl_payment.objects.create(
                    order_id=order,
                    user_id=user,
                    card_cvv='',
                    card_date=carddate,
                    card_number=mask_card_number(cardnumber),
                    card_name=cardname,
                    pay_status='paid',
                )
                # Update the status of cart and payment status of order
                tbl_cart.objects.filter(user_id=user, id=order.cart_id.id).update(status='paid')
                tbl_order.objects.filter(user_id=user, id=order.id).update(payment_status='paid')
        return render(request, 'user/payment_success.html')
    else:
        order_ids = request.POST.getlist('order_id')
        orders = tbl_order.objects.filter(order_id__in=order_ids)
        return render(request, 'user/user_payment.html', {'orders': orders})

def get_or_create_cart(request):
    user_id = request.session.get('id')
    cart, created = tbl_cart.objects.get_or_create(user_id=user_id)
    if created:
        # If a new cart is created, store the user_id in the session
        request.session['id'] = cart.user_id
    return cart

# def add_to_cart(request):
#     myid = request.session['id']
#     ii = request.GET['id']
#     pid = tbl_service.objects.get(id=ii)
#     uid = tbl_register.objects.get(id=myid)
#     number = request.GET['number']
#     date = datetime.date.today()
#     aq = int(pid.quantity)
#     qu = int(number)
#     if(aq < qu):
#          error_message = "Requested Quantity is Not Available"
#          print('....',error_message)
#          return render(request, 'user/user_view_product_details.html', {'error': error_message})
#     else:
#         proprice = (pid.amnt)
#         total = int(proprice)*int(number)
#         tb_cart(qnty=number, user_id=uid, status='pending',date=date, product_id=pid, total_price=total).save()
#         new_qty = int(pid.qnty)-int(number)
#         tbl_shopdetails.objects.all().filter(id=(pid.id)).update(qnty=new_qty)
#         shid = (pid.shop_id.id)
#         return HttpResponseRedirect('/user_cartpage/')
# def _cart_id(request):
#     user_id = request.session.get('user_id')
#     if not user_id:
#         return None

#     try:
#         cart = Cart.objects.get(user_id=user_id)
#     except Cart.DoesNotExist:
#         return None  # Return None if the cart does not exist for the user

#     return cart.id

# def add_to_cart(request, product_id):
#     user_id = request.session.get('user_id')

#     if not user_id:
#         # Handle the case where the user is not logged in
#         messages.warning(request, 'Unable to add to cart. Please log in or create an account.')
#         return redirect('login')  # Redirect to login or another page

#     cart_id = _cart_id(request)
    
#     if cart_id is None:
#         # Handle the case where the cart is not available (user logged in but no cart)
#         messages.warning(request, 'Unable to add to cart. Please try again later.')
#         return redirect('home')  # Redirect to another page

#     cart = Cart.objects.get(id=cart_id)

#     product = get_object_or_404(tbl_product, id=product_id)

#     # Handle quantity directly from the request
#     quantity = int(request.POST.get('quantity', 1))

#     try:
#         cart_item = CartItem.objects.get(product=product, cart=cart)
#         if cart_item.quantity < cart_item.product.stock:
#             cart_item.quantity += quantity
#             cart_item.save()
#             messages.success(request, f'{product.name} quantity updated in the cart.')
#         else:
#             messages.warning(request, f'Cannot add more {product.name} to the cart. Stock limit reached.')
#     except CartItem.DoesNotExist:
#         cart_item = CartItem.objects.create(
#             product=product,
#             quantity=quantity,
#             cart=cart
#         )
#         cart_item.save()
#         messages.success(request, f'{product.name} added to the cart.')

#     return redirect('cart:cart_detail')  # Replace 'cart:cart_detail' with your actual URL name for the cart page



def user_view_products_more(request, product_id):
    product = get_object_or_404(tbl_product, id=product_id)
    return render(request, 'user/user_view_products_more.html', {'product': product})

def user_view_notifications(request):
    # Retrieve station notifications, assuming you have a model named tbl_station_notifications
    notifications = tbl_notifications.objects.filter(user_id=request.session.get('id'),utype="user").order_by('-created_at')
    # Pass the notifications to the template
    context = {'notifications': notifications}
    # Render the template
    return render(request, 'user/user_view_notifications.html', context)

def user_add_ratings(request):
    if request.method == 'POST':
        feedback_text = request.POST.get('feedback')
        rating_value = request.POST.get('ratings')
        user_id = request.session.get('id')

        try:
            user = tbl_register.objects.get(id=user_id)

            # Create a new feedback rating instance
            feedback_rating = tbl_feedback_rating(
                feedback=feedback_text,
                ratings=rating_value,
                user=user.email,
                utype='user',
                date=timezone.now().strftime("%Y-%m-%d"),
            )
            print(f'Feedback: {feedback_text}, Ratings: {rating_value}, User ID: {user.id}, Date: {timezone.now().strftime("%Y-%m-%d")}')
            feedback_rating.save()

            messages.success(request, 'Feedback and rating added successfully!')
            return redirect('user_home')  # Redirect to the user dashboard or any other page

        except tbl_register.DoesNotExist:
            messages.error(request, 'User not found.')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')

    return render(request, 'user/user_add_ratings.html')

# def user_view_products(request, category_id):
#     category = get_object_or_404(tbl_category, pk=category_id)
#     products = tbl_product.objects.filter(category=category)
#     # Search query
#     search_query = request.GET.get('search', '')
#     if search_query:
#         products = tbl_products.objects.filter(category_id=id,brand__icontains=search_query)| products.filter(category_id=id,model__icontains=search_query)| products.filter(category_id=id, color__icontains=search_query)
#     # Pagination
#     page = request.GET.get('page', 1)
#     paginator = Paginator(products, 4)  # Show 6 products per page
#     try:
#         products = paginator.page(page)
#     except PageNotAnInteger:
#         products = paginator.page(1)
#     except EmptyPage:
#         products = paginator.page(paginator.num_pages)

#     return render(request, 'user/all_view_products.html', {'products': products, 'category': category, 'search_query': search_query})

# ..................................station........................................................#




def station_home(request):
    return render(request,'station/station_home.html')




def station_register(request):
    error_message = None
    registration_success = False
    # f_id = request.session.get('id')
    if request.method == 'POST':
        email = request.POST.get('email')
        phn = request.POST.get('phn')
        name = request.POST.get('name')
        pswd = request.POST.get('pswd')
        adrs = request.POST.get('adrs')
        image1 = request.FILES.get('image')
        plc = request.POST.get('plc')
        location = request.POST.get('location')

        if _email_taken(email):
            error_message = "Email already exists. Please use a different email."
        else:
            tbl_station(email=email, phn=phn, name=name, pswd=hash_password(pswd), adrs=adrs, plc=plc, image=image1, status='pending', location=location).save()
            registration_success = True

    return render(request, 'station_register.html', {'error_message': error_message, 'registration_success': registration_success})

def station_register1(request):
    error_message = None
    registration_success = False
    f_id = request.session.get('id')
    if request.method == 'POST':
        email = request.POST.get('email')
        phn = request.POST.get('phn')
        name = request.POST.get('name')
        pswd = request.POST.get('pswd')
        adrs = request.POST.get('adrs')
        image1 = request.FILES.get('image')
        plc = request.POST.get('plc')
        location = request.POST.get('location')

        if _email_taken(email):
            error_message = "Email already exists. Please use a different email."
        else:
            tbl_station(email=email, phn=phn, name=name, pswd=hash_password(pswd), adrs=adrs, plc=plc, image=image1, status='pending', location=location,franchise_id=f_id).save()
            registration_success = True

    return render(request, 'franchise/add_station.html', {'error_message': error_message, 'registration_success': registration_success})



def station_profile(request):
    id = request.session['id']
    
    # Fetch station data
    station_data = tbl_station.objects.filter(id=id).first()
    
    # Fetch profit data associated with the station
    profit_data = None
    if station_data:
        profit_data = Profit.objects.filter(station_id=id).first()
    
    return render(request, 'station/station_profile.html', {'data': station_data, 'profit_data': profit_data})




def station_edit_profile(request):
    id = request.session['id']
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        pswd = request.POST.get('pswd')
        adrs = request.POST.get('adrs')
        phn = request.POST.get('phn')
        plc = request.POST.get('plc')
        profit = request.POST.get('profit')
        
        # Update station details
        current = tbl_station.objects.get(id=id)
        pswd = password_for_update(pswd, current.pswd)
        tbl_station.objects.filter(id=id).update(name=name, email=email, pswd=pswd, adrs=adrs, phn=phn, plc=plc)
        
        # Create or update Profit object (FIX: an empty field used to crash the save)
        if profit not in (None, ''):
            Profit.objects.update_or_create(station_id=id, defaults={'profit_percentage': profit})
        
        return HttpResponseRedirect('/station_profile/')
    else:
        data=mask_passwords(list(tbl_station.objects.all().filter(id=id)))
        return render(request,'station/station_edit_profile.html',{'data':data})



from django.core.exceptions import ObjectDoesNotExist

def station_add_chargertypes(request):
    station_id = request.session.get('id')
    alert_message = None

    if request.method == 'POST':
        chargertype = request.POST.get('chargertype')
        price = request.POST.get('price')

        try:
            existing_chargertype = tbl_station_chargertypes.objects.get(station_id=station_id, chargertype=chargertype)
            alert_message = f'Charger type "{chargertype}" already exists!'
        except ObjectDoesNotExist:
            tbl_station_chargertypes.objects.create(station_id=station_id, chargertype=chargertype, price=price)
            alert_message = f'Charger type "{chargertype}" added successfully!'

    station = tbl_station.objects.get(id=station_id)
    return render(request, 'station/station_add_chargertypes.html', {'station': station, 'alert_message': alert_message})




def station_view_chargertypes(request):
    station_id = request.session.get('id')
    station = get_object_or_404(tbl_station, id=station_id)
    chargertypes = tbl_station_chargertypes.objects.filter(station=station)
    context = {
        'station': station,
        'chargertypes': chargertypes,
    }
    return render(request, 'station/station_view_chargertypes.html', context)

def station_edit_chargertype(request, chargertype_id):
    chargertype_instance = get_object_or_404(tbl_station_chargertypes, id=chargertype_id, station_id=request.session.get('id'))
    if request.method == 'POST':
        new_chargertype = request.POST.get('chargertype')
        price = request.POST.get('price')
        # Update the charger type with new values
        chargertype_instance.chargertype = new_chargertype
        chargertype_instance.price = price
        chargertype_instance.save()
        # Print statements for debugging
        print(f"Charger type updated: {chargertype_instance.chargertype}")
        print(f"New price: {chargertype_instance.price}")
        # Pass success message to the template
        success_message = "Charger type updated successfully."
        return render(request, 'station/station_edit_chargertype.html', {'chargertype': chargertype_instance, 'success_message': success_message})
    return render(request, 'station/station_edit_chargertype.html', {'chargertype': chargertype_instance})

def station_delete_chargertype(request, chargertype_id):
    chargertype = get_object_or_404(tbl_station_chargertypes, id=chargertype_id, station_id=request.session.get('id'))
    if request.method == 'POST':
        chargertype.delete()
        return redirect('station_view_chargetypes')  # Replace 'station_list_url' with the actual name or path of your station list view
    return redirect('station_view_chargetypes')


def station_add_timeslots(request):
    station_id = request.session.get('id')
    station = tbl_station.objects.get(id=station_id)
    chargertypes = tbl_station_chargertypes.objects.filter(station_id=station_id)
    timeslots = tbl_timeslot.objects.all()

    if request.method == 'POST':
        try:
            date = request.POST['date']
            chargertype_id = request.POST['chargertype']
            selected_timeslots_ids = request.POST.getlist('timeslots')

            chargertype = tbl_station_chargertypes.objects.get(id=chargertype_id, station_id=station_id)
            selected_timeslots = tbl_timeslot.objects.filter(pk__in=selected_timeslots_ids)

            # Loop through each selected timeslot
            for timeslot in selected_timeslots:
                # Check if a record already exists for the combination of station, chargertype, date, and timeslot
                existing_record = tbl_station_timeslot.objects.filter(
                    station=station,
                    chargertype=chargertype,
                    date=date,
                    timeslot=timeslot
                ).first()

                if existing_record:
                    # FIX: re-adding a slot used to reset an already BOOKED slot
                    # to "unbooked", so it could be double-booked. Booked slots
                    # are now left alone.
                    pass
                else:
                    # Add new record
                    new_record = tbl_station_timeslot.objects.create(
                        station=station,
                        chargertype=chargertype,
                        date=date,
                        timeslot=timeslot,
                        status="unbooked"  # Set the initial status as needed
                    )
                    print(f"Added new record: {new_record}")

            messages.success(request, 'Timeslots added/updated successfully!')
            return redirect('/station_add_timeslots')  # Redirect to the same page

        except Exception as e:
            print(f"An error occurred: {e}")
            messages.error(request, 'An error occurred. Please try again.')

    return render(request, 'station/station_add_timeslots.html', {'station': station, 'chargertypes': chargertypes, 'timeslots': timeslots})

def station_view_investors(request):
    investors = tbl_investor.objects.filter(status='approved')
    return render(request, 'station/station_view_investors.html', {'investors': investors})

def station_view_investments(request):
    # Filter investments based on payment status
    # FIX: showed every station's investments; now only this station's.
    investments = Investment.objects.filter(pay_status='paid', station_id=request.session.get('id'))
    return render(request, 'station/station_view_investments.html', {'investments': investments})


def station_view_notifications(request):
    # Retrieve station notifications, assuming you have a model named tbl_station_notifications
    notifications = tbl_notifications.objects.filter(user_id=request.session.get('id'),utype="station").order_by('-created_at')
    # Pass the notifications to the template
    context = {'notifications': notifications}
    # Render the template
    return render(request, 'station/station_view_notifications.html', context)

def service_view_notifications(request):
    # Retrieve station notifications, assuming you have a model named tbl_station_notifications
    notifications = tbl_notifications.objects.filter(user_id=request.session.get('id'),utype="service").order_by('-created_at')
    # Pass the notifications to the template
    context = {'notifications': notifications}
    # Render the template
    return render(request, 'service/service_view_notifications.html', context)
    
def add_station_costs(request):
    if request.method == 'POST':
        # Retrieve data from the POST request
        station_id = request.session.get('id')
        year = request.POST.get('year')
        month = request.POST.get('month')
        electricity_cost = request.POST.get('electricity_cost')
        maintenance_cost = request.POST.get('maintenance_cost')
        operational_cost = request.POST.get('operational_cost')
        other_expenses = request.POST.get('other_expenses') or 0

        # Create a StationCost instance and save it to the database
        StationCost.objects.create(
            station_id=station_id,
            year=year,
            month=month,
            electricity_cost=electricity_cost,
            maintenance_cost=maintenance_cost,
            operational_cost=operational_cost,
            other_expenses=other_expenses,
        )

        return redirect('add_station_costs')  # Redirect to the page where you display all station costs
    station_id = request.session.get('id')
    return render(request, 'station/add_station_costs.html',{'station':station_id})

def view_station_costs(request, station_id):
    # Retrieve the station information
    station = get_object_or_404(tbl_station, id=station_id)

    # Query the StationCost model for all costs related to the station
    station_costs = StationCost.objects.filter(station=station).order_by('-year', '-month')

    context = {
        'station': station,
        'station_costs': station_costs,
    }

    return render(request, 'station/view_station_costs.html', context)
def station_view_station_details(request):
    # Retrieve the station information
    station_id = request.session.get('id')
    station = get_object_or_404(tbl_station, id=station_id)

    # Query the MonthlyBooking model for all month-wise bookings, ordered by year and month
    monthly_bookings = MonthlyBooking.objects.filter(station=station).order_by('year', 'month')

    data = []
    yearly_totals = {}  # Dictionary to store yearly totals

    for entry in monthly_bookings:
        data.append({
            'month': entry.month,
            'year': entry.year,
            'total_bookings': entry.total_bookings,
        })

        # Calculate yearly totals
        yearly_totals[entry.year] = yearly_totals.get(entry.year, 0) + entry.total_bookings

    context = {
        'station': station,
        'monthly_bookings': data,
        'yearly_totals': yearly_totals,
    }

    return render(request, 'station/station_view_profit_sales.html', context)

from django.shortcuts import get_object_or_404

def station_view_timeslots(request):
    station_id = request.session.get('id')

    # Get distinct charger types for the station
    chargertypes = tbl_station_chargertypes.objects.filter(station_id=station_id)

    if request.method == 'POST':
        # Assuming you have a form with fields for date and charger type
        selected_date = request.POST.get('date')
        selected_chargertype_id = request.POST.get('chargertype')

        # Convert the selected date string to a datetime object
        selected_date = datetime.strptime(selected_date, "%Y-%m-%d").date()

        # Fetch the selected charger type
        selected_chargertype = get_object_or_404(tbl_station_chargertypes, id=selected_chargertype_id)

        # Filter timeslots based on the selected date and charger type
        station_timeslots = tbl_station_timeslot.objects.filter(
            station_id=station_id,
            date=selected_date,
            chargertype_id=selected_chargertype_id
        )

        context = {
            'station_timeslots': station_timeslots,
            'chargertypes': chargertypes,
            'selected_date': selected_date,
            'selected_chargertype': selected_chargertype,
        }

        return render(request, 'station/station_view_timeslots.html', context)

    context = {
        'chargertypes': chargertypes,
    }

    return render(request, 'station/station_view_timeslots.html', context)




from django.http import JsonResponse

def get_timeslots(request):
    if request.method == 'GET':
        chargertype_id = request.GET.get('chargertype_id')
        date = request.GET.get('date')

        # Filter timeslots based on charger type and date
        timeslots = tbl_station_timeslot.objects.filter(
            chargertype_id=chargertype_id,
            date=date,
            station_id=request.session.get('id'),
        ).values_list('timeslot__timeslot', flat=True)
        return JsonResponse(list(timeslots), safe=False)

# def delete_timeslots(request):
#     chargertype_id = request.POST.get('chargertype_id')
#     date = request.POST.get('date')

#     try:
#         # Delete timeslots based on charger type and date
#         StationTimeSlot.objects.filter(
#             chargertype_id=chargertype_id,
#             date=date
#         ).delete()

#         return HttpResponse(status=200)

#     except Exception as e:
#         return HttpResponse(status=500)


from collections import defaultdict
from operator import itemgetter

def station_view_pending_bookings(request):
    station_id = request.session.get('id')
    station = tbl_station.objects.get(id=station_id)
    
    # Retrieve bookings for the user
    bookings = tbl_station_booking.objects.filter(station_id=station_id, status='paid')
    
    # Create a dictionary to store grouped bookings by booking ID
    grouped_bookings = {}
    
    # Group bookings by booking ID
    for booking in bookings:
        booking_id = booking.booking_id  # Assuming booking_id is the field containing the booking ID
        if booking_id not in grouped_bookings:
            grouped_bookings[booking_id] = []
        grouped_bookings[booking_id].append(booking)
        
    # Sort the grouped bookings by date and time
    sorted_grouped_bookings = {}
    for datetime, bookings in grouped_bookings.items():
        total_price = sum(int(booking.price) for booking in bookings)
        station_name = bookings[0].station.name
        status = bookings[0].status
        date = bookings[0].date
        b_id = bookings[0].id
        
        # Assuming station name is stored in a field named 'name' of the related station object
        sorted_bookings = sorted(bookings, key=lambda x: x.booking_time)
        sorted_grouped_bookings[datetime] = {'bookings': sorted_bookings, 'total_price': total_price, 'station_name': station_name,'status': status,'date': date,'user_names': bookings[0].user.name,'bid':b_id}

    return render(request, 'station/station_view_pending_bookings.html', {'station': station, 'grouped_bookings': sorted_grouped_bookings})






from datetime import datetime

def user_view_station_bookings(request):
    user_id = request.session.get('id')
    user = tbl_register.objects.get(id=user_id)
    
    # Get the date parameter from the request
    date_str = request.GET.get('date')
    
    print("Date String:", date_str)  # Debug print
    
    # Convert the date string to a datetime object
    if date_str:
        try:
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
            print("Converted Date:", date)  # Debug print
        except ValueError:
            # Handle invalid date format
            return HttpResponseBadRequest("Invalid date format")
    else:
        date = None
    
    # Retrieve bookings for the user and filter by date if provided
    bookings = tbl_station_booking.objects.filter(user=user)
    if date:
        bookings = bookings.filter(date=date)
    
    print("Filtered Bookings Count:", bookings.count())  # Debug print
    
    # Create a dictionary to store grouped bookings by booking ID
    grouped_bookings = {}
    
    # Group bookings by booking ID
    for booking in bookings:
        booking_id = booking.booking_id  # Assuming booking_id is the field containing the booking ID
        if booking_id not in grouped_bookings:
            grouped_bookings[booking_id] = []
        grouped_bookings[booking_id].append(booking)
        
    # Sort the grouped bookings by date and time
    sorted_grouped_bookings = {}
    for datetime, bookings in grouped_bookings.items():
        total_price = sum(int(booking.price) for booking in bookings)
        station_name = bookings[0].station.name
        status = bookings[0].status
        chargertype = bookings[0].chargertype
        date = bookings[0].date
        # Assuming station name is stored in a field named 'name' of the related station object
        sorted_bookings = sorted(bookings, key=lambda x: x.booking_time)
        sorted_grouped_bookings[datetime] = {'bookings': sorted_bookings, 'total_price': total_price, 'station_name': station_name,'status': status,'date': date,'chargertype':chargertype}
    return render(request, 'user/user_view_station_bookings.html', {'user': user, 'grouped_bookings': sorted_grouped_bookings})


from django.db.models import Q

def station_approve_bookings(request, booking_id):
    # Get the booking to approve
    booking = get_object_or_404(tbl_station_booking, id=booking_id, station_id=request.session.get('id'))

    # Check if the booking is already approved
    if booking.status == 'approved':
        messages.warning(request, 'Booking has already been approved.')
    else:
        # FIX: grouping used booking_time, which differs by microseconds for
        # every slot, so only one slot of a multi-slot booking was approved.
        # All slots of one booking share the same booking_id.
        group_bookings = list(tbl_station_booking.objects.filter(
            booking_id=booking.booking_id, station_id=booking.station_id
        ))
        tbl_station_booking.objects.filter(id__in=[b.id for b in group_bookings]).update(status='approved')

        # Send notifications to the users in the group
        for group_booking in group_bookings:
            user_id = str(group_booking.user.id)  # Convert user ID to string
            tbl_notifications.objects.create(
                user_id=user_id,
                message=f"Your booking with ID {group_booking.id} for Ev station has been approved!",
                utype="user"
            )

        messages.success(request, f'All bookings in the group have been approved.')

    return HttpResponseRedirect(reverse('station_view_pending_bookings'))


def station_reject_bookings(request, booking_id):
    booking = get_object_or_404(tbl_station_booking, id=booking_id, station_id=request.session.get('id'))

    # FIX: bookings are saved as "paid", so the old 'pending' check meant a
    # station could never reject anything.
    if booking.status in ('pending', 'paid'):
        # Update the status of the booked timeslot to "unbooked"
        timeslot = booking.timeslot
        timeslot.status = 'unbooked'
        timeslot.save()
        # Create a rejection notification for the station
        user_name = booking.user.name  # Replace 'user' with the actual field name in your model
        timeslot_name = booking.timeslot.timeslot
        booking_date = booking.date.strftime("%Y-%m-%d")  # Format the date as needed
        # Create the notification message
        message = f'Sorry, {user_name}! Your booking for the timeslot "{timeslot_name}" on {booking_date} has been rejected.'
        notification = tbl_notifications.objects.create(user_id=booking.user_id, message=message,utype="user")
        # Update MonthlyBooking table by decreasing the total_bookings count
        update_monthly_booking(booking, decrement=True)
        # Delete the booking record
        booking.delete()
    # Redirect to the pending bookings page
    return HttpResponseRedirect(reverse('station_view_pending_bookings'))
def station_complete_bookings(request, booking_id):
    bookings = tbl_station_booking.objects.filter(booking_id=booking_id, station_id=request.session.get('id'))

    bookings.update(status='completed')   # ✅ update all rows

    return HttpResponseRedirect(reverse('station_view_pending_bookings'))


def station_delete_bookings(request, booking_id):
    booking = get_object_or_404(tbl_station_booking, id=booking_id, station_id=request.session.get('id'))

    if booking.status != 'completed':
        # Update the status of the booked timeslot to "unbooked"
        timeslot = booking.timeslot
        timeslot.status = 'unbooked'
        timeslot.save()
        # Create a cancellation notification for the station
        user_name = booking.user.name  # Replace 'user' with the actual field name in your model
        timeslot_name = booking.timeslot.timeslot
        booking_date = booking.date.strftime("%Y-%m-%d")  # Format the date as needed
        # Create the notification message
        message = f'{user_name} has canceled the booking for the timeslot "{timeslot_name}" on {booking_date}.'
        notification = tbl_notifications.objects.create(user_id=booking.station_id, message=message,utype="station")
        # Update MonthlyBooking table by decreasing the total_bookings count
        update_monthly_booking(booking, decrement=True)
        # Delete the booking record
        booking.delete()
    # Redirect to the pending bookings page
    return HttpResponseRedirect(reverse('station_view_approved_bookings'))

def station_view_approved_bookings(request):
    station_id = request.session.get('id')
    station = tbl_station.objects.get(id=station_id)
    
    # Retrieve bookings for the user
    bookings = tbl_station_booking.objects.filter(station_id=station_id, status='completed')
    
    # Create a dictionary to store grouped bookings by booking ID
    grouped_bookings = {}
    
    # Group bookings by booking ID
    for booking in bookings:
        booking_id = booking.booking_id  # Assuming booking_id is the field containing the booking ID
        if booking_id not in grouped_bookings:
            grouped_bookings[booking_id] = []
        grouped_bookings[booking_id].append(booking)
        
    # Sort the grouped bookings by date and time
    sorted_grouped_bookings = {}
    for datetime, bookings in grouped_bookings.items():
        total_price = sum(int(booking.price) for booking in bookings)
        station_name = bookings[0].station.name
        status = bookings[0].status
        date = bookings[0].date
        b_id = bookings[0].id
        
        # Assuming station name is stored in a field named 'name' of the related station object
        sorted_bookings = sorted(bookings, key=lambda x: x.booking_time)
        sorted_grouped_bookings[datetime] = {'bookings': sorted_bookings, 'total_price': total_price, 'station_name': station_name,'status': status,'date': date,'user_names': bookings[0].user.name,'bid':b_id}

    return render(request, 'station/station_view_approved_bookings.html', {'station': station, 'grouped_bookings': sorted_grouped_bookings})

from django.db.models import F, Sum, Count
from django.db.models.functions import ExtractYear, ExtractMonth
from django.shortcuts import render
from .models import tbl_station_timeslot
import calendar

def station_timeslot_statistics(request):
    # Annotate timeslots with their year and month, count booked timeslots, and calculate total amount
    # FIX: these numbers mixed together every station in the system; they are
    # now limited to the logged-in station.
    station_id = request.session.get('id')
    statistics = tbl_station_timeslot.objects.filter(status='booked', station_id=station_id).annotate(
        year=ExtractYear('date'),
        month=ExtractMonth('date')
    ).values(
        'station_id', 'chargertype_id', 'year', 'month', 'chargertype__chargertype'
    ).annotate(
        monthly_count=Count('id'),
        total_amount=Sum(F('chargertype__price'))
    ).order_by('station_id', 'chargertype_id', 'year', 'month')

    # Calculate the overall sum of total_amount
    overall_sum = sum(stat['total_amount'] or 0 for stat in statistics)

    # Add month names to statistics
    for stat in statistics:
        stat['month_name'] = calendar.month_name[stat['month']]

    # Calculate month-wise total sum
    monthwise_sum = tbl_station_timeslot.objects.filter(status='booked', station_id=station_id).annotate(
        year=ExtractYear('date'),
        month=ExtractMonth('date')
    ).values(
        'year', 'month'
    ).annotate(
        month_total=Sum(F('chargertype__price'))
    ).order_by('year', 'month')

    # Add month names to monthwise_sum
    for month_data in monthwise_sum:
        month_data['month_name'] = calendar.month_name[month_data['month']]

    return render(request, 'station/station_timeslot_statistics.html', {
        'statistics': statistics,
        'overall_sum': overall_sum,
        'monthwise_sum': monthwise_sum
    })


     
def service_home(request):
    return render(request,'service/service_home.html')





def service_register(request):
    error_message = None
    registration_success = False

    if request.method == 'POST':
        email = request.POST.get('email')
        phn = request.POST.get('phn')
        name = request.POST.get('name')
        pswd = request.POST.get('pswd')
        adrs = request.POST.get('adrs')
        image1 = request.FILES.get('image')
        plc = request.POST.get('plc')
        location = request.POST.get('location')

        # FIX: only tbl_register was checked, so a service centre could reuse a
        # station's or investor's email and then never be able to log in.
        if _email_taken(email):
            error_message = "Email already exists. Please use a different email."
        else:
            tbl_service(email=email, phn=phn, name=name, pswd=hash_password(pswd), adrs=adrs, plc=plc, image=image1, status='pending', location=location).save()
            registration_success = True

    return render(request, 'service_register.html', {'error_message': error_message, 'registration_success': registration_success})





def service_profile(request):
    id=request.session['id']
    data=tbl_service.objects.all().filter(id=id)
    return render(request,'service/service_profile.html',{'data':data})



def service_edit_profile(request):
    id=request.session['id']
    if request.method=='POST':
        name=request.POST.get('name')
        email=request.POST.get('email')
        pswd=request.POST.get('pswd')
        adrs=request.POST.get('adrs')
        phn=request.POST.get('phn')
        plc=request.POST.get('plc')
        current = tbl_service.objects.get(id=id)
        pswd = password_for_update(pswd, current.pswd)
        tbl_service.objects.all().filter(id=id).update(name=name,email=email,pswd=pswd,adrs=adrs,phn=phn,plc=plc)
        return HttpResponseRedirect('/service_profile/')
    else:
        data=mask_passwords(list(tbl_service.objects.all().filter(id=id)))
        return render(request,'service/service_edit_profile.html',{'data':data})


def service_add_servicetypes(request):
    service_id = request.session.get('id')
    alert_message = None
    # Get the instance of tbl_service using get_object_or_404
    service_instance = get_object_or_404(tbl_service, id=service_id)
    if request.method == 'POST':
        servicetype = request.POST.get('servicetype')
        try:
            # Check if the servicetype already exists for this service
            existing_servicetype = tbl_servicetypes.objects.get(service=service_instance, servicetype=servicetype)
            alert_message = f'Service type "{servicetype}" already exists!'
        except ObjectDoesNotExist:
            # If servicetype doesn't exist, create a new one
            tbl_servicetypes.objects.create(service=service_instance, servicetype=servicetype)
            alert_message = f'Service type "{servicetype}" added successfully!'
    return render(request, 'service/service_add_servicetype.html', {'alert_message': alert_message})


def service_view_servicetypes(request):
    service_id=request.session['id']
    services = tbl_servicetypes.objects.all().filter(service_id=service_id)
    return render(request,'service/service_view_servicetypes.html',{'services':services})

def service_edit_servicetypes(request, id):
    service = get_object_or_404(tbl_servicetypes, id=id, service_id=request.session.get('id'))
    if request.method == 'POST':
        # Process the form data here
        new_servicetype = request.POST.get('new_servicetype')
        # Check if the new service type already exists for the same service station
        existing_service = tbl_servicetypes.objects.filter(service_id=service.service_id, servicetype=new_servicetype).exclude(id=service.id).first()
        if existing_service:
            # Display an error message if the service type already exists
            messages.error(request, 'Service type already exists for this service station.')
        else:
            # Update the service type
            service.servicetype = new_servicetype
            service.save()
            # Display a success message
            messages.success(request, 'Service type successfully edited.')

        # Redirect to the service types view after editing
        return render(request, 'service/service_edit_servicetypes.html', {'service': service})

    return render(request, 'service/service_edit_servicetypes.html', {'service': service})

def service_delete_servicetypes(request, id):
    servicetype = get_object_or_404(tbl_servicetypes, id=id, service_id=request.session.get('id'))
    servicetype.delete()
    # Redirect to the student list page or any other desired page
    return redirect('/service_view_servicetypes')

def service_view_category(request):
    categories = tbl_category.objects.all()
    return render(request, 'service/service_view_category.html', {'categories': categories})

    
from django.http import HttpResponse
from django.shortcuts import render
from .models import tbl_category, tbl_product

def service_add_products(request):
    categories = tbl_category.objects.all()
    if request.method == 'POST':
        # Retrieve the product details from the POST data
        name = request.POST.get('name')
        brand = request.POST.get('brand')
        description = request.POST.get('description', '')
        price = request.POST.get('price')
        stock = request.POST.get('stock')
        available = request.POST.get('available')
        available = request.POST.get('available', False)
        if available == 'on':
            available = True
        else:
            available = False

        # Get the image file from the POST data
        image_file = request.FILES.get('image', None)

        service_id = request.session.get('id', None)
        category_id = request.POST.get('category')

        if service_id:
            
                # Create the product in the database
                product = tbl_product.objects.create(
                    name=name,
                    brand=brand,
                    description=description,
                    price=price,
                    stock=stock,
                    available=available,
                    service_id=service_id,
                    category_id=category_id,
                    image=image_file  # Assign the image file to the image field
                )
                success_message = 'Product added successfully!'
                return render(request, 'service/service_add_products.html', {'categories': categories, 'success_message': success_message})
        else:
            return HttpResponse("Seller ID not found in session.")
    return render(request, 'service/service_add_products.html', {'categories': categories})


from django.db.models import Q

def service_view_products(request, category_id):
    try:
        service_id = request.session['id']
        category = get_object_or_404(tbl_category, pk=category_id)
        # Get the search query from the request
        search_query = request.GET.get('search', '')
        # Filter products based on category and seller
        products = tbl_product.objects.filter(category=category, service=service_id)
        # Apply search filter if a search query is provided
        if search_query:
            products = products.filter(
                Q(name__icontains=search_query) |  # Search by product name
                Q(description__icontains=search_query)  # Search by product description
            )
        return render(request, 'service/service_view_products.html', {'products': products, 'category': category, 'search_query': search_query})

    except Exception as e:
        print("Error:", str(e))
        # Handle the exception appropriately (e.g., redirect to an error page)
        return HttpResponseServerError("An error occurred.")

def service_edit_product(request, product_id):
    categories = tbl_category.objects.all()
    # Retrieve the product instance (only this service centre's products)
    product = get_object_or_404(tbl_product, id=product_id, service_id=request.session.get('id'))
    if request.method == 'POST':
        # Retrieve the updated product details from the POST data
        name = request.POST.get('name')
        brand = request.POST.get('brand')
        description = request.POST.get('description', '')
        price = request.POST.get('price')
        stock = request.POST.get('stock')
        available = request.POST.get('available')
        available = request.POST.get('available', False)
        if available == 'on':
            available = True
        else:
            available = False
        # Get the updated image file from the POST data
        updated_image_file = request.FILES.get('image', None)
        # Update the product details in the database
        product.name = name
        product.brand = brand
        product.description = description
        product.price = price
        product.stock = stock
        product.available = available
        product.category_id = request.POST.get('category')
        # Update the image only if a new image is provided
        if updated_image_file:
            product.image = updated_image_file
        product.save()
        success_message = 'Product updated successfully!'
        return render(request, 'service/service_edit_product.html', {'product': product, 'categories': categories, 'success_message': success_message})

    return render(request, 'service/service_edit_product.html', {'product': product, 'categories': categories})

def service_delete_product(request, product_id):
    # Use get_object_or_404 to get the product instance or return a 404 response if not found
    product = get_object_or_404(tbl_product, id=product_id, service_id=request.session.get('id'))
    category_id = product.category_id
    # Delete the product
    product.delete()
    # Redirect to the product listing page or any other appropriate page
    return redirect('service_view_products', category_id=category_id)



def service_view_orders(request):
    # Retrieve all service orders from the database
    # FIX: every service centre saw every order in the system; now only orders
    # for its own products are listed.
    service_orders = tbl_order.objects.filter(product_id__service_id=request.session.get('id'))
    # Pass the service orders to the template
    context = {'service_orders': service_orders}
    return render(request, 'service/service_view_orders.html', context)


def delivery_status(request, order_id):
    # Get the order object using the order_id
    # FIX: get_object_or_404 crashed with MultipleObjectsReturned when an order
    # had been allotted more than once.
    works = AllottedWork.objects.filter(order_id=order_id)
    if request.session.get('utype') == 'delivery':
        works = works.filter(delivery_boy_id=request.session.get('id'))
    if not works.exists():
        raise Http404("No allotted work for this order")
    works.update(delivery_status='Delivered')
    tbl_order.objects.filter(id=order_id).update(order_status='Delivered')
    if request.session.get('utype') == 'service':
        return redirect('service_view_orders')
    return redirect('view_allocated_work')


def view_service_bookings(request):
    service_id = request.session.get('id')
    # Retrieve all pending service bookings from the database
    pending_bookings = tbl_service_booking.objects.filter(status='pending',service_id=service_id)
    # Pass the pending service bookings to the template
    context = {'pending_bookings': pending_bookings}
    # Render the template with the context data
    return render(request, 'service/view_service_bookings.html', context)
    
def service_approve(request, booking_id):
    booking = get_object_or_404(tbl_service_booking, id=booking_id, service_id=request.session.get('id'))
    booking.status = 'approved'
    booking.save()

    # Get the service name and service center name
    service_name = booking.servicetype.servicetype
    service_center_name = booking.service.name
    
    # Create a notification for the user
    tbl_notifications.objects.create(
        user_id=booking.user_id,  # Assuming a user field in tbl_service_booking model
        message=f'Your service booking with ID {booking_id} for {service_name} at {service_center_name} has been approved.',
        utype="user"
    )

    return redirect('view_service_bookings')

def service_reject(request, booking_id):
    booking = get_object_or_404(tbl_service_booking, id=booking_id, service_id=request.session.get('id'))
    booking.status = 'rejected'
    booking.save()

    # Create a notification for the user
    # FIX: the user *object* was saved into a text field ("tbl_register
    # object (3)"), so the user never saw the rejection notification.
    tbl_notifications.objects.create(
        user_id=booking.user_id,
        message=f'Your service booking with ID {booking_id} has been rejected.',
        utype="user",
    )

    return redirect('view_service_bookings')
    
    
def view_approved_bookings(request):
    service_id = request.session.get('id')
    # Retrieve all approved service bookings from the database
    approved_bookings = tbl_service_booking.objects.filter(status='approved',service_status='pending',service_id=service_id)
    # Pass the approved bookings to the template
    context = {'approved_bookings': approved_bookings}
    return render(request, 'service/approved_service_bookings.html', context)
    
def service_completed(request, booking_id):
    # Get the service booking object using the booking_id
    booking = get_object_or_404(tbl_service_booking, id=booking_id, service_id=request.session.get('id'))
    booking.status = 'completed'
    booking.service_status = 'completed'
    booking.save()
    # Render the 'service_completed.html' template
    return redirect('view_approved_bookings')
    
    
# def service_add_category(request):
#         category = request.POST.get('category')
#         try:
#             # Check if the servicetype already exists for this service
#             existing_category= tbl_category.objects.get(service=service_instance, category=category)
#             alert_message = f'Category "{category}" already exists!'
#         except ObjectDoesNotExist:
#             # If servicetype doesn't exist, create a new one
#             tbl_category.objects.create(service=service_instance, category=category)
#             alert_message = f'Category "{category}" added successfully!'
#     return render(request, 'service/service_add_category.html', {'alert_message': alert_message})

# ..............................................admin...........................................................



def admin_home(request):
    return render(request,'admin/admin_home.html')


def admin_view_stations(request):
    data=tbl_station.objects.all().filter(status='pending')
    return render(request,'admin/admin_view_stations.html',{'data':data})



def admin_approve_station(request):
    id=request.GET.get('id')
    if id:
        tbl_station.objects.all().filter(id=id).update(status='approved')
    return HttpResponseRedirect('/admin_view_stations/')



def admin_reject_station(request):
    id=request.GET.get('id')
    if id:
        tbl_station.objects.all().filter(id=id).update(status='Rejected')
    return HttpResponseRedirect('/admin_view_stations/')




def admin_view_approved_stations(request):
    data=tbl_station.objects.all().filter(status='approved')
    return render(request,'admin/admin_view_approved_stations.html',{'data':data})


def admin_view_rejected_stations(request):
    data=tbl_station.objects.all().filter(status='Rejected')
    return render(request,'admin/admin_view_rejected_stations.html',{'data':data})


def admin_view_services(request):
    data=tbl_service.objects.all().filter(status='pending')
    return render(request,'admin/admin_view_services.html',{'data':data})



def admin_approve_service(request):
    id=request.GET.get('id')
    if id:
        tbl_service.objects.all().filter(id=id).update(status='approved')
    return HttpResponseRedirect('/admin_view_services/')


def admin_reject_service(request):
    id=request.GET.get('id')
    if id:
        tbl_service.objects.all().filter(id=id).update(status='Rejected')
    return HttpResponseRedirect('/admin_view_services/')


def admin_view_approved_services(request):
    # FIX: approval saves 'approved' (lower case) but this list looked for
    # 'Approved', so approved service centres never appeared here.
    data=tbl_service.objects.all().filter(status__iexact='approved')
    return render(request,'admin/admin_view_approved_services.html',{'data':data})


def admin_view_rejected_services(request):
    data=tbl_service.objects.all().filter(status='Rejected')
    return render(request,'admin/admin_view_rejected_services.html',{'data':data})




def admin_view_users(request):
    data=tbl_register.objects.all().filter(utype='user')
    return render(request,'admin/admin_view_users.html',{'data':data})


def admin_add_category(request):
    if request.method == 'POST':
        category_name = request.POST.get('category')
        category_image = request.FILES.get('image')
        # Check if the category already exists
        if not tbl_category.objects.filter(category=category_name).exists():
            # If the category doesn't exist, create it.
            category = tbl_category.objects.create(
                category=category_name,
                image=category_image
            )

            # You may want to save the image with a unique name to prevent overwrites
            image_path = os.path.join(settings.MEDIA_ROOT, 'category_images', f"{category.id}_{category_image.name}")
            with open(image_path, 'wb') as destination:
                for chunk in category_image.chunks():
                    destination.write(chunk)

            # Update the category image field with the new path
            category.image = f"category_images/{category.id}_{category_image.name}"
            category.save()

            return render(request, 'admin/admin_add_category.html')

    return render(request, 'admin/admin_add_category.html')

# ----------------------------------
def admin_view_pending_investors(request):
    data=tbl_investor.objects.all().filter(status='pending')
    return render(request,'admin/admin_view_pending_investors.html',{'data':data})


def admin_approve_investors(request,id):
    tbl_investor.objects.all().filter(id=id).update(status='approved')
    return HttpResponseRedirect('/admin_view_approved_investors/')


def admin_reject_investors(request,id):
    tbl_investor.objects.all().filter(id=id).update(status='rejected')
    return HttpResponseRedirect('/admin_view_rejected_investors/')


def admin_view_approved_investors(request):
    data=tbl_investor.objects.all().filter(status='approved')
    return render(request,'admin/admin_view_approved_investors.html',{'data':data})


def admin_view_rejected_investors(request):
    data=tbl_investor.objects.all().filter(status='rejected')
    return render(request,'admin/admin_view_rejected_investors.html',{'data':data})



def admin_view_category(request):
    categories = tbl_category.objects.all()
    return render(request, 'admin/admin_view_category.html', {'categories': categories})

def admin_edit_category(request, category_id):
    # Retrieve the category object based on the category_id
    category = get_object_or_404(tbl_category, id=category_id)

    # Get the previous category name and image
    previous_category_name = category.category
    previous_category_image = category.image

    if request.method == 'POST':
        # Update the category_name if it's provided in the form
        category_name = request.POST.get('category')
        if category_name:
            category.category = category_name

        # Check if a new image is provided in the form
        category_image = request.FILES.get('image')
        if category_image:
            # Save the new image with a unique name to prevent overwrites
            image_path = os.path.join(settings.MEDIA_ROOT, 'category_images', f"{category.id}_{category_image.name}")
            with open(image_path, 'wb') as destination:
                for chunk in category_image.chunks():
                    destination.write(chunk)

            # Update the category image field with the new path
            category.image = f"category_images/{category.id}_{category_image.name}"
        else:
            # If no new image is provided, keep the previous image
            category.image = previous_category_image

        # Save the updated category object
        category.save()

        return render(request, 'admin/admin_edit_category.html', {'category': category, 'previous_category_name': previous_category_name, 'previous_category_image': previous_category_image})

    return render(request, 'admin/admin_edit_category.html', {'category': category, 'previous_category_name': previous_category_name, 'previous_category_image': previous_category_image})



def admin_delete_category(request, category_id):
    category = get_object_or_404(tbl_category, id=category_id)
    category.delete()
    # Redirect to the student list page or any other desired page
    return redirect('/admin_view_category')

def admin_view_feedback_rating(request):
    feedback_instances = tbl_feedback_rating.objects.all().order_by('-date')

    return render(request, 'admin/admin_view_feedback_rating.html',{'feedback_instances': feedback_instances})


def admin_add_deliveryboy(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        image = request.FILES.get('image')
        geographical_area = request.POST.get('geographical_area')
        licence_number = request.POST.get('licence_number')
        expiry_date = request.POST.get('expiry_date')
        insurance_info = request.POST.get('insurance_info')
        location = request.POST.get('location')

        if _email_taken(email):
            return HttpResponse('<script>alert("Email already exists. Please use a different email.");window.history.back();</script>')

        delivery_boy = DeliveryBoy(
            name=name,
            email=email,
            password=hash_password(password),
            image=image,
            geographical_area=geographical_area,
            licence_number=licence_number,
            expiry_date=expiry_date,
            insurance_info=insurance_info,
            # FIX: the location typed in the form was ignored and always saved
            # as "0,0", which broke the "closest orders" distance list.
            location=location or "0,0"
        )

        delivery_boy.save()
        return redirect('admin_add_deliveryboy_success')  # Redirect to a success page
    return render(request, 'admin/admin_add_deliveryboy.html')

def success_page(request):
    return render(request, 'admin/admin_add_deliveryboy_success.html')

def delivery_boys_list(request):
    delivery_boys = DeliveryBoy.objects.all()
    return render(request, 'admin/admin_view_deliveryboy_list.html', {'delivery_boys': delivery_boys})


def delete_delivery_boy(request, delivery_boy_id):
    if request.method == 'POST':
        delivery_boy = DeliveryBoy.objects.get(pk=delivery_boy_id)
        delivery_boy.delete()
    return redirect('admin_view_deliveryboy_list')




def update_delivery_boy(request, delivery_boy_id):
    delivery_boy = DeliveryBoy.objects.get(pk=delivery_boy_id)
    
    if request.method == 'POST':
        # Retrieve the delivery boy object from the database
        delivery_boy = DeliveryBoy.objects.get(pk=delivery_boy_id)
        
        # Update delivery boy's information based on the form data
        delivery_boy.name = request.POST['name']
        delivery_boy.email = request.POST['email']
        delivery_boy.geographical_area = request.POST['geographical_area']
        delivery_boy.licence_number = request.POST['licence_number']
        delivery_boy.expiry_date = request.POST['expiry_date']
        delivery_boy.insurance_info = request.POST['insurance_info']
        delivery_boy.password = password_for_update(request.POST.get('password'), delivery_boy.password)
        
        # Handle image upload
        if 'image' in request.FILES:
            delivery_boy.image = request.FILES['image']
        
        # Save the updated delivery boy object
        delivery_boy.save()
        
        return redirect('admin_view_deliveryboy_list')  # Redirect to the delivery boys list page
    
    delivery_boy.password = PASSWORD_PLACEHOLDER  # never show the stored hash in the form
    return render(request, 'admin/admin_update_deliveryboy.html', {'delivery_boy': delivery_boy})


from django.db.models import F

from django.db.models import ExpressionWrapper, F, FloatField

from django.db.models import F

# from django.contrib.gis.geos import Point
# from django.contrib.gis.db.models.functions import Distance

from math import radians, sin, cos, sqrt, atan2

def haversine_distance(lat1, lon1, lat2, lon2):
    # Convert latitude and longitude from degrees to radians
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])

    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    radius_of_earth = 6371  # Radius of Earth in kilometers
    distance = radius_of_earth * c

    return distance

def view_closest_orders(request, delivery_boy_id):
    # Get the delivery boy
    delivery_boy = DeliveryBoy.objects.get(id=delivery_boy_id)
    
    # Get the delivery boy's location
    delivery_boy_location = delivery_boy.location
    
    # Split the delivery boy's location to extract latitude and longitude
    boy_point = _parse_latlon(delivery_boy_location)

    # FIX: orders already given to *another* delivery boy were still listed,
    # so one order could be allotted twice. Only unallotted, paid orders show.
    orders = tbl_order.objects.filter(
        user_id__location__isnull=False, payment_status='paid', delivery_boy__isnull=True,
    ).exclude(allottedwork__isnull=False).select_related('user_id', 'product_id', 'product_id__service')

    # Fetch the details of these orders along with related service and calculate distance
    order_details = []
    for order in orders:
        user_point = _parse_latlon(order.user_id.location)
        if not user_point or not boy_point or order.product_id is None:
            # FIX: a bad/missing location used to crash the whole page.
            continue
        distance_km = haversine_distance(boy_point[0], boy_point[1], user_point[0], user_point[1])

        order_details.append({
            'order': order,
            'user_name': order.user_id.name,
            'user_location': order.user_id.location,
            'user_adrs': order.user_id.adrs,
            'user_place': order.user_id.plc,
            'product': order.product_id,
            'service': order.product_id.service,
            'distance_km': round(distance_km, 2)
        })
    
    # Sort orders by distance
    order_details.sort(key=lambda x: x['distance_km'])
    
    return render(request, 'admin/closest_orders.html', {'delivery_boy': delivery_boy, 'order_details': order_details})



def admin_alloted_work(request, delivery_boy_id):
    if request.method == 'POST':
        selected_orders = request.POST.getlist('selected_orders')
        delivery_boy = get_object_or_404(DeliveryBoy, pk=delivery_boy_id)
        
        # Save the selected orders with the delivery boy
        for order_id in selected_orders:
            order = get_object_or_404(tbl_order, pk=order_id)
            order.delivery_boy = delivery_boy
            order.save()

            # Create an instance of AllottedWork for each allotted order
            AllottedWork.objects.create(order=order, delivery_boy=delivery_boy)
        
        # Fetch the updated order details and delivery boy name
        # FIX: select_related() used field names that do not exist ('user',
        # 'product', 'service'), which raised FieldError on this page.
        order_details = tbl_order.objects.filter(pk__in=selected_orders).select_related('user_id', 'product_id', 'product_id__service')
        delivery_boy_name = delivery_boy.name
        
        # Render the template with the updated data
        return render(request, 'admin/admin_home.html', {'order_details': order_details, 'delivery_boy_name': delivery_boy_name, 'delivery_boy_id': delivery_boy_id})
    else:
        # Handle the case where the request method is not POST
        return redirect('admin_home')  # Redirect to some appropriate page

# <---------------------------INVESTORS---------------------------------------------->

def investor_home(request):
    return render(request,'franchise/investor_home.html')

def investor_register(request):
    error_message = None
    registration_success = False

    if request.method == 'POST':
        email = request.POST.get('email')
        phn = request.POST.get('phn')
        name = request.POST.get('name')
        pswd = request.POST.get('pswd')
        adrs = request.POST.get('adrs')
        # image1 = request.FILES.get('image')
        plc = request.POST.get('plc')
        location = request.POST.get('location')

        if _email_taken(email):
            error_message = "Email already exists. Please use a different email."
        else:
            tbl_investor(email=email, phn=phn, name=name, pswd=hash_password(pswd), adrs=adrs, plc=plc, status='pending', location=location).save()
            registration_success = True

    return render(request, 'franchise_register.html', {'error_message': error_message, 'registration_success': registration_success})

def investor_profile(request):
    id=request.session['id']
    data=tbl_investor.objects.all().filter(id=id)
    return render(request,'franchise/investor_profile.html',{'data':data})





def investor_edit_profile(request):
    id=request.session['id']
    if request.method=='POST':
        name=request.POST.get('name')
        email=request.POST.get('email')
        pswd=request.POST.get('pswd')
        adrs=request.POST.get('adrs')
        phn=request.POST.get('phn')
        plc=request.POST.get('plc')
        gender=request.POST.get('gender')
        # dob=request.POST.get('dob')
        current = tbl_investor.objects.get(id=id)
        pswd = password_for_update(pswd, current.pswd)
        tbl_investor.objects.all().filter(id=id).update(name=name,email=email,pswd=pswd,adrs=adrs,phn=phn,gender=gender,plc=plc)
        return HttpResponseRedirect('/investor_profile/')
    else:
        data=mask_passwords(list(tbl_investor.objects.all().filter(id=id)))
        return render(request,'franchise/investor_edit_profile.html',{'data':data})
    
    
def investor_view_stations(request):
    fid=request.session.get('id')
    # Subquery to get the latest profit percentage for each station
    latest_profit_subquery = Profit.objects.filter(station=OuterRef('pk')).order_by('-id').values('profit_percentage')[:1]

    # Annotate the station queryset with the latest profit percentage
    data = tbl_station.objects.filter(status='approved',franchise_id=fid,).annotate(latest_profit=Subquery(latest_profit_subquery))

    return render(request, 'franchise/investor_view_stations.html', {'data': data})

from django.db.models import Subquery, OuterRef
from .models import tbl_station, Profit

def investor_view_stations1(request):
    fid = request.session.get('id')
    # Subquery to get the latest profit percentage for each station
    latest_profit_subquery = Profit.objects.filter(station=OuterRef('pk')).order_by('-id').values('profit_percentage')[:1]
    # Annotate the station queryset with the latest profit percentage
    data = tbl_station.objects.filter( franchise__isnull=True).annotate(latest_profit=Subquery(latest_profit_subquery))
    return render(request, 'franchise/investor_view_stations_all.html', {'data': data})

def investor_request_partnership(request, station_id):
    station = get_object_or_404(tbl_station, id=station_id)
    if request.method == 'POST':
        franchise_id = request.session.get('id')
        message = request.POST.get('message', '')
        # Check if a partnership request already exists
        existing_request = partnership_request.objects.filter(station=station, franchise_id=franchise_id,status="pending").exists()
        if existing_request:
            # Display alert if the request already exists
            return HttpResponse('<script>alert("You already sent a partnership request for this station!"); window.history.go(-1);</script>')
        else:
            # Create a new partnership request
            partnership_req = partnership_request(station=station, message=message, timestamp=timezone.now(), franchise_id=franchise_id)
            partnership_req.save()
            # Display success alert and navigate back twice in the browser history
            return HttpResponse('<script>alert("Partnership request submitted successfully!"); window.history.go(-2);</script>')
    
    return render(request, 'franchise/investor_request_partnership.html', {'station': station})
    



def investor_view_requests(request):
    req = partnership_request.objects.all().filter(franchise_id = request.session.get('id'))
    return render(request, 'franchise/investor_view_requests.html', {'req': req})




from django.db.models import Q

def station_view_requests(request):
    # FIX: this showed every station's pending requests, so any station could
    # approve partnership requests sent to someone else.
    req = partnership_request.objects.filter(status="pending", station_id=request.session.get('id'))
    return render(request, 'station/station_view_requests.html', {'req': req})

from django.http import HttpResponse

def station_approve_request(request, req_id):
    station_id = request.session.get('id')
    req = get_object_or_404(partnership_request, id=req_id, station_id=station_id)
    station = tbl_station.objects.get(id=station_id)
    if station.franchise_id and station.franchise_id != req.franchise_id:
        # FIX: the request used to be marked "approved" before this check.
        alert_message = """<script>alert("You are already associated with another franchise.");window.history.back();</script>"""
        return HttpResponse(alert_message)
    req.status = "approved"
    req.save()
    station.franchise_id = req.franchise_id
    station.save()  # Save changes to the station object
    return redirect('station_view_requests')

def station_reject_request(request, req_id):
    req = get_object_or_404(partnership_request, id=req_id, station_id=request.session.get('id'))
    req.status = "rejected"
    req.save()
    return redirect('station_view_requests')
    

from django.db.models import Count,Sum
from django.shortcuts import get_object_or_404, render
from .models import tbl_station, tbl_service_booking, MonthlyBooking
from django.utils import timezone

from datetime import datetime

def investor_viewmore_stations(request, id):
    # Retrieve the station information
    station = get_object_or_404(tbl_station, id=id)

    # Get the current year as a string
    current_year = str(datetime.now().year)

    # Query the MonthlyBooking model for month-wise bookings in the current year
    monthly_bookings = MonthlyBooking.objects.filter(station=station, year=current_year)

    # Query the tbl_station_booking model for year-wise revenue
    total_revenue = tbl_station_booking.objects.filter(station=station, date__year=current_year).aggregate(Sum('price'))['price__sum'] or 0

    # Prepare data for rendering in the template
    data = []
    for entry in monthly_bookings:
        data.append({
            'month': entry.month,
            'year': entry.year,
            'total_bookings': entry.total_bookings,
        })

    context = {
        'station': station,
        'monthly_bookings': data,
        'total_bookings_this_year': monthly_bookings.aggregate(Sum('total_bookings'))['total_bookings__sum'] or 0,
        'total_revenue_this_year': total_revenue,
    }

    return render(request, 'franchise/investor_viewmore_stations.html', context)


from django.db.models import F, Sum
from django.shortcuts import render, get_object_or_404
from .models import tbl_station, MonthlyBooking, tbl_station_booking, StationCost

def investor_view_stationdetails(request, id):
    # Retrieve the station information
    station = get_object_or_404(tbl_station, id=id)

    # Query the MonthlyBooking model for all month-wise bookings
    monthly_bookings = MonthlyBooking.objects.filter(station=station)

    # Query the tbl_station_booking model for all year-wise revenue and order by descending year
    yearly_revenue = tbl_station_booking.objects.filter(station=station).values('date__year').annotate(
        total_revenue=Sum('price')).order_by('-date__year')

    # Query the StationCost model for all year-wise costs and order by descending year
    yearly_costs = StationCost.objects.filter(station=station).values('year').annotate(
        electricity_cost=Sum('electricity_cost'),
        maintenance_cost=Sum('maintenance_cost'),
        operational_cost=Sum('operational_cost'),
        other_expenses=Sum('other_expenses'),
        total_cost=F('electricity_cost') + F('maintenance_cost') + F('operational_cost') + F('other_expenses')
    ).order_by('-year')

    # Calculate total revenue for all years
    total_revenue = tbl_station_booking.objects.filter(station=station).aggregate(total_revenue=Sum('price'))['total_revenue']

    # Calculate yearly profit and profit percentage
    yearly_profit = []
    for revenue_entry in yearly_revenue:
        year = revenue_entry['date__year']
        cost_entry = yearly_costs.filter(year=year).first()  # Assuming there is a cost entry for each year
        if cost_entry:
            profit = float(revenue_entry['total_revenue']) - float(cost_entry['total_cost'])
            print(profit)
            # Check if profit percentage for the same year and station ID already exists
            

            profit_percentage = (profit / revenue_entry['total_revenue']) * 100 if revenue_entry['total_revenue'] else 0
            p_entry, created = ProfitPercentageEntry.objects.get_or_create(station_id=id, year=year)
            yearly_profit.append({'year': year, 'profit': profit, 'profit_percentage': profit_percentage})
            print(profit)
            if p_entry:
                p_entry.profit = profit
                p_entry.profit_percentage = profit_percentage
                p_entry.save()


    # Prepare data for rendering in the template
    data = []
    for entry in monthly_bookings:
        data.append({
            'month': entry.month,
            'year': entry.year,
            'total_bookings': entry.total_bookings,
        })
    
    context = {
        'station': station,
        'monthly_bookings': data,
        'yearly_revenue': yearly_revenue,
        'yearly_costs': yearly_costs,
        'total_revenue': total_revenue,
        'yearly_profit': yearly_profit,
    }

    return render(request, 'franchise/investor_view_yearwise_revenue.html', context)
    
def station_viewmore(request,id):
    return render(request, 'franchise/station_view_more.html',{'id':id})


from decimal import Decimal

def calculate_maturity_date(start_date, time_period):
    # Calculate maturity date based on start date and time_period
    if start_date and time_period:
        months = time_period
        days_in_month = 30  # Change this based on your specific requirement

        # Calculate the total number of days based on months
        total_days = months * days_in_month

        # Calculate the maturity date
        maturity_date = start_date + timezone.timedelta(days=total_days)
        return maturity_date

    return None

def invest(request, id):
    station = get_object_or_404(tbl_station, id=id)
    investor = request.session.get('id')  # Replace 'user_id' with the actual session key storing the user ID

    if request.method == 'POST':
        amount = float(request.POST.get('amount'))
        investment_period = int(request.POST.get('investment_period'))
         # New field to store the maturity date
        maturity_date = calculate_maturity_date(timezone.now(), investment_period )
        # Get Profit instance associated with the station
        profit_instance = Profit.objects.filter(station=station).first()

        # Calculate estimated_balance based on profit_percentage and number of months
        profit_percentage = profit_instance.profit_percentage if profit_instance else 0.0
        estimated_balance = amount * (1 + float(profit_percentage) / 100) ** (investment_period/12)

        # Create and save a new Investment object
        # FIX: it was marked 'paid' before the payment page was even shown.
        new_investment = Investment.objects.create(
            station=station,
            investor_id=investor,  # Assuming 'investor' is a ForeignKey in the Investment model
            amount=amount,
            time_period=investment_period,
            maturity_date=maturity_date,
            pay_status='pending',
            estimated_balance=estimated_balance
        )
    
        # Redirect to the "invest_payment" page with the primary key in the URL
        return redirect('invest_payment', investment_id=new_investment.pk)

    return render(request, 'franchise/invest.html', {'station': station})

def invest_payment(request, investment_id):
    investment = get_object_or_404(Investment, pk=investment_id, investor_id=request.session.get('id'))

    if request.method == 'POST':
        # Retrieve form data from POST request
        cardname = request.POST.get('card_name')
        cardnumber = request.POST.get('card_number')
        carddate = request.POST.get('card_date')
        cardcvv = request.POST.get('card_cvv')
        cardexpdate = request.POST.get('card_expdate')
        # Update the investment payment status
        investment.pay_status = 'paid'
        investment.save()
        # Create a notification for the station
        # FIX: the station *object* was stored instead of its id, so the
        # station never received this notification.
        user_id= investment.station_id
        message = f'A new investment of {investment.amount} has been made at your station.'
        notification = tbl_notifications.objects.create(user_id=user_id, message=message,utype="station")
        # Redirect to a success page or another appropriate page
        return render(request, 'franchise/payment_successfull.html')  # Change 'success' to the actual URL or view name
    # Your existing view logic goes here
    context = {
        'investment': investment,
        # Exclude remaining fields from the context
    }

    return render(request, 'franchise/invest_payment.html', context)





def investor_investments(request):
    investor = request.session.get('id')
    investments = Investment.objects.filter(investor=investor)
    context = {
        'investments': investments,
    }
    return render(request, 'franchise/investor_investments.html', context)
    


def station_add_stocks(request):
    # Assuming you have the station_id in the session
    station_id = request.session.get('id')

    # Check if data for the station already exists
    existing_data = tbl_resources.objects.filter(station_id=station_id).first()

    if request.method == 'POST':
        chargertypes = request.POST.get('chargertypes')
        total_parking_spaces = request.POST.get('total_parking_spaces')
        charging_spaces = request.POST.get('charging_spaces')
        restrooms_available = request.POST.get('restrooms_available') == 'on'  # Convert checkbox value to boolean
        wifi_available = request.POST.get('wifi_available') == 'on'  # Convert checkbox value to boolean

        if existing_data:
            # If existing data exists, update it
            existing_data.chargertypes = chargertypes
            existing_data.total_parking_spaces = total_parking_spaces
            existing_data.charging_spaces = charging_spaces
            existing_data.restrooms_available = restrooms_available
            existing_data.wifi_available = wifi_available
            existing_data.save()
        else:
            # If no existing data, create a new record
            tbl_resources.objects.create(
                station_id=station_id,
                chargertypes=chargertypes,
                total_parking_spaces=total_parking_spaces,
                charging_spaces=charging_spaces,
                restrooms_available=restrooms_available,
                wifi_available=wifi_available,
            )
        return render(request, 'station/station_add_stocks.html', {'existing_data': existing_data})
    return render(request, 'station/station_add_stocks.html', {'existing_data': existing_data})

def station_add_stocks(request):
    station = request.session.get('id')
    # Check if data for the station already exists
    try:
        existing_data = tbl_station_stocks.objects.get(station_id=station)
    except tbl_station_stocks.DoesNotExist:
        existing_data = None
    if request.method == 'POST':
        # Retrieve data from the form
        total_charging_stations = request.POST.get('total_charging_stations')
        fast_chargers = request.POST.get('fast_chargers')
        standard_chargers = request.POST.get('standard_chargers')
        
        # Charging Cables
        charging_cables_available = request.POST.get('charging_cables_available')
        type1_cables = request.POST.get('type1_cables')
        type2_cables = request.POST.get('type2_cables')
        ccs_cables = request.POST.get('ccs_cables')
        chademo_cables = request.POST.get('chademo_cables')

        # Power Capacity
        available_power_capacity_kw = request.POST.get('available_power_capacity_kw')

        # Parking Spaces
        total_parking_spaces = request.POST.get('total_parking_spaces')
        charging_spaces = request.POST.get('charging_spaces')

        # Battery Swapping Station
        fully_charged_batteries_available = request.POST.get('fully_charged_batteries_available')

        # EV-related Accessories
        adapters_available = request.POST.get('adapters_available')
        rfid_cards_available = request.POST.get('rfid_cards_available')
        mobile_apps_available = request.POST.get('mobile_apps_available')

        # Amenities and Services
        convenience_store_available = request.POST.get('convenience_store_available') == 'on'
        restrooms_available = request.POST.get('restrooms_available') == 'on'
        wifi_available = request.POST.get('wifi_available') == 'on'
        maintenance_services_available = request.POST.get('maintenance_services_available') == 'on'

        # Maintenance Supplies
        basic_tools_available = request.POST.get('basic_tools_available') == 'on'
        if existing_data:
            tbl_station_stocks.objects.filter(station_id=station).update(
            total_charging_stations=total_charging_stations,
            fast_chargers=fast_chargers,
            standard_chargers=standard_chargers,
            charging_cables_available=charging_cables_available,
            type1_cables=type1_cables,
            type2_cables=type2_cables,
            ccs_cables=ccs_cables,
            chademo_cables=chademo_cables,
            available_power_capacity_kw=available_power_capacity_kw,
            total_parking_spaces=total_parking_spaces,
            charging_spaces=charging_spaces,
            fully_charged_batteries_available=fully_charged_batteries_available,
            adapters_available=adapters_available,
            rfid_cards_available=rfid_cards_available,
            mobile_apps_available=mobile_apps_available,
            convenience_store_available=convenience_store_available,
            restrooms_available=restrooms_available,
            wifi_available=wifi_available,
            maintenance_services_available=maintenance_services_available,
            basic_tools_available=basic_tools_available,
         )
        else:
        # Create a new instance of tbl_station_stocks
            new_stocks = tbl_station_stocks(
            station_id=station,
            total_charging_stations=total_charging_stations,
            fast_chargers=fast_chargers,
            standard_chargers=standard_chargers,
            charging_cables_available=charging_cables_available,
            type1_cables=type1_cables,
            type2_cables=type2_cables,
            ccs_cables=ccs_cables,
            chademo_cables=chademo_cables,
            available_power_capacity_kw=available_power_capacity_kw,
            total_parking_spaces=total_parking_spaces,
            charging_spaces=charging_spaces,
            fully_charged_batteries_available=fully_charged_batteries_available,
            adapters_available=adapters_available,
            rfid_cards_available=rfid_cards_available,
            mobile_apps_available=mobile_apps_available,
            convenience_store_available=convenience_store_available,
            restrooms_available=restrooms_available,
            wifi_available=wifi_available,
            maintenance_services_available=maintenance_services_available,
            basic_tools_available=basic_tools_available,
        )

        # Save the new stocks to the database
            new_stocks.save()

        # FIX: the form showed empty after saving because the old (empty)
        # value was passed back to the page.
        existing_data = tbl_station_stocks.objects.filter(station_id=station).first()
        return render(request, 'station/station_add_stocks.html',{'existing_data': existing_data})
  # You can redirect to another page if needed

    return render(request, 'station/station_add_stocks.html',{'existing_data': existing_data})

def station_add_profit(request):
    station_id = request.session.get('id')

    # Check if there is already a Profit record for the current station
    profit_instance = Profit.objects.filter(station_id=station_id).first()

    if request.method == 'POST':
        # Extract data from the request.POST dictionary
        profit_percentage = request.POST.get('profit_percentage')

        # If a Profit instance exists, update it; otherwise, create a new one
        if profit_instance:
            profit_instance.profit_percentage = profit_percentage
            profit_instance.save()
        else:
            Profit.objects.create(station_id=station_id, profit_percentage=profit_percentage)

        # Redirect to a success page or do other necessary actions
        return render(request, 'station/station_add_profit.html', {'profit': profit_instance})

    # Render the HTML template with the existing profit data (if any)
    return render(request, 'station/station_add_profit.html', {'profit': profit_instance})

from django.shortcuts import render, get_object_or_404

from django.http import Http404

def investor_view_stocks(request, station_id):
    try:
        # Retrieve the station stocks information
        station_stocks = tbl_resources.objects.filter(station_id=station_id).first()
        if station_stocks is None:
            # FIX: stations save their resources in tbl_station_stocks (the
            # second station_add_stocks view), but this page only read
            # tbl_resources, so investors always saw "not found".
            stocks = get_object_or_404(tbl_station_stocks, station_id=station_id)
            profit = Profit.objects.filter(station_id=station_id).first()
            chargers = ', '.join(tbl_station_chargertypes.objects.filter(
                station_id=station_id).values_list('chargertype', flat=True))
            stocks.chargertypes = chargers or '-'
            stocks.profit_percentage = profit.profit_percentage if profit else ''
            station_stocks = stocks

        context = {
            'existing_data': station_stocks,
        }

        return render(request, 'franchise/investor_view_stocks.html', context)
    except Http404:
        # Handle the case where no matching query is found
        context = {
            'error_message': 'Station stocks not found for the specified station ID.',
            'station_id': station_id,
        }
        return render(request, 'franchise/investor_view_stocks.html', context)
    

def update_current_year_investments(request, station_id=2):
    # FIX: this updated a `current_balance` field that does not exist in the
    # Investment model, so it always crashed. It now updates
    # `estimated_balance` using the station's profit % for the current year.
    current_year = timezone.now().year
    profit_entry, created = ProfitPercentageEntry.objects.get_or_create(
        station_id=station_id,
        year=current_year,
        defaults={'profit': 0.0, 'profit_percentage': 0.0},
    )
    rate = float(profit_entry.profit_percentage or 0) / 100
    updated = 0
    for inv in Investment.objects.filter(station_id=station_id, date__year=current_year):
        inv.estimated_balance = round(float(inv.amount) * (1 + rate) ** (inv.time_period / 12), 2)
        inv.save()
        updated += 1
    return HttpResponse(f"Investments for the current year updated successfully ({updated} updated).")


def delete_station(request, station_id):
    # Get the station object or return a 404 error if it does not exist
    station = get_object_or_404(tbl_station, id=station_id, franchise_id=request.session.get('id'))
    
    # Set the franchise_id to None
    station.franchise_id = None
    
    # Save the changes to the database
    station.save()
    
    # Redirect to the stations view
    return HttpResponseRedirect('/investor_view_stations/')
# ....................deliveryboy........................................#

def delivery_home(request):
    return render(request,'delivery/delivery_home.html')

       
def deliveryboy_profile(request, delivery_boy_id=None):
    # If delivery_boy_id is not provided, fetch details based on the session
    if delivery_boy_id is None:
        delivery_boy_id = request.session.get('id')

    # Fetch the specific DeliveryBoy object based on the delivery_boy_id
    delivery_boy = get_object_or_404(DeliveryBoy, pk=delivery_boy_id)
    
    return render(request, 'delivery/deliveryboy_profile.html', {'delivery_boy': delivery_boy})                                                     


from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from .models import DeliveryBoy

def deliveryboy_profile(request, delivery_boy_id=None):
    if delivery_boy_id is None:
        delivery_boy_id = request.session.get('id')

    delivery_boy = get_object_or_404(DeliveryBoy, pk=delivery_boy_id)
    
    return render(request, 'delivery/deliveryboy_profile.html', {'delivery_boy': delivery_boy})

def edit_delivery_boy_profile(request, delivery_boy_id):
    # A delivery boy can only edit his own profile.
    if str(delivery_boy_id) != str(request.session.get('id')):
        return HttpResponse("Not allowed.", status=403)
    try:
        delivery_boy = DeliveryBoy.objects.get(id=delivery_boy_id)
    except DeliveryBoy.DoesNotExist:
        return HttpResponse("Delivery Boy not found.", status=404)

    if request.method == 'POST':
        delivery_boy.name = request.POST.get('name', '')
        delivery_boy.email = request.POST.get('email', '')
        delivery_boy.licence_number = request.POST.get('licence_number', '')
        delivery_boy.expiry_date = request.POST.get('expiry_date', '')
        delivery_boy.insurance_info = request.POST.get('insurance_info', '')
        delivery_boy.geographical_area = request.POST.get('geographical_area', '')
        delivery_boy.location = request.POST.get('location', '')
        
        if request.FILES.get('image'):
            delivery_boy.image = request.FILES['image']

        delivery_boy.save()

        return redirect('deliveryboy_profile')

    return render(request, 'delivery/edit_delivery_boy_profile.html', {'delivery_boy': delivery_boy})





from django.shortcuts import render, get_object_or_404
from .models import AllottedWork, DeliveryBoy
from django.http import HttpResponse

from django.shortcuts import render
from .models import AllottedWork

def view_allocated_work(request):
    delivery_boy_id = request.session.get('id')
    allotted_works = AllottedWork.objects.filter(delivery_boy=delivery_boy_id, order__isnull=False).select_related('order__user_id')
    return render(request, 'delivery/deliveryboy_allocated_work.html', {'allotted_works': allotted_works})



def delivery_status_success(request):
    return render(request, 'delivery/delivery_status_success.html')

from django.db.models import Count

def deliveryboy_view_delivered(request):
    delivery_boy_id = request.session.get('id')
    delivery_boy = get_object_or_404(DeliveryBoy, pk=delivery_boy_id)
    
    # Get counts of delivered and undelivered orders
    delivered_count = AllottedWork.objects.filter(delivery_boy=delivery_boy, delivery_status='Delivered').count()
    # FIX: status is saved as 'Pending' (capital P); 'pending' never matched.
    undelivered_count = AllottedWork.objects.filter(delivery_boy=delivery_boy, delivery_status__iexact='pending').count()
    
    return render(request, 'delivery/deliveryboy_view_delivered.html', {
        'delivery_boy': delivery_boy,
        'delivered_count': delivered_count,
        'undelivered_count': undelivered_count
    })

