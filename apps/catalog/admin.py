from django.contrib import admin

from .models import Country, Level, Series, Subject

admin.site.register([Country, Level, Series, Subject])
