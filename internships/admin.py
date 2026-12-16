from django.contrib import admin
from .models import InternshipRequest


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'position', 'student', 'start_date', 'end_date', 'status')
    list_filter = ('status',)