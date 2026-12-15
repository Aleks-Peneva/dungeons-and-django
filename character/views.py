from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpRequest, HttpResponse
from django.urls import reverse_lazy
from django.shortcuts import render

from campaign_manager.mixins import is_dungeon_master, OwnerOrDungeonMasterRequiredMixin
from character.forms import PlayerCharacterCreateForm, PlayerCharacterUpdateForm, InventoryItemForm
from character.models import PlayerCharacter, InventoryItem
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

class CharacterListView(ListView):
    model = PlayerCharacter
    template_name = 'character/list.html'
    context_object_name = 'characters'

    def get_queryset(self):
        queryset = super().get_queryset().select_related('owner')
        status = self.request.GET.get('status')
        sort = self.request.GET.get('sort')

        if status == 'alive':
            queryset = queryset.filter(alive=True)
        elif status in ('fallen', 'dead'):
            queryset = queryset.filter(alive=False)

        if sort == 'level_asc':
            queryset = queryset.order_by('level', 'name')
        elif sort == 'name':
            queryset = queryset.order_by('name')

        return queryset

class CharacterDetailView(DetailView):
    model = PlayerCharacter
    template_name = 'character/detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['can_edit'] = user.is_authenticated and (self.object.owner == user or is_dungeon_master(user))
        return context

class CharacterCreateView(LoginRequiredMixin, CreateView):
    model = PlayerCharacter
    form_class = PlayerCharacterCreateForm
    template_name = 'character/playercharacter_form.html'
    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

class CharacterUpdateView(LoginRequiredMixin, OwnerOrDungeonMasterRequiredMixin, UpdateView):
    model = PlayerCharacter
    form_class = PlayerCharacterUpdateForm
    template_name = 'character/playercharacter_form.html'

class CharacterDeleteView(LoginRequiredMixin, OwnerOrDungeonMasterRequiredMixin, DeleteView):
    model = PlayerCharacter
    template_name = 'character/confirm_delete.html'
    success_url = reverse_lazy('character:list')


class ItemListView(ListView):
    model = InventoryItem
    template_name = 'character/item_list.html'
    context_object_name = 'items'

    def get_queryset(self):
        queryset = super().get_queryset().select_related('character', 'character__owner')
        attuned = self.request.GET.get('attuned')

        if attuned == 'yes':
            queryset = queryset.filter(is_attuned=True)

        return queryset


class ItemCreateView(LoginRequiredMixin, CreateView):
    model = InventoryItem
    form_class = InventoryItemForm
    template_name = 'character/item_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        char_id = self.request.GET.get('character')
        if char_id:
            initial['character'] = char_id
        return initial


class ItemUpdateView(LoginRequiredMixin, OwnerOrDungeonMasterRequiredMixin, UpdateView):
    model = InventoryItem
    form_class = InventoryItemForm
    template_name = 'character/item_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class ItemDeleteView(LoginRequiredMixin, OwnerOrDungeonMasterRequiredMixin, DeleteView):
    model = InventoryItem
    template_name = 'character/item_confirm_delete.html'

    def get_success_url(self):
        return reverse_lazy('character:detail', kwargs={'pk': self.object.character.pk})
