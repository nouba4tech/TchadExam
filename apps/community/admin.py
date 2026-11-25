from django.contrib import admin

from .models import Comment, Favorite, Report

admin.site.register([Favorite, Comment, Report])
