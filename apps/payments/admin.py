from django.contrib import admin

from .models import Plan, Subscription, Transaction

admin.site.register([Plan, Subscription, Transaction])
