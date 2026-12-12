from django.contrib import admin

from apps.orders.models import Uzsakymas, UzsakymoDalis

admin.site.register([Uzsakymas, UzsakymoDalis])
