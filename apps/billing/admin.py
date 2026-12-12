from django.contrib import admin

from apps.billing.models import Mokejimas, Saskaita

admin.site.register([Saskaita, Mokejimas])
