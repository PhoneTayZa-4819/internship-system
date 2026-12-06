from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.views.decorators.http import require_POST
from .forms import CustomUserCreationForm, InternshipRequestForm
from .models import CustomUser, InternshipRequest


def get_user_role(user):
    if user.is_superuser or user.groups.filter(name='Admin').exists():
        return 'Admin'
    if user.groups.filter(name='Lecturer').exists():
        return 'Lecturer'
    if user.groups.filter(name='Student').exists():
        return 'Student'
    return 'Unassigned'


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            messages.success(request, f"Account created for {user.username}! Please log in.")
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile(request):
    context = {
        'user': request.user,
        'role': get_user_role(request.user),
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def dashboard(request):
    role = get_user_role(request.user)
    context = {
        'user': request.user,
        'role': role,
        'is_student': request.user.groups.filter(name='Student').exists(),
        'is_lecturer': request.user.groups.filter(name='Lecturer').exists(),
        'is_admin': request.user.is_superuser or request.user.groups.filter(name='Admin').exists(),
    }

    if context['is_student']:
        context['my_requests'] = InternshipRequest.objects.filter(
            student=request.user
        ).order_by('-created_at')

    if context['is_lecturer'] or context['is_admin']:
        context['review_queue'] = InternshipRequest.objects.select_related(
            'student'
        ).order_by('-created_at')

    if context['is_admin']:
        context['all_users'] = CustomUser.objects.prefetch_related('groups').order_by('id')

    return render(request, 'accounts/dashboard.html', context)


@login_required
def create_internship_request(request):
    if not (request.user.groups.filter(name='Student').exists() or request.user.is_superuser):
        raise PermissionDenied

    if request.method == 'POST':
        form = InternshipRequestForm(request.POST)
        if form.is_valid():
            internship_req = form.save(commit=False)
            internship_req.student = request.user
            internship_req.save()
            messages.success(request, "Internship request submitted successfully.")
            return redirect('dashboard')
    else:
        form = InternshipRequestForm()
    return render(request, 'accounts/create_request.html', {'form': form})


@login_required
@require_POST
def update_request_status(request, pk, action):
    is_authorized = (
        request.user.groups.filter(name='Lecturer').exists()
        or request.user.groups.filter(name='Admin').exists()
        or request.user.is_superuser
    )
    if not is_authorized:
        raise PermissionDenied

    internship_req = get_object_or_404(InternshipRequest, pk=pk)
    if action == 'approve':
        internship_req.status = 'Approved'
        internship_req.save()
        messages.success(request, f"Approved request for {internship_req.student.username}.")
    elif action == 'reject':
        internship_req.status = 'Rejected'
        internship_req.save()
        messages.warning(request, f"Rejected request for {internship_req.student.username}.")

    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))


@login_required
def lecturer_dashboard(request):
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied
    review_queue = InternshipRequest.objects.select_related('student').order_by('-created_at')
    return render(request, 'accounts/lecturer_dashboard.html', {'review_queue': review_queue})