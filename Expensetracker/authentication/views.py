from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib import auth
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import json

# Simple email validation function
def is_valid_email(email):
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

class RegistrationView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('expenses')
        return render(request, 'authentication/register.html')

    def post(self, request):
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        
        context = {'fieldValues': request.POST}
        
        # Validation
        if not username or not email or not password:
            messages.error(request, 'Please fill all fields')
            return render(request, 'authentication/register.html', context)
        
        if len(username) < 3:
            messages.error(request, 'Username must be at least 3 characters long')
            return render(request, 'authentication/register.html', context)
        
        if not is_valid_email(email):
            messages.error(request, 'Please enter a valid email address')
            return render(request, 'authentication/register.html', context)
        
        if len(password) < 6:
            messages.error(request, 'Password must be at least 6 characters long')
            return render(request, 'authentication/register.html', context)
        
        # Check if username or email already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return render(request, 'authentication/register.html', context)
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered')
            return render(request, 'authentication/register.html', context)
        
        try:
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            user.is_active = True  # No email verification needed
            user.save()
            
            messages.success(request, 'Account created successfully! You can now login.')
            return redirect('login')
            
        except Exception as e:
            messages.error(request, f'Error creating account: {str(e)}')
            return render(request, 'authentication/register.html', context)

class LoginView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('expenses')
        return render(request, 'authentication/login.html')

    def post(self, request):
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        
        if not username or not password:
            messages.error(request, 'Please fill all fields')
            return render(request, 'authentication/login.html')
        
        user = auth.authenticate(username=username, password=password)
        
        if user is not None:
            if user.is_active:
                auth.login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')
                return redirect('expenses')
            else:
                messages.error(request, 'Account is disabled. Please contact support.')
        else:
            messages.error(request, 'Invalid username or password')
        
        return render(request, 'authentication/login.html')

class LogoutView(View):
    def get(self, request):
        if request.user.is_authenticated:
            auth.logout(request)
            messages.success(request, 'You have been logged out successfully')
        return redirect('login')

# Simple validation views for AJAX requests
class UsernameValidationView(View):
    @method_decorator(csrf_exempt)
    def post(self, request):
        try:
            data = json.loads(request.body)
            username = data.get('username', '').strip()
            
            if not username:
                return JsonResponse({'valid': False, 'message': 'Username is required'})
            
            if len(username) < 3:
                return JsonResponse({'valid': False, 'message': 'Username must be at least 3 characters'})
            
            if not username.isalnum():
                return JsonResponse({'valid': False, 'message': 'Username can only contain letters and numbers'})
            
            if User.objects.filter(username=username).exists():
                return JsonResponse({'valid': False, 'message': 'Username already taken'})
            
            return JsonResponse({'valid': True, 'message': 'Username is available'})
            
        except json.JSONDecodeError:
            return JsonResponse({'valid': False, 'message': 'Invalid request'}, status=400)
        except Exception as e:
            return JsonResponse({'valid': False, 'message': 'Server error'}, status=500)

class EmailValidationView(View):
    @method_decorator(csrf_exempt)
    def post(self, request):
        try:
            data = json.loads(request.body)
            email = data.get('email', '').strip()
            
            if not email:
                return JsonResponse({'valid': False, 'message': 'Email is required'})
            
            if not is_valid_email(email):
                return JsonResponse({'valid': False, 'message': 'Please enter a valid email address'})
            
            if User.objects.filter(email=email).exists():
                return JsonResponse({'valid': False, 'message': 'Email already registered'})
            
            return JsonResponse({'valid': True, 'message': 'Email is available'})
            
        except json.JSONDecodeError:
            return JsonResponse({'valid': False, 'message': 'Invalid request'}, status=400)
        except Exception as e:
            return JsonResponse({'valid': False, 'message': 'Server error'}, status=500)
