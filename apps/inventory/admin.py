from django.contrib import admin

from apps.inventory.models import DaliesPrognoze, Dalis

admin.site.register([Dalis, DaliesPrognoze])
