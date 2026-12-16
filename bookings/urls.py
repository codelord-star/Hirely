from django.urls import path

from .views import (
    BookingListCreateView,
    ProviderBookingListView,
    BookingDetailView,
    AcceptBookingView,
    RejectBookingView,
    RequestRescheduleBookingView,
    AcceptRescheduleBookingView,
    CustomerCounterProposalView
)

urlpatterns = [
    path('', BookingListCreateView.as_view(), name='booking-list-create'),
    path('provider/', ProviderBookingListView.as_view(), name='provider-bookings'),
    path('<int:pk>/', BookingDetailView.as_view(), name='booking-detail'),
    path('<int:pk>/accept/', AcceptBookingView.as_view(), name='accept-booking'),
    path('<int:pk>/reject/', RejectBookingView.as_view(), name='reject-booking'),
    path('<int:pk>/request-reschedule/', RequestRescheduleBookingView.as_view(), name='request-reschedule-booking'),
    path('<int:pk>/accept-reschedule/', AcceptRescheduleBookingView.as_view(), name='accept-reschedule-booking'),
    path('<int:pk>/counter-propose/', CustomerCounterProposalView.as_view(), name='customer-counter-proposal'),
]