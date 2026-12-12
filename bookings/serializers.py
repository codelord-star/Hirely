from rest_framework import serializers

from .models import Booking

from django.utils import timezone

class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = '__all__'
        read_only_fields = [
            'customer',
            'status',
            'proposed_date',
            'proposed_time',
            'customer_cancellation_reason',
            'provider_cancellation_reason',
            'booked_price',
            'booked_pricing_type',
            'created_at',
            'updated_at'
        ]

    def create(self, validated_data):
        request = self.context['request']

        customer = request.user.customer_profile
        service = validated_data['service']

        validated_data['customer'] = customer
        validated_data['booked_price'] = service.price_ksh
        validated_data['booked_pricing_type'] = service.pricing_type

        return super().create(validated_data)

    def validate_service(self, value):
        if not value.is_available:
            raise serializers.ValidationError(
                "This service is currently unavailable."
            )

        return value

    def validate(self, attrs):
        today = timezone.localdate()
        now = timezone.localtime().time()

        booking_date = attrs.get('booking_date')
        booking_time = attrs.get('booking_time')

        if booking_date < today:
            raise serializers.ValidationError(
                "Booking date cannot be in the past."
            )

        if booking_date == today:
            if booking_time <= now:
                raise serializers.ValidationError(
                    "Booking time must be in the future."
                )

        return attrs


class BookingProposalSerializer(serializers.ModelSerializer):
    proposed_date = serializers.DateField(required=False, allow_null=True)
    proposed_time = serializers.TimeField(required=False, allow_null=True)

    class Meta:
        model = Booking
        fields = [
            'proposed_date',
            'proposed_time'
        ]
    # requires the provider set both date and time during proposal
    def validate(self, attrs):
        today = timezone.localdate()
        now = timezone.localtime().time()
        
        proposed_date = attrs.get('proposed_date')
        proposed_time = attrs.get('proposed_time')

        if (proposed_date is None) != (proposed_time is None):
            raise serializers.ValidationError(
                "Both proposed date and time must be provided."
            )

        if proposed_date is not None and proposed_time is not None:
            if proposed_date < today:
                raise serializers.ValidationError(
                    "The proposed date cannot be in the past."
                )
            
            if proposed_date == today:
                if proposed_time <= now:
                    raise serializers.ValidationError(
                        "The proposed time must be in the future."
                    )

        return attrs

