from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import InternshipRequest

User = get_user_model()


class StudentSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['username', 'email', 'role']

    def get_role(self, obj):
        group = obj.groups.first()
        if group:
            return group.name
        if obj.is_superuser:
            return 'Admin'
        if obj.is_staff:
            return 'Staff'
        return 'Student'


class InternshipRequestSerializer(serializers.ModelSerializer):
    student = StudentSerializer(read_only=True)

    class Meta:
        model = InternshipRequest
        fields = [
            'id',
            'student',
            'company_name',
            'position',
            'start_date',
            'end_date',
            'status',
            'created_at',
        ]
        read_only_fields = ['id', 'student', 'status', 'created_at']

    def validate(self, data):
        start_date = data.get('start_date')
        end_date = data.get('end_date')

        if self.instance:
            start_date = start_date or self.instance.start_date
            end_date = end_date or self.instance.end_date

        if start_date and end_date and start_date >= end_date:
            raise serializers.ValidationError({
                'end_date': 'End date must be strictly later than start date.'
            })

        return data