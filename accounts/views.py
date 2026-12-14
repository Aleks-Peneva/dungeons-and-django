from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView
from accounts.forms import GuildUserCreationForm, GuildUserLoginForm


class GuildRegisterView(CreateView):
    form_class = GuildUserCreationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response

class GuildLoginView(LoginView):
    authentication_form = GuildUserLoginForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

class GuildLogoutView(LogoutView):
    next_page = reverse_lazy('home')

