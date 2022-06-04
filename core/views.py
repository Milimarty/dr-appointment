import datetime

from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status
from rest_framework.mixins import CreateModelMixin, ListModelMixin, DestroyModelMixin, RetrieveModelMixin
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

# Create your views here.
from core.models import DoctorTime, Patient, Appointment
from core.serializer import DoctorTimeSerializer, AppointmentSerializer, CreateAppointment
from core.services import DoctorTimeService, AppointmentService


class DoctorTimeView(ListModelMixin, CreateModelMixin, GenericViewSet):
    permission_classes = [IsAuthenticated, IsAdminUser]
    serializer_class = DoctorTimeSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['date']

    def get_queryset(self):
        queryset = DoctorTime.objects.prefetch_related('appointments')
        if self.request.query_params.get('date') is None:
            return queryset.filter(Q(doctor=self.request.user) & Q(date=datetime.datetime.today()))

        return queryset.filter(doctor=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        doctor_time_service = DoctorTimeService(serializer=serializer)
        doctor_time_service.create_appointments_with_doctor_time()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class AppointmentView(RetrieveModelMixin, ListModelMixin, DestroyModelMixin, CreateModelMixin, GenericViewSet):
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['patient__phone_number']

    def get_permissions(self):
        if self.action == 'destroy':
            self.permission_classes = [IsAdminUser, IsAuthenticated]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action == 'create':
            return CreateAppointment
        return AppointmentSerializer

    def get_queryset(self):
        queryset = Appointment.objects.prefetch_related('patient')

        if self.request.query_params.get('patient__phone_number') is not None:
            if len(self.request.query_params.get('patient__phone_number')) > 0:
                return queryset.all()

        if self.action == 'retrieve':
            return queryset.all()

        if self.action == 'list':
            return queryset.filter(
                Q(doctor_time__date=datetime.datetime.today()) & Q(status=Appointment.PENDING_STATUS))

        return Appointment.objects.prefetch_related('patient').filter(doctor_time__doctor=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        appointment_service = AppointmentService(serializer=serializer)
        appointment_service.create_appointment_for_user()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def destroy(self, request, *args, **kwargs):

        instance = self.get_object()
        ap_obj = Patient.objects.filter(appointment=instance)

        if ap_obj:
            return Response(status=status.HTTP_406_NOT_ACCEPTABLE)

        instance.status = Appointment.CLOSED_STATUS
        instance.save()

        return Response(status=status.HTTP_204_NO_CONTENT)
