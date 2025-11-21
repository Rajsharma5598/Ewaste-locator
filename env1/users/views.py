from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth import logout


def user_dashboard(request):
	"""Simple user dashboard placeholder view."""
	try:
		return render(request, 'users/dashboard.html')
	except Exception:
		# If the template is missing, return a minimal response so the app still runs
		return HttpResponse('<h1>User Dashboard</h1><p>Welcome to your dashboard.</p>')


def signup(request):
	"""Handle user signup (basic)."""
	if request.method == 'POST':
		form = UserCreationForm(request.POST)
		if form.is_valid():
			user = form.save()
			messages.success(request, 'Account created successfully. You can now log in.')
			return redirect('login')
	else:
		form = UserCreationForm()

	return render(request, 'users/signup.html', {'form': form})


def logout_view(request):
	logout(request)
	messages.info(request, 'You have been logged out.')
	return redirect('home')
