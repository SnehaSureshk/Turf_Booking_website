from rest_framework import serializers
from .models import Booking

class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ['id', 'user', 'date', 'time', 'phone']
        read_only_fields = ['user']

    def validate(self, data):
        if Booking.objects.filter(date=data['date'], time=data['time']).exists():
            raise serializers.ValidationError("Slot already booked")
        return data






