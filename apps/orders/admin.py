from django.contrib import admin

from apps.orders.models import Uzsakymas

# UzsakymoDalis / UzsakymoPaslauga turi sudėtinius pirminius raktus (DDL),
# Django admin jų nepalaiko.
admin.site.register(Uzsakymas)
