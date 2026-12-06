from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, InternshipRequest


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ('username', 'email', 'student_id', 'faculty', 'is_staff', 'is_superuser')
    fieldsets = UserAdmin.fieldsets + (
        ('University Info', {'fields': ('student_id', 'faculty')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('University Info', {'fields': ('student_id', 'faculty')}),
    )


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ('student', 'company_name', 'position', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('student__username', 'company_name', 'position')