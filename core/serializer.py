from datetime import date

from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from core.models import DoctorTime, Appointment, Patient


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ["id", "name", "phone_number"]


class DoctorTimeAppointmentSerializer(serializers.ModelSerializer):
    patient = PatientSerializer(read_only=True)

    class Meta:
        model = Appointment
        fields = ["id", "appointment_date", "reserved_date", "status", "patient"]


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ["id", "appointment_date", "reserved_date", "status"]


class CreateAppointment(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ["id", "name", "phone_number", "appointment"]
        extra_kwargs = {
            'appointment': {'write_only': True}
        }


class DoctorTimeSerializer(serializers.ModelSerializer):
    appointments = DoctorTimeAppointmentSerializer(many=True, read_only=True)

    def save(self, **kwargs):
        self.validated_data['doctor'] = self.context['request'].user
        return super().save(**kwargs)

    def validate(self, data):
        if data.get('date') is None:
            data['date'] = date.today()
        db_obj = DoctorTime.objects.filter(date=data.get('date'))
        if db_obj:
            # TODO CHANGE ERROR TYPE
            raise ValidationError(detail={'date': 'This date is already exist'})
        return data

    class Meta:
        model = DoctorTime
        fields = ["id", "start_time", "end_time", "date", "appointments"]
