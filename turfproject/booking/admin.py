from django.contrib import admin
from .models import Booking, Profile

class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_phone', 'date', 'slot')  # slot instead of time

    def get_phone(self, obj):
        return obj.user.profile.phone
    get_phone.short_description = 'Phone'

admin.site.register(Booking, BookingAdmin)
admin.site.register(Profile)


