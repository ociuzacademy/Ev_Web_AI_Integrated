from django.contrib import admin
from django.urls import path,include

from .import views
from . import views_ai



urlpatterns = [

  path('',views.index),
  path('user_register/',views.user_register),
  path('station_register/',views.station_register),
  path('service_register/',views.service_register),
  path('investor_register/',views.investor_register),
  path('login/',views.login,name='login'),
  path('logout/',views.logout),


  path('user_home/',views.user_home,name='user_home'),
  path('user_profile/',views.user_profile),
  path('user_edit_profile/',views.user_edit_profile),
  path('user_view_services/',views.user_view_services, name='user_view_services'),
  path('user_view_stations/',views.user_view_stations,name='user_view_stations'),
  path('get_timeslots/',views.get_timeslots),
  path('get_available_timeslots/',views.get_available_timeslots),
  path('user_book_station/<int:station_id>/',views.user_book_station, name='user_book_station'),
  path('user_view_station_bookings/',views.user_view_station_bookings,name='user_view_station_bookings'),
  path('user_view_category/',views.user_view_category),
  path('user_view_products/<int:category_id>/',views.user_view_products),
  path('user_view_products_more/<int:product_id>/',views.user_view_products_more, name='user_view_products_more'),
  path('user_view_product_details/<int:product_id>/',views.user_view_product_details, name='user_view_product_details'),
 
  path('add_to_cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
  path('user_cartpage/',views.user_cartpage,name='user_cartpage'),
  path('delete_cart/',views.delete_cart,name='delete_cart'),
  path('cart_product_payment/',views.cart_product_payment,name='cart_product_payment'),
  path('user_payment/',views.user_payment,name='user_payment'),
  path('user_orders/',views.user_orders,name='user_orders'),
  path('user_book_service/<int:service_id>/',views.user_book_service,name='user_book_service'),
  path('user_view_service_bookings/',views.user_view_service_bookings,name='user_view_service_bookings'),
  path('user_cancel_station_bookings/<int:booking_id>/',views.user_cancel_station_bookings,name='user_cancel_station_bookings'),
  path('user_cancel_service_bookings/<int:booking_id>/',views.user_cancel_service_bookings,name='user_cancel_service_bookings'),
  path('user_add_ratings/',views.user_add_ratings,name='user_add_ratings'),
   path('user_view_notifications/',views.user_view_notifications, name='user_view_notifications'),
   path('user_station_payment/<str:booking_id>/', views.user_station_payment, name='user_station_payment'),


  


  path('station_home/',views.station_home),
  path('station_profile/',views.station_profile),
  path('station_edit_profile/',views.station_edit_profile),
  path('station_add_chargertypes/',views.station_add_chargertypes),
  path('station_view_chargertypes/',views.station_view_chargertypes,name='station_view_chargetypes'),
  path('station_edit_chargertype/<int:chargertype_id>/',views.station_edit_chargertype),
  path('station_delete_chargertype/<int:chargertype_id>/',views.station_delete_chargertype,name='station_delete_chargertype'),
  path('station_add_timeslots/',views.station_add_timeslots, name='station_add_timeslots'),
  path('station_view_timeslots/',views.station_view_timeslots, name='station_view_timeslots'),
  path('station_view_investors/',views.station_view_investors, name='station_view_investors'),
  path('station_view_investments/',views.station_view_investments, name='station_view_investments'),
  path('station_view_pending_bookings/',views.station_view_pending_bookings, name='station_view_pending_bookings'),
  path('station_view_approved_bookings/',views.station_view_approved_bookings, name='station_view_approved_bookings'),
  path('station_approve_bookings/<int:booking_id>/',views.station_approve_bookings, name='station_approve_bookings'),
  path('station_reject_bookings/<int:booking_id>/',views.station_reject_bookings, name='station_reject_bookings'),
  path('station_delete_bookings/<int:booking_id>/',views.station_delete_bookings, name='station_delete_bookings'),
   
  path('station_complete_bookings/<str:booking_id>/',views.station_complete_bookings, name='station_complete_bookings'),
  path('add_station_costs/',views.add_station_costs,name='add_station_costs'),
  path('view_station_costs/<int:station_id>/', views.view_station_costs, name='view_station_costs'),
  path('station_view_station_details/',views.station_view_station_details,name='station_view_station_details'),
  path('service_view_notifications/',views.service_view_notifications, name='service_view_notifications'),
  path('update_current_year_investments/<int:station_id>/',views.update_current_year_investments),
  path('station_add_profit/',views.station_add_profit, name='station_add_profit'),
  path('station_view_requests/', views.station_view_requests, name='station_view_requests'),
  path('station_approve_request/<int:req_id>/', views.station_approve_request, name='station_approve_request'),
  path('station_reject_request/<int:req_id>/', views.station_reject_request, name='station_reject_request'),
  path('station_timeslot_statistics/', views.station_timeslot_statistics, name='station_timeslot_statistics'),
    
  # path('delete_timeslots/', views.delete_timeslots, name='delete_timeslots'),
  path('service_home/',views.service_home),
  path('service_profile/',views.service_profile),
  path('service_edit_profile/',views.service_edit_profile),
  path('service_add_servicetypes/', views.service_add_servicetypes),
  path('service_view_servicetypes/',views.service_view_servicetypes,name='service_view_servicetypes'),
  path('service_edit_servicetypes/<int:id>/',views.service_edit_servicetypes,name='service_edit_servicetypes'),
  path('service_delete_servicetypes/<int:id>/', views.service_delete_servicetypes, name='service_delete_servicetypes'),
  path('service_view_category/',views.service_view_category),
  path('service_add_products/', views.service_add_products,name='service_add_products'),
  path('service_view_products/<int:category_id>/',  views.service_view_products,name='service_view_products'),
  path('service_edit_product/<int:product_id>/',  views.service_edit_product,name='service_edit_product'),
  path('service_delete_product/<int:product_id>/',  views.service_delete_product,name='service_delete_product'),
  path('station_add_stocks/',views.station_add_stocks, name='station_add_stocks'),
path('station_view_notifications/',views.station_view_notifications, name='station_view_notifications'),
path('service_view_orders/', views.service_view_orders, name='service_view_orders'),
path('delivery_status/<int:order_id>/', views.delivery_status, name='delivery_status'),
path('view_service_bookings/',views.view_service_bookings,name='view_service_bookings'),
path('service_approve/<int:booking_id>/', views.service_approve, name='service_approve'),
path('service_reject/<int:booking_id>/', views.service_reject, name='service_reject'),
path('view_approved_bookings/', views.view_approved_bookings, name='view_approved_bookings'),
path('service_completed/<int:booking_id>/', views.service_completed, name='service_completed'),     

    
      # path('user_ordered_products/<int:order_id>/', views.user_ordered_products, name='user_ordered_products'),
  # path('delete_timeslots/', views.delete_timeslots, name='delete_timeslots'),




  path('admin_home/',views.admin_home),
  path('admin_view_stations/',views.admin_view_stations),
  path('admin_approve_station/',views.admin_approve_station),
  path('admin_reject_station/',views.admin_reject_station),
  path('admin_view_approved_stations/',views.admin_view_approved_stations),
  path('admin_view_rejected_stations/',views.admin_view_rejected_stations),
  path('admin_view_services/',views.admin_view_services),
  path('admin_approve_service/',views.admin_approve_service),
  path('admin_reject_service/',views.admin_reject_service),
  path('admin_view_approved_services/',views.admin_view_approved_services),
  path('admin_view_rejected_services/',views.admin_view_rejected_services),
  path('admin_view_pending_investors/',views.admin_view_pending_investors,name='admin_view_pending_investors'),
  path('admin_view_approved_investors/',views.admin_view_approved_investors,name='admin_view_approved_investors'),
  path('admin_approve_investors/<int:id>/',views.admin_approve_investors,name='admin_approve_investors'),
  path('admin_reject_investors/<int:id>/',views.admin_reject_investors,name='admin_reject_investors'),
  path('admin_view_rejected_investors/',views.admin_view_rejected_investors,name='admin_view_rejected_investors'),
  path('admin_view_users/',views.admin_view_users),
  path('admin_add_category/',views.admin_add_category),
  path('admin_view_category/',views.admin_view_category, name='admin_view_category'),
  path('admin_edit_category/<int:category_id>/',views.admin_edit_category),
  path('admin_delete_category/<int:category_id>/',views.admin_delete_category),
  path('admin_view_feedback_rating/',views.admin_view_feedback_rating),
  path('admin_add_deliveryboy/', views.admin_add_deliveryboy, name='admin_add_deliveryboy'),
  path('admin_add_deliveryboy/success/', views.success_page, name='admin_add_deliveryboy_success'),
  path('admin_view_deliveryboy_list/', views.delivery_boys_list, name='admin_view_deliveryboy_list'),
  path('delete_delivery_boy/<int:delivery_boy_id>/',views.delete_delivery_boy, name='delete_delivery_boy'),
  path('admin_update_deliveryboy/<int:delivery_boy_id>/', views.update_delivery_boy, name='admin_update_deliveryboy'),
  path('view_closest_orders/<int:delivery_boy_id>/', views.view_closest_orders, name='view_closest_orders'),
  path('admin_alloted_work/<int:delivery_boy_id>/', views.admin_alloted_work, name='admin_alloted_work'),
  
  path('delivery_home/',views.delivery_home,name='delivery_home'),
  path('deliveryboy_profile/', views.deliveryboy_profile, name='deliveryboy_profile'),
  path('edit_delivery_boy_profile/<int:delivery_boy_id>/', views.edit_delivery_boy_profile, name='edit_delivery_boy_profile'),
  path('view_allocated_work/', views.view_allocated_work, name='view_allocated_work'),
  path('deliveryboy_view_delivered/', views.deliveryboy_view_delivered, name='deliveryboy_view_delivered'),

  
  
  
  path('investor_home/',views.investor_home,name='investor_home'),
  path('investor_profile/',views.investor_profile),
  path('investor_edit_profile/',views.investor_edit_profile),
  path('investor_view_stations/',views.investor_view_stations),
  path('investor_view_stations1/',views.investor_view_stations1),
  path('investor_viewmore_stations/<int:id>/',views.investor_viewmore_stations),
  path('investor_view_stationdetails/<int:id>/',views.investor_view_stationdetails),
  path('station_viewmore/<int:id>/',views.station_viewmore),
  path('invest/<int:id>/',views.invest),
  path('invest_payment/<int:investment_id>/', views.invest_payment, name='invest_payment'),
  path('investor_investments/',views.investor_investments),
  path('investor_view_stocks/<int:station_id>/', views.investor_view_stocks, name='investor_view_stocks'),
  path('station_register1/',views.station_register1),
  path('delete_station/<int:station_id>/', views.delete_station, name='delete_station'),
  path('investor_request_partnership/<int:station_id>/', views.investor_request_partnership, name='investor_request_partnership'),
  path('investor_view_requests/', views.investor_view_requests, name='investor_view_requests'),

  # ---------------- AI: charging demand prediction ----------------
  path('station_demand_forecast/', views_ai.station_demand_forecast, name='station_demand_forecast'),
  path('user_best_time_to_charge/', views_ai.user_best_time_to_charge, name='user_best_time_to_charge'),
  path('admin_demand_model/', views_ai.demand_model_dashboard, name='demand_model_dashboard'),
   
   
]

from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL,
                          document_root=settings.STATIC_ROOT)

    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)