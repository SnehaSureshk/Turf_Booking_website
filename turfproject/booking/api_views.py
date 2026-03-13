from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.decorators import login_required
from .models import Booking
from .serializers import BookingSerializer

@api_view(['GET'])
def booked_slots(request):
    date = request.GET.get('date')
    if not date:
        return Response({"error": "date is required"}, status=status.HTTP_400_BAD_REQUEST)

    slots = Booking.objects.filter(date=date).values_list('time', flat=True)
    slots = [t.strftime('%H:%M') for t in slots]
    return Response(slots)


@api_view(['POST'])
@login_required
def create_booking(request):
    data = request.data.copy()
    data['user'] = request.user.id
    serializer = BookingSerializer(data=data)

    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Booking successful"}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
