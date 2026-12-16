from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.shortcuts import render
from campaign_manager.mixins import DungeonMasterRequiredMixin, OwnerOrDungeonMasterRequiredMixin
from campaign_manager.tasks import process_session_chronicles_async, run_async_task
from .models import GameSession
from .forms import GameSessionCreateForm, GameSessionUpdateForm
from django.contrib import messages

class GameSessionListView(ListView):
    model = GameSession
    template_name = 'chronicles/session_list.html'
    context_object_name = 'sessions'
    paginate_by = 10

class GameSessionDetailView(DetailView):
    model = GameSession
    template_name = 'chronicles/session_detail.html'
    context_object_name = 'session'

class GameSessionCreateView(LoginRequiredMixin, DungeonMasterRequiredMixin, CreateView):
    model = GameSession
    form_class = GameSessionCreateForm
    template_name = 'chronicles/session_form.html'
    success_url = reverse_lazy('session-list')

    def form_valid(self, form):
        form.instance.dungeon_master = self.request.user
        response = super().form_valid(form)
        run_async_task(process_session_chronicles_async(self.object.pk))
        messages.success(
            self.request,
            f'Chronicle "{self.object.title}" saved. Background expedition processing started.',
        )
        return response


class GameSessionUpdateView(LoginRequiredMixin, OwnerOrDungeonMasterRequiredMixin, UpdateView):
    model = GameSession
    form_class = GameSessionUpdateForm
    template_name = 'chronicles/session_form.html'

    def get_success_url(self):
        return reverse_lazy('session-detail', kwargs={'pk': self.object.pk})

class GameSessionDeleteView(LoginRequiredMixin, OwnerOrDungeonMasterRequiredMixin, DeleteView):
    model = GameSession
    template_name = 'chronicles/session_confirm_delete.html'
    success_url = reverse_lazy('session-list')
