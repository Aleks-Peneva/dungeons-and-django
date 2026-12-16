from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView
from accounts.forms import GuildUserCreationForm, GuildUserLoginForm, ProfileUpdateForm
from accounts.models import PlayerProfile
from campaign_manager.tasks import run_async_task, send_welcome_email_async


class GuildRegisterView(CreateView):
    form_class = GuildUserCreationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('campaign_manager:dmscreen')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object, backend='django.contrib.auth.backends.ModelBackend')
        run_async_task(
            send_welcome_email_async(
                self.object.email,
                # self.object.display_name
                self.object.profile.display_name,
            )
        )
        return response

class GuildLoginView(LoginView):
    authentication_form = GuildUserLoginForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

class GuildLogoutView(LogoutView):
    next_page = reverse_lazy('campaign_manager:dmscreen')


class ProfileDetailView(LoginRequiredMixin, DetailView):
    model = PlayerProfile
    template_name = 'accounts/profile_detail.html'
    context_object_name = 'profile'

    def get_object(self, queryset=None):
        return self.request.user.profile

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['characters'] = user.characters.all()
        context['created_quests'] = user.created_quests.all()
        context['hosted_sessions'] = user.hosted_sessions.all()
        return context

class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = PlayerProfile
    form_class = ProfileUpdateForm
    template_name = 'accounts/profile_edit.html'
    success_url = reverse_lazy('profile-detail')

    def get_object(self, queryset=None):
        return self.request.user.profile