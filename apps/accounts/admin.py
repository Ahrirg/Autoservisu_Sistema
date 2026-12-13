from django.contrib import admin

from apps.accounts.models import Klientas, Meistras, Vadybininkas

# Django /admin/ – tik kūrėjų įrankis (settings.ADMIN_NAUDOTOJAI)
admin.site.register([Klientas, Vadybininkas, Meistras])
