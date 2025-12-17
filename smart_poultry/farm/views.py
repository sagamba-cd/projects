from django.shortcuts import render, redirect, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from .forms import SignUpForm, LoginForm, CustomUserCreationForm
from .models import Profile, Report, Message, FeedRecord
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import ProfileSerializer, ReportSerializer, MessageSerializer
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.contrib.auth import get_user_model 
from django.contrib import messages
from django.db.models import Q


User = get_user_model()

# ------------------ General Views ------------------

def home(request):
    return render(request, 'home.html')

def register(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.first_name = form.cleaned_data.get('first_name')
            user.last_name = form.cleaned_data.get('last_name')
            user.save()

            # Save extra profile details
            Profile.objects.create(
                user=user,
                telephone=form.cleaned_data.get('telephone'),
                location=form.cleaned_data.get('location'),
                poultry_size=form.cleaned_data.get('poultry_size'),
                role=form.cleaned_data.get('role')
            )

            login(request, user)
            return redirect('role_redirect')
    else:
        form = SignUpForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user_obj = User.objects.filter(email=email).first()
            if user_obj:
                user = authenticate(request, username=user_obj.username, password=password)
                if user:
                    login(request, user)
                    role = user.role
                    if role == 'farmer':
                        return redirect('farmer_dashboard')
                    elif role == 'advisor':
                        return redirect('advisor_dashboard')
                    elif role == 'admin':
                        return redirect('admin_dashboard')
                    else:
                        return redirect('home')
                else:
                    form.add_error(None, "Invalid password")
            else:
                form.add_error('email', "User with this email does not exist")
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

# ------------------ Role Redirect ------------------

@login_required
def role_redirect(request):
    role = request.user.role
    if role == 'farmer':
        return redirect('farmer_dashboard')
    elif role == 'advisor':
        return redirect('advisor_dashboard')
    elif role == 'admin':
        return redirect('admin_dashboard')
    return redirect('home')

# ------------------ Dashboards ------------------

@login_required
def farmer_dashboard(request):
    return render(request, 'farmer_dashboard.html')

@login_required
def advisor_dashboard(request):
    if request.user.role != 'advisor':
        return redirect('home')
    messages = Message.objects.filter(receiver=request.user).select_related('sender')
    farmer_ids = messages.values_list('sender_id', flat=True).distinct()
    farmers = Profile.objects.filter(user_id__in=farmer_ids).select_related('user')
    pending_count = messages.filter(reply__isnull=True).count()
    return render(request, 'advisor_dashboard.html', {
        'farmers': farmers,
        'messages': messages,
        'pending_count': pending_count,
    })

from farm.models import Profile

def admin_dashboard(request):
    valid_profiles = Profile.objects.select_related('user').filter(user__isnull=False)

    context = {
        'users': valid_profiles,
        'total_users': valid_profiles.count(),
        'advisors_count': valid_profiles.filter(user__role='advisor').count(),
        'farmers_count': valid_profiles.filter(user__role='farmer').count(),
        'admins_count': valid_profiles.filter(user__role='admin').count(),

    }

    return render(request, 'admin_dashboard.html', context)
    query = request.GET.get('q', '') 
    profiles = Profile.objects.select_related('user')
    if query:
        profiles = profiles.filter(
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(telephone__icontains=query) |
            Q(location__icontains=query)
        )
    return render(request, 'admin_dashboard.html', { 'profiles': profiles, 'query': query, })

# ------------------ Farmer Pages ------------------

@login_required
def environment_monitoring(request):
    return render(request, 'environment_monitoring.html')

@login_required
def flock_metrics(request):
    total_birds = 250
    mortality_rate = 1.2
    farmer_messages = Message.objects.filter(sender=request.user)
    total_treatments = farmer_messages.count()
    last_treatment = farmer_messages.order_by('-timestamp').first()
    return render(request, 'flock_metrics.html', {
        'total_birds': total_birds,
        'mortality_rate': mortality_rate,
        'total_treatments': total_treatments,
        'last_treatment': last_treatment,
    })

@login_required
def treatment_tracker(request):
    advisors = Profile.objects.filter(user__role='advisor').select_related('user')
    farmer_messages = Message.objects.filter(sender=request.user).order_by('-timestamp')
    reply_count = farmer_messages.filter(reply__isnull=False).count()
    success_message = None

    if request.method == 'POST':
        symptoms = request.POST.get('symptoms')
        affected_birds = request.POST.get('affected_birds')
        date_reported = request.POST.get('date_reported')
        advisor_id = request.POST.get('advisor_id')
        advisor = User.objects.get(id=advisor_id)

        Message.objects.create(
            sender=request.user,
            receiver=advisor,
            symptoms=symptoms,
            affected_birds=affected_birds,
            date_reported=date_reported
        )

        success_message = f"Your report was sent to {advisor.get_full_name()} successfully."

    return render(request, 'treatment_tracker.html', {
        'advisors': advisors,
        'farmer_messages': farmer_messages,
        'success_message': success_message,
        'reply_count': reply_count
    })

@login_required
def reports_dashboard(request):
    return render(request, 'reports_dashboard.html')

# ------------------ Messaging ------------------

@login_required
def send_message(request, advisor_id):
    advisor = User.objects.get(id=advisor_id)
    if request.method == 'POST':
        content = request.POST.get('content')
        Message.objects.create(sender=request.user, receiver=advisor, content=content)
        return redirect('farmer_dashboard')
    return render(request, 'send_message.html', {'advisor': advisor})

@login_required
def reply_message(request, message_id):
    if request.user.role != 'advisor':
        return redirect('home')
    msg = Message.objects.get(id=message_id, receiver=request.user)
    if request.method == 'POST':
        reply_text = request.POST.get('reply')
        msg.reply = reply_text
        msg.save()
        return redirect('advisor_dashboard')
    return render(request, 'reply_message.html', {'message': msg})

# ------------------ Advisor Sub-Pages ------------------

@login_required
def advisor_reports(request):
    if request.user.role != 'advisor':
        return redirect('home')
    reports = Report.objects.filter(advisor=request.user).order_by('-date')
    return render(request, 'advisor_reports.html', {'reports': reports})

@login_required
def advisor_farmers(request):
    if request.user.role != 'advisor':
        return redirect('home')
    messages = Message.objects.filter(receiver=request.user).select_related('sender')
    farmer_ids = messages.values_list('sender_id', flat=True).distinct()
    farmers = Profile.objects.filter(user_id__in=farmer_ids).select_related('user')
    return render(request, 'advisor_farmers.html', {'farmers': farmers})

# ------------------ API Endpoints ------------------

@api_view(['GET'])
def farmer_list(request):
    farmers = Profile.objects.filter(user__role='farmer')
    serializer = ProfileSerializer(farmers, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def user_count(request):
    data = {
        "total_users": Profile.objects.count(),
        "farmers": Profile.objects.filter(user__role='farmer').count(),
        "advisors": Profile.objects.filter(user__role='advisor').count(),
        "admins": Profile.objects.filter(user__role='admin').count(),
    }
    return Response(data)

@api_view(['GET'])
def report_list(request):
    reports = Report.objects.filter(advisor=request.user)
    serializer = ReportSerializer(reports, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def message_list(request):
    if request.user.role == 'advisor':
        messages = Message.objects.filter(receiver=request.user).select_related('sender')
    else:
        messages = Message.objects.filter(sender=request.user).select_related('receiver')
    serializer = MessageSerializer(messages, many=True)
    return Response(serializer.data)

# ------------------ PDF Export ------------------

@login_required
def full_report_pdf(request):
    total_birds = 250
    mortality_rate = 1.2
    farmer_messages = Message.objects.filter(sender=request.user).order_by('-timestamp')
    feed_records = FeedRecord.objects.filter(farmer=request.user).order_by('-date')
    reports = Report.objects.filter(farmer=request.user).order_by('-date')

    template = get_template('full_report_pdf.html')
    html = template.render({
        'farmer': request.user,
        'total_birds': total_birds,
        'mortality_rate': mortality_rate,
        'farmer_messages': farmer_messages,
        'feed_records': feed_records,
        'reports': reports,
    })

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="full_report.pdf"'
    pisa_status = pisa.CreatePDF(html, dest=response)

    # Handle errors
    if pisa_status.err:
        return HttpResponse("Error generating PDF", status=500)

    return response
def user_detail(request, user_id):
    user = get_object_or_404(User, id=user_id) 
    return render(request, 'user_detail.html', {'user': user})
# Edit user
def user_edit(request, user_id):
    user = get_object_or_404(User, id=user_id) 
    if request.method == 'POST':
         user.email = request.POST.get('email')
         user.first_name = request.POST.get('first_name') 
         user.last_name = request.POST.get('last_name')
         user.role = request.POST.get('role') # assuming role is on User
         user.save() 
         messages.success(request, "User updated successfully.")
         return redirect('admin_dashboard') 
    return render(request, 'user_edit.html', {'user': user})
def user_delete(request, user_id):
    user = get_object_or_404(User, id=user_id) 
    if request.method == 'POST':
         user.delete()
         messages.success(request, "User deleted successfully.") 
         return redirect('admin_dashboard') 
    return render(request, 'user_confirm_delete.html', {'user': user})
def user_reset_password(request, user_id):
    user = get_object_or_404(User, id=user_id) 
    if request.method == 'POST': 
        new_password = request.POST.get('new_password') 
        user.set_password(new_password)
        user.save() 
        messages.success(request, "Password reset successfully.") 
        return redirect('admin_dashboard')
    return render(request, 'user_reset_password.html', {'user': user})
def user_add(request):
    # Logic to create a new user
    if request.method == 'POST':
        # handle form submission
        pass
    return render(request, 'user_add.html')
@login_required
def advisor_reports(request):
    if request.user.role != 'advisor':
        return redirect('home')

    # Get all messages sent to this advisor
    messages_qs = Message.objects.filter(receiver=request.user).select_related('sender')

    # Collect farmer profiles for those senders
    farmer_ids = messages_qs.values_list('sender_id', flat=True).distinct()
    farmers = Profile.objects.filter(user_id__in=farmer_ids).select_related('user')

    # Build context with farmers + their messages
    farmer_reports = []
    for farmer in farmers:
        farmer_messages = messages_qs.filter(sender=farmer.user).order_by('-timestamp')
        farmer_reports.append({
            'farmer': farmer,
            'messages': farmer_messages,
        })

    return render(request, 'advisor_reports.html', {
        'advisor': request.user,
        'farmer_reports': farmer_reports,
    })
@login_required
def advisor_report_pdf(request):
    if request.user.role != 'advisor':
        return redirect('home')

    messages_qs = Message.objects.filter(receiver=request.user).select_related('sender')
    farmer_ids = messages_qs.values_list('sender_id', flat=True).distinct()
    farmers = Profile.objects.filter(user_id__in=farmer_ids).select_related('user')

    farmer_reports = []
    for farmer in farmers:
        farmer_messages = messages_qs.filter(sender=farmer.user).order_by('-timestamp')
        farmer_reports.append({'farmer': farmer, 'messages': farmer_messages})

    template = get_template('advisor_report_pdf.html')
    html = template.render({'advisor': request.user, 'farmer_reports': farmer_reports})

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="advisor_report.pdf"'
    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse("Error generating PDF", status=500)
    return response
