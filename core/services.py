from datetime import timedelta, datetime

from rest_framework import status

from core.models import Appointment
from core.serializer import DoctorTimeSerializer, CreateAppointment
from utils.exceptions.api_exception import ApiRequestException
from django.shortcuts import get_object_or_404


class DoctorTimeService:

    def __init__(self, serializer: DoctorTimeSerializer):
        serializer.is_valid(raise_exception=True)
        self.data = serializer.validated_data
        self.serializer = serializer

    def create_appointments_with_doctor_time(self):

        """Check if doctor enters an end date that is sooner than start date or not """
        if self.data.get('end_time') <= self.data.get('start_time'):
            # TODO SET appropriate ERROR
            raise ApiRequestException(ApiRequestException.ExceptionEnum.END_TIME_IS_BIGGER_THAN_START_TIME)
        self.serializer.save()
        instance = self.serializer.instance

        """Create List Of appointment between start_time and end_time"""
        appointment_list = []

        appointment_time = datetime.combine(instance.date, instance.start_time)
        time_check = datetime.combine(instance.date, instance.start_time)
        end_time = datetime.combine(instance.date, instance.end_time)
        while True:
            time_check = appointment_time + timedelta(minutes=30)

            if time_check.time() > end_time.time():
                break
            else:
                appointment_list.append(Appointment(appointment_date=appointment_time, doctor_time=instance))
                appointment_time = appointment_time + timedelta(minutes=30)

        """Save created appointment to database"""
        Appointment.objects.bulk_create(appointment_list)

        return instance


class AppointmentService:

    def __init__(self, serializer: CreateAppointment):
        serializer.is_valid(raise_exception=True)
        self.data = serializer.validated_data
        self.serializer = serializer

    def create_appointment_for_user(self):
        """check the appointment is exists or not"""
        ap_db = get_object_or_404(Appointment, pk=self.data.get("appointment").id)

        if ap_db.status == Appointment.RESERVED_STATUS:
            raise ApiRequestException(ApiRequestException.ExceptionEnum.APPOINTMENT_ALREADY_TAKEN,
                                      status_code=status.HTTP_409_CONFLICT)

        if ap_db.status == Appointment.CLOSED_STATUS:
            raise ApiRequestException(status_code=status.HTTP_404_NOT_FOUND)

        ap_db.status = Appointment.RESERVED_STATUS
        ap_db.reserved_date = datetime.now()
        ap_db.save()
        self.serializer.save()

        return self.serializer.instance
