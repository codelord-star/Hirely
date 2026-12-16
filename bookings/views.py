from django.shortcuts import render, get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework import serializers

from django.utils import timezone

from .models import Booking

from .serializers import BookingProposalSerializer, BookingSerializer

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
                {"error" : "Only pending bookings can be accepted."},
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


class RejectBookingView(APIView):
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
                {"error" : "You cannot reject this booking."},
                status=status.HTTP_403_FORBIDDEN
            )

        if booking.status != Booking.Status.PENDING:
            return Response(
                {"error" : "Only pending bookings can be rejected."},
                status=status.HTTP_400_BAD_REQUEST
            )

        rejection_reason = (
            request.data.get('rejection_reason')
            or 'Reason was not provided.'
        )

        booking.status = Booking.Status.REJECTED
        booking.rejection_reason = rejection_reason

        booking.save(update_fields=['status', 'rejection_reason'])
        return Response(
            {
                "message" : "Booking rejected successfully.",
                "booking" : BookingSerializer(booking).data
            },
            status=status.HTTP_200_OK
        )


class RequestRescheduleBookingView(APIView):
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
                {"error" : "You cannot request to reschedule this booking."},
                status=status.HTTP_403_FORBIDDEN
            )

        if booking.status not in [Booking.Status.PENDING, Booking.Status.ACCEPTED]:
            return Response(
                {"error" : "Only pending or accepted bookings can be rescheduled."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        proposal_serializer = BookingProposalSerializer(data=request.data)
        proposal_serializer.is_valid(raise_exception=True)

        proposed_date = proposal_serializer.validated_data['proposed_date']
        proposed_time = proposal_serializer.validated_data['proposed_time']

        booking.proposed_date = proposed_date
        booking.proposed_time = proposed_time
        booking.proposed_by = Booking.PROPOSED_BY.PROVIDER
        booking.status = Booking.Status.RESCHEDULE_REQUESTED

        booking.save(update_fields=['proposed_date', 'proposed_time', 'proposed_by', 'status'])
        return Response(
            {
                "message" : "Booking reschedule requested successfully.",
                "booking" : BookingSerializer(booking).data
            },
            status=status.HTTP_200_OK
        )


class AcceptRescheduleBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        if not hasattr(request.user, 'customer_profile'):
            return Response(
                {"error" : "You do not have a customer profile."},
                status=status.HTTP_403_FORBIDDEN
            )

        booking = get_object_or_404(Booking, pk=pk)

        is_customer = booking.customer == request.user.customer_profile

        if not is_customer:
            return Response(
                {"error" : "You are not the owner of this booking."},
                status=status.HTTP_403_FORBIDDEN
            )

        if booking.status != Booking.Status.RESCHEDULE_REQUESTED:
            return Response(
                {"error" : "You can only accept bookings that have been requested for rescheduling."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if booking.proposed_by != Booking.PROPOSED_BY.PROVIDER:
            return Response(
                {"error" : "You cannot accept your own counterproposal."},
                status=status.HTTP_400_BAD_REQUEST
            )

        booking.booking_date = booking.proposed_date
        booking.booking_time = booking.proposed_time

        booking.proposed_date = None
        booking.proposed_time = None
        booking.proposed_by = None
        booking.status = Booking.Status.ACCEPTED

        booking.save(update_fields=['booking_date', 'booking_time', 'proposed_date', 'proposed_time', 'proposed_by', 'status'])
        return Response(
            {
                "message" : "Booking reschedule accepted successfully.",
                "booking" : BookingSerializer(booking).data
            },
            status=status.HTTP_200_OK
        )


class CustomerCounterProposalView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        if not hasattr(request.user, 'customer_profile'):
            return Response(
                {"error" : "You do not have a customer profile."},
                status=status.HTTP_403_FORBIDDEN
            )

        booking = get_object_or_404(Booking, pk=pk)

        is_customer = booking.customer == request.user.customer_profile

        if not is_customer:
            return Response(
                {"error" : "You are not the owner of this booking."},
                status=status.HTTP_403_FORBIDDEN
            )

        if booking.status != Booking.Status.RESCHEDULE_REQUESTED:
            return Response(
                {"error" : "You can only counter propose bookings that have been requested for rescheduling."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if booking.proposed_by != Booking.PROPOSED_BY.PROVIDER:
            return Response(
                {"error" : "You cannot counter propose your own proposal."},
                status=status.HTTP_400_BAD_REQUEST
            )

        proposal_serializer = BookingProposalSerializer(data=request.data)
        proposal_serializer.is_valid(raise_exception=True)
        
        proposed_date = proposal_serializer.validated_data['proposed_date']
        proposed_time = proposal_serializer.validated_data['proposed_time']
        
        booking.proposed_date = proposed_date
        booking.proposed_time = proposed_time
        booking.proposed_by = Booking.PROPOSED_BY.CUSTOMER
        booking.status = Booking.Status.PENDING

        booking.save(update_fields=['proposed_date', 'proposed_time', 'proposed_by', 'status'])
        return Response(
            {
                "message" : "Booking counter proposal created successfully.",
                "booking" : BookingSerializer(booking).data
            },
            status=status.HTTP_200_OK
        )


