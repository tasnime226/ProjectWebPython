from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from Entreprise_App.permissions import (
    OwnCompanyQuerysetMixin,
    RoleRequiredMixin,
    get_user_company,
    is_admin,
    role_required,
)
from .forms import VehiculeForm
from .models import Vehicule


def visible_vehicles(user):
    vehicles = Vehicule.objects.all()
    if is_admin(user):
        return vehicles
    if not user.is_authenticated or user.role != 'transporteur':
        return vehicles.none()
    company = get_user_company(user, 'transporteur')
    return vehicles.filter(proprietaire=company) if company else vehicles.none()


def listVehicules(request):
    if not request.user.is_authenticated:
        return redirect('Login')
    return render(request, 'vehicule/list.html', {'liste': visible_vehicles(request.user)})


def detailsVehicule(request, pk):
    if not request.user.is_authenticated:
        return redirect('Login')
    vehicule = get_object_or_404(visible_vehicles(request.user), pk=pk)
    return render(request, 'vehicule/details.html', {'veh': vehicule})


@role_required('transporteur')
@require_POST
def supprimerVehicule(request, pk):
    queryset = visible_vehicles(request.user)
    if not is_admin(request.user):
        queryset = queryset.filter(proprietaire__gerant=request.user)
    vehicule = get_object_or_404(queryset, pk=pk)
    vehicule.delete()
    return redirect('vehicule:list')


class Vehicule_list(LoginRequiredMixin, ListView):
    model = Vehicule
    template_name = 'vehicule/list.html'
    context_object_name = 'liste'

    def get_queryset(self):
        return visible_vehicles(self.request.user)


class Vehicule_details(LoginRequiredMixin, DetailView):
    model = Vehicule
    template_name = 'vehicule/details.html'
    context_object_name = 'veh'

    def get_queryset(self):
        return visible_vehicles(self.request.user)


class Vehicule_delete(RoleRequiredMixin, OwnCompanyQuerysetMixin, DeleteView):
    allowed_roles = ('transporteur',)
    company_lookup = 'proprietaire'
    model = Vehicule
    template_name = 'vehicule/confirm_delete.html'
    success_url = reverse_lazy('vehicule:list')

    def get_queryset(self):
        queryset = super().get_queryset()
        if is_admin(self.request.user):
            return queryset
        return queryset.filter(proprietaire__gerant=self.request.user)


class Vehicule_create(RoleRequiredMixin, CreateView):
    allowed_roles = ('transporteur',)
    model = Vehicule
    template_name = 'vehicule/form.html'
    form_class = VehiculeForm
    success_url = reverse_lazy('vehicule:list')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not is_admin(self.request.user):
            form.fields.pop('proprietaire', None)
        return form

    def form_valid(self, form):
        if not is_admin(self.request.user):
            company = get_user_company(self.request.user, 'transporteur')
            if company is None:
                form.add_error(
                    None,
                    "Vous devez créer votre entreprise transporteur avant d'ajouter un véhicule.",
                )
                return self.form_invalid(form)
            form.instance.proprietaire = company
        return super().form_valid(form)


class Vehicule_update(RoleRequiredMixin, OwnCompanyQuerysetMixin, UpdateView):
    allowed_roles = ('transporteur',)
    company_lookup = 'proprietaire'
    model = Vehicule
    template_name = 'vehicule/form.html'
    form_class = VehiculeForm
    success_url = reverse_lazy('vehicule:list')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not is_admin(self.request.user):
            form.fields.pop('proprietaire', None)
        return form
