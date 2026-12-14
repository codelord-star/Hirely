from django.shortcuts import render, get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from .models import Booking

from .serializers import BookingSerializer

# Create your views here.
class BookingListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if not hasattr(request.user, 'customer_profile'):
            return Response(
                {"error": "You do not have a customer profile."},
                status=status.HTTP_403_FORBIDDEN
            )

        # customer = request.user.customer_profile
        # the line removed because the customer is already set in the serializer's create method...
        serializer = BookingSerializer(data=request.data, context={'request': request}) # comment added to explain why we pass the request in the context; this is so that we can access the request in the serializer's create method and set the customer automatically based on the logged-in user.
        if serializer.is_valid():
            serializer.save() # ...hence we can just call save() without passing the customer explicitly; save(customer=customer)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        if not hasattr(request.user, 'customer_profile'):
            return Response(
                {"error": "You do not have a customer profile."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        customer = request.user.customer_profile
        bookings = customer.bookings.all()
        serializer = BookingSerializer(bookings, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class ProviderBookingListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not hasattr(request.user, 'provider_profile'):
            return Response(
                {"error": "You do not have a provider profile."},
                status=status.HTTP_403_FORBIDDEN
            )

        bookings = Booking.objects.filter(service__provider=request.user.provider_profile)
        serializer = BookingSerializer(bookings, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class BookingDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        if not hasattr(request.user, 'customer_profile') and not hasattr(request.user, 'provider_profile'):
            return Response(
                {"error": "You do not have a customer or provider profile."},
                status=status.HTTP_403_FORBIDDEN
            )

        booking = get_object_or_404(Booking, pk=pk)

        is_customer = (
            hasattr(request.user, 'customer_profile') and
            booking.customer == request.user.customer_profile
        )
        is_provider = (
            hasattr(request.user, 'provider_profile') and
            booking.service.provider == request.user.provider_profile
        )

        if not is_customer and not is_provider:
            return Response(
                {"error" : "Booking not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = BookingSerializer(booking)
        return Response(serializer.data, status=status.HTTP_200_OK)


# class BookingUpdateView(APIView):

class AcceptBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        if not hasattr(request.user, 'provider_profile'):
            return Response(
                {"error" : "You do not have a provider profile."},
                status=status.HTTP_403_FORBIDDEN
            )

        booking = get_object_or_404(Booking, pk=pk)

        is_provider = booking.service.provider == request.user.provider_profile

        if not is_provider:
            return Response(
                {"error" : "You cannot accept this booking."},
                status=status.HTTP_403_FORBIDDEN
            )

        if booking.status != Booking.Status.PENDING:
            return Response(
                {"error" : "This booking is not PENDING."},
                status=status.HTTP_400_BAD_REQUEST
            )

        booking.status = Booking.Status.ACCEPTED

        booking.save(update_fields=['status'])
        return Response(
            {
                "message" : "Booking accepted successfully.",
                "booking" : BookingSerializer(booking).data
            },
            status=status.HTTP_200_OK
        )
