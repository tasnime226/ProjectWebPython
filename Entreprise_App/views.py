from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import EntrepriseForm, InscriptionForm, ProfilForm
from .models import Entreprise
from .permissions import RoleRequiredMixin, get_user_company, is_admin


class Entreprise_list(LoginRequiredMixin, ListView):
    model = Entreprise
    template_name = 'entreprise/list.html'
    context_object_name = 'liste'

    def get_queryset(self):
        queryset = super().get_queryset()
        if is_admin(self.request.user):
            return queryset
        return queryset.filter(gerant=self.request.user)


class Entreprise_details(LoginRequiredMixin, DetailView):
    model = Entreprise
    template_name = 'entreprise/details.html'
    context_object_name = 'ent'

    def get_queryset(self):
        queryset = super().get_queryset()
        if is_admin(self.request.user):
            return queryset
        return queryset.filter(gerant=self.request.user)


class Entreprise_create(RoleRequiredMixin, CreateView):
    allowed_roles = ('chargeur', 'transporteur')
    model = Entreprise
    template_name = 'entreprise/form.html'
    form_class = EntrepriseForm
    success_url = reverse_lazy('entreprise:entreprise_list')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not is_admin(self.request.user):
            form.fields.pop('gerant', None)
            form.fields.pop('Type_entrprise', None)
        return form

    def form_valid(self, form):
        if not is_admin(self.request.user):
            if get_user_company(self.request.user):
                raise PermissionDenied("Votre compte possède déjà une entreprise.")
            form.instance.gerant = self.request.user
            form.instance.Type_entrprise = self.request.user.role
        return super().form_valid(form)


class Entreprise_update(RoleRequiredMixin, UpdateView):
    allowed_roles = ('chargeur', 'transporteur')
    model = Entreprise
    template_name = 'entreprise/form.html'
    form_class = EntrepriseForm
    success_url = reverse_lazy('entreprise:entreprise_list')

    def get_queryset(self):
        queryset = super().get_queryset()
        if is_admin(self.request.user):
            return queryset
        return queryset.filter(gerant=self.request.user)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not is_admin(self.request.user):
            form.fields.pop('gerant', None)
            form.fields.pop('Type_entrprise', None)
        return form


class Entreprise_delete(RoleRequiredMixin, DeleteView):
    allowed_roles = ()
    model = Entreprise
    template_name = 'entreprise/confirm_delete.html'
    success_url = reverse_lazy('entreprise:entreprise_list')


def inscriptionView(request):
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('Login')
    else:
        form = InscriptionForm()
    return render(request, 'inscription.html', {'form': form})


class ProfilView(LoginRequiredMixin, TemplateView):
    template_name = 'profil/profil.html'


class ProfilUpdate(LoginRequiredMixin, UpdateView):
    form_class = ProfilForm
    template_name = 'profil/profil_form.html'
    success_url = reverse_lazy('entreprise:profil')

    def get_object(self):
        return self.request.user


class ProfilDelete(LoginRequiredMixin, DeleteView):
    template_name = 'profil/profil_confirm_delete.html'
    success_url = reverse_lazy('Login')

    def get_object(self):
        return self.request.user
