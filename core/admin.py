from django.contrib import admin

# Register your models here.
from core.models import Patient, DoctorTime, Appointment

admin.site.register(Patient)
admin.site.register(DoctorTime)
admin.site.register(Appointment)
