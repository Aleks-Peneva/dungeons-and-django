from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from campaign_manager.mixins import is_dungeon_master, DungeonMasterRequiredMixin, OwnerOrDungeonMasterRequiredMixin
from .models import Quest
from .forms import QuestForm, QuestFilterForm


class QuestListView(ListView):
    model = Quest
    template_name = 'quest/list.html'
    context_object_name = 'quests'

    def get_queryset(self):
        queryset = super().get_queryset().prefetch_related('involved_characters')
        status = self.request.GET.get('status')
        sort = self.request.GET.get('sort')

        valid_statuses = {'UNDISCOVERED', 'DISCOVERED', 'IN_PROGRESS', 'COMPLETED', 'FAILED'}
        if status in valid_statuses:
            queryset = queryset.filter(status=status)

        if sort == 'xp_asc':
            queryset = queryset.order_by('awarding_XP', '-created_at')
        elif sort == 'xp_desc':
            queryset = queryset.order_by('-awarding_XP', '-created_at')

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = QuestFilterForm(self.request.GET)
        context['is_dm'] = is_dungeon_master(self.request.user)
        return context


class QuestDetailView(DetailView):
    model = Quest
    template_name = 'quest/detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        dm = is_dungeon_master(user)
        context['is_dm'] = dm
        context['can_edit'] = user.is_authenticated and (self.object.created_by == user or dm)
        return context

class QuestCreateView(LoginRequiredMixin, DungeonMasterRequiredMixin, CreateView):
    model = Quest
    form_class = QuestForm
    template_name = 'quest/quest_form.html'

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)

class QuestUpdateView(LoginRequiredMixin, OwnerOrDungeonMasterRequiredMixin, UpdateView):
    model = Quest
    form_class = QuestForm
    template_name = 'quest/quest_form.html'


class QuestDeleteView(LoginRequiredMixin, OwnerOrDungeonMasterRequiredMixin,DeleteView):
    model = Quest
    template_name = 'quest/quest_confirm_delete.html'
    success_url = reverse_lazy('quest:list')