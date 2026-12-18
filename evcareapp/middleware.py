"""Role-based page protection.

Before this, every page could be opened by anyone who knew the URL, and the
session only stored an `id`. Because user, station, service centre, investor
and delivery IDs come from different tables, a user with id=1 could open
/station_home/ and act as station 1.

Login now also stores the role (`utype`) in the session, and this middleware
checks that the role matches the page being opened.
"""
from django.http import HttpResponse
from django.urls import Resolver404, resolve

PUBLIC_VIEWS = {
    'index', 'login', 'logout',
    'user_register', 'station_register', 'service_register', 'investor_register',
}

# Views whose name does not start with the role prefix.
EXTRA_VIEWS = {
    'user': {
        'add_to_cart', 'delete_cart', 'cart_product_payment', 'get_available_timeslots',
    },
    'station': {
        'add_station_costs', 'view_station_costs', 'get_timeslots',
        'update_current_year_investments',
    },
    'service': {
        'view_service_bookings', 'view_approved_bookings', 'delivery_status',
    },
    'admin': {
        'success_page', 'delivery_boys_list', 'delete_delivery_boy', 'update_delivery_boy',
        'view_closest_orders', 'demand_model_dashboard',
    },
    'investor': {
        'invest', 'invest_payment', 'station_viewmore', 'delete_station',
        'station_register1', 'view_station_costs', 'update_current_year_investments',
    },
    'delivery': {
        'deliveryboy_profile', 'edit_delivery_boy_profile', 'view_allocated_work',
        'delivery_status', 'delivery_status_success', 'deliveryboy_view_delivered',
    },
}

PREFIXES = {
    'user': ('user_',),
    'station': ('station_',),
    'service': ('service_',),
    'admin': ('admin_',),
    'investor': ('investor_',),
    'delivery': ('delivery_', 'deliveryboy_'),
}

# station_register1 starts with "station_" but is used by investors to add a station.
PREFIX_EXCEPTIONS = {'station_register1', 'station_viewmore'}


def allowed_roles(view_name):
    roles = set()
    for role, names in EXTRA_VIEWS.items():
        if view_name in names:
            roles.add(role)
    if view_name not in PREFIX_EXCEPTIONS:
        for role, prefixes in PREFIXES.items():
            if view_name.startswith(prefixes):
                roles.add(role)
    return roles


def _go_to_login(message):
    return HttpResponse(
        '<script>alert("%s");window.location="/login/";</script>' % message
    )


class RoleAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        path = request.path_info
        if path.startswith(('/static/', '/media/', '/admin/')):
            return None
        try:
            match = resolve(path)
        except Resolver404:
            return None
        if match.app_name or match.namespace:
            return None
        if not getattr(match.func, '__module__', '').startswith('evcareapp.views'):
            return None
        name = match.func.__name__
        if name in PUBLIC_VIEWS:
            return None

        utype = request.session.get('utype')
        if not utype or 'id' not in request.session:
            return _go_to_login('Please log in to continue.')

        roles = allowed_roles(name)
        # Pages that match no role rule stay available to any logged-in account.
        if roles and utype not in roles:
            return _go_to_login('You do not have access to this page. Please log in with the right account.')
        return None
