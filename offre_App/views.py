from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from Entreprise_App.permissions import (
    RoleRequiredMixin,
    get_user_company,
    is_admin,
    role_required,
)
from .forms import OffreForm
from .models import Offre


def visible_offers(user):
    offers = Offre.objects.all()
    if is_admin(user):
        return offers
    if not user.is_authenticated:
        return offers.none()
    if user.role == 'chargeur':
        return offers.filter(expedition__entreprise__gerant=user)
    if user.role == 'transporteur':
        return offers.filter(transporteur__gerant=user)
    return offers.none()


def listOffres(request):
    if not request.user.is_authenticated:
        return redirect('Login')
    return render(request, 'offre/list.html', {'liste': visible_offers(request.user)})


def detailsOffre(request, pk):
    if not request.user.is_authenticated:
        return redirect('Login')
    offre = get_object_or_404(visible_offers(request.user), pk=pk)
    return render(request, 'offre/details.html', {'off': offre})


@role_required('transporteur')
@require_POST
def supprimerOffre(request, pk):
    queryset = visible_offers(request.user)
    if not is_admin(request.user):
        queryset = queryset.filter(transporteur__gerant=request.user)
    offre = get_object_or_404(queryset, pk=pk)
    offre.delete()
    return redirect('offre:list')


class Offre_list(LoginRequiredMixin, ListView):
    model = Offre
    template_name = 'offre/list.html'
    context_object_name = 'liste'

    def get_queryset(self):
        return visible_offers(self.request.user)


class Offre_details(LoginRequiredMixin, DetailView):
    model = Offre
    template_name = 'offre/details.html'
    context_object_name = 'off'

    def get_queryset(self):
        return visible_offers(self.request.user)


class Offre_delete(RoleRequiredMixin, DeleteView):
    allowed_roles = ('transporteur',)
    model = Offre
    template_name = 'offre/confirm_delete.html'
    success_url = reverse_lazy('offre:list')

    def get_queryset(self):
        queryset = super().get_queryset()
        if is_admin(self.request.user):
            return queryset
        return queryset.filter(transporteur__gerant=self.request.user)


class Offre_create(RoleRequiredMixin, CreateView):
    allowed_roles = ('transporteur',)
    model = Offre
    template_name = 'offre/form.html'
    form_class = OffreForm
    success_url = reverse_lazy('offre:list')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not is_admin(self.request.user):
            company = get_user_company(self.request.user, 'transporteur')
            form.fields.pop('transporteur', None)
            form.fields.pop('statut', None)
            form.fields['expedition'].queryset = form.fields['expedition'].queryset.filter(
                statut='publiee'
            )
            form.fields['vehicule'].queryset = (
                form.fields['vehicule'].queryset.filter(proprietaire=company)
                if company else form.fields['vehicule'].queryset.none()
            )
        return form

    def form_valid(self, form):
        if not is_admin(self.request.user):
            company = get_user_company(self.request.user, 'transporteur')
            if company is None:
                form.add_error(
                    None,
                    "Vous devez créer votre entreprise transporteur avant de proposer une offre.",
                )
                return self.form_invalid(form)
            form.instance.transporteur = company
        return super().form_valid(form)


class Offre_update(RoleRequiredMixin, UpdateView):
    allowed_roles = ('chargeur', 'transporteur')
    model = Offre
    template_name = 'offre/form.html'
    form_class = OffreForm
    success_url = reverse_lazy('offre:list')

    def get_queryset(self):
        return visible_offers(self.request.user)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not is_admin(self.request.user):
            if self.request.user.role == 'chargeur':
                form.fields = {'statut': form.fields['statut']}
                form.fields['statut'].choices = [
                    choice for choice in form.fields['statut'].choices
                    if choice[0] in ('acceptee', 'refusee')
                ]
            else:
                company = get_user_company(self.request.user, 'transporteur')
                form.fields.pop('transporteur', None)
                form.fields.pop('statut', None)
                form.fields['expedition'].queryset = form.fields['expedition'].queryset.filter(
                    statut='publiee'
                )
                form.fields['vehicule'].queryset = (
                    form.fields['vehicule'].queryset.filter(proprietaire=company)
                    if company else form.fields['vehicule'].queryset.none()
                )
        return form

    def form_valid(self, form):
        if not is_admin(self.request.user) and self.request.user.role == 'transporteur':
            form.instance.transporteur = get_user_company(
                self.request.user, 'transporteur'
            )
        return super().form_valid(form)
