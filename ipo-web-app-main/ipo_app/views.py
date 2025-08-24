from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.db.models import F
from django.core.paginator import Paginator
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import IPO
from .serializers import IPOSerializer
from .forms import IPOForm, LoginForm, RegisterForm


# ----------------------------
# Public Views
# ----------------------------

def home(request):
    ipos = IPO.objects.all()
    search = request.GET.get('search')
    status = request.GET.get('status')

    if search:
        ipos = ipos.filter(company_name__icontains=search)
    if status:
        ipos = ipos.filter(status=status)

    return render(request, 'home.html', {'ipos': ipos})


def ipo_detail(request, pk):
    ipo = get_object_or_404(IPO, pk=pk)
    return render(request, 'ipo_app/ipo_detail.html', {'ipo': ipo})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ipo_api_view(request):
    ipos = IPO.objects.all()
    serializer = IPOSerializer(ipos, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ipo_detail_api(request, pk):
    try:
        ipo = IPO.objects.get(pk=pk)
    except IPO.DoesNotExist:
        return Response({'error': 'IPO not found'}, status=404)
    serializer = IPOSerializer(ipo)
    return Response(serializer.data)


def upcoming_ipos(request):
    ipos = IPO.objects.filter(status='upcoming').order_by('open_date')
    query = request.GET.get('search')
    if query:
        ipos = ipos.filter(company_name__icontains=query)

    return render(request, 'ipo_app/upcoming_ipos.html', {'ipos': ipos, 'query': query})


# ----------------------------
# Admin Views
# ----------------------------


@login_required(login_url='/dashboard/login/')
def admin_dashboard(request):
    total_ipos = IPO.objects.count()
    upcoming_ipos_count = IPO.objects.filter(status='upcoming').count()
    listed_ipos_count = IPO.objects.filter(status='listed').count()
    ongoing_ipos_count = IPO.objects.filter(status='ongoing').count()

    ipos_in_loss = IPO.objects.filter(status='listed', listing_price__lt=F('ipo_price')).count()
    ipos_in_gain = IPO.objects.filter(status='listed', listing_price__gt=F('ipo_price')).count()

    return render(request, 'admin/dashboard.html', {
        'total_ipos': total_ipos,
        'upcoming_ipos': upcoming_ipos_count,
        'listed_ipos': listed_ipos_count,
        'ongoing_ipos': ongoing_ipos_count,
        'ipos_in_loss': ipos_in_loss,
        'ipos_in_gain': ipos_in_gain,
    })


@login_required(login_url='/dashboard/login/')
def add_ipo_view(request):
    form = IPOForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'IPO added successfully')
        return redirect('admin-dashboard')
    return render(request, 'admin/add_ipo.html', {'form': form})


@login_required(login_url='/dashboard/login/')
def ipo_table_view(request):
    filter_type = request.GET.get('filter')
    status = request.GET.get('status')
    search_query = request.GET.get('search')

    if filter_type == 'gain':
        ipos = IPO.objects.filter(status='listed', listing_price__gt=F('ipo_price')).order_by('-open_date')
        page_title = "IPOs in Gain"
    elif filter_type == 'loss':
        ipos = IPO.objects.filter(status='listed', listing_price__lt=F('ipo_price')).order_by('-open_date')
        page_title = "IPOs in Loss"
    elif status == 'upcoming':
        ipos = IPO.objects.filter(status='upcoming').order_by('-open_date')
        page_title = "Upcoming IPOs"
    elif status == 'listed':
        ipos = IPO.objects.filter(status='listed').order_by('-open_date')
        page_title = "Listed IPOs"
    else:
        ipos = IPO.objects.all().order_by('-open_date')
        page_title = "All IPOs"

    if search_query:
        ipos = ipos.filter(company_name__icontains=search_query)

    paginator = Paginator(ipos, 10)
    page = request.GET.get('page')
    ipos = paginator.get_page(page)

    return render(request, 'admin/ipo_table.html', {
        'ipos': ipos,
        'page_title': page_title,
        'search_query': search_query,
    })


@login_required(login_url='/dashboard/login/')
def edit_ipo_view(request, pk):
    ipo = get_object_or_404(IPO, pk=pk)
    if request.method == 'POST':
        form = IPOForm(request.POST, request.FILES, instance=ipo)
        if form.is_valid():
            form.save()
            messages.success(request, 'IPO updated successfully')
            return redirect('ipo-table')
        else:
            messages.error(request, 'Form is invalid. Please correct the errors.')
    else:
        form = IPOForm(instance=ipo)
    return render(request, 'admin/edit_ipo.html', {'form': form, 'ipo': ipo})


@login_required(login_url='/dashboard/login/')
def delete_ipo_view(request, pk):
    ipo = get_object_or_404(IPO, pk=pk)
    if request.method == 'POST':
        ipo.delete()
        messages.warning(request, 'IPO deleted')
        return redirect('ipo-table')
    return render(request, 'admin/delete_confirm.html', {'ipo': ipo})


@login_required(login_url='/dashboard/login/')
def account_profile_view(request):
    return render(request, 'admin/account_profile.html')


@login_required(login_url='/dashboard/login/')
def settings_view(request):
    return render(request, 'admin/settings.html')


@login_required(login_url='/dashboard/login/')
def api_manager_view(request):
    return render(request, 'admin/api_manager.html')


@login_required(login_url='/dashboard/login/')
def help_view(request):
    return render(request, 'admin/help.html')


@login_required(login_url='/dashboard/login/')
def register_ipo_view(request):
    if request.method == 'POST':
        form = IPOForm(request.POST or None, request.FILES or None)
        if form.is_valid():
            form.save()
            messages.success(request, 'IPO registered successfully')
            return redirect('ipo-table')
        else:
             print(form.errors)
             messages.error(request, 'Please fill in all required fields.')

        IPO.objects.create(
            company_name=request.POST.get('company_name'),
            logo=request.FILES.get('company_logo'),
            open_date=request.POST.get('open_date'),
            close_date=request.POST.get('close_date'),
            issue_size=request.POST.get('issue_size'),
            issue_type=request.POST.get('issue_type'),
            status=request.POST.get('status'),
            price_band=request.POST.get('price_band'),
            ipo_price=request.POST.get('ipo_price'),
            listing_date=request.POST.get('listing_date'),
            listing_price=request.POST.get('listing_price'),
            current_market_price=request.POST.get('current_market_price'),
            rhp_pdf=request.FILES.get('rhp_pdf'),
            drhp_pdf=request.FILES.get('drhp_pdf')
        )
    else:
        form = IPOForm()
    return render(request, 'admin/register_ipo.html', {'form': form})


# ----------------------------
# Login & Register
# ----------------------------

def custom_login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            user_obj = User.objects.filter(email=email).first()
            user = authenticate(request, username=user_obj.username, password=password, captcha=request.POST.get('captcha'))

            if user is not None:
                login(request, user)
                return redirect('admin-dashboard')
            else:
                messages.error(request, 'Invalid email or password.')
        except AttributeError:
            messages.error(request, 'Invalid email or password.')
    else:
        form = LoginForm()

    return render(request, 'ipo_app/login.html', {'form': form})


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully. You can now log in.')
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'admin/register.html', {'form': form})


def forgot_password_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        if not User.objects.filter(email=email).exists():
            messages.error(request, 'No user found with this email.')
            return redirect('forgot-password')

        messages.success(request, 'Password reset link sent to your email.')
        return redirect('login')
    return render(request, 'admin/forgot_password.html')

def home_view(request):
    all_ipos = IPO.objects.all()
    upcoming_ipos = IPO.objects.filter(status='upcoming')
    ongoing_ipos = IPO.objects.filter(status='ongoing')
    listed_ipos= IPO.objects.filter(status='listed')

    search = request.GET.get('search')
    if search:
        all_ipos = all_ipos.filter(company_name__icontains=search)

    return render(request, 'ipo_app/home.html', {
        'ipos': all_ipos,
        'upcoming_ipos': upcoming_ipos,
        'ongoing_ipos': ongoing_ipos,
        'listed_ipos': listed_ipos,
    })

def upcoming_ipos_view(request):
    ipos = IPO.objects.filter(status='upcoming').order_by('open_date')
    query = request.GET.get('search')
    if query:
        ipos = ipos.filter(company_name__icontains=query)

    return render(request, 'ipo_app/upcoming_ipos.html',{'ipos':ipos,'query':query})

def ongoing_ipos_view(request):
    ipos = IPO.objects.filter(status='ongoing').order_by('open_date')
    query = request.GET.get('search')
    if query:
        ipos = ipos.filter(company_name__icontains=query)

    return render(request, 'ipo_app/ongoing_ipos.html',{'ipos':ipos,'query':query})

def listed_ipos_view(request):
    ipos = IPO.objects.filter(status='listed').order_by('open_date')
    query = request.GET.get('search')
    if query:
        ipos = ipos.filter(company_name__icontains=query)
    return render(request, 'ipo_app/listed_ipos.html',{'ipos':ipos,'query':query})
