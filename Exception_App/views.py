from django.shortcuts import render, redirect, get_object_or_404 # <-- Importez redirect et get_object_or_404
from django.http import HttpResponse
from django.views.decorators.http import require_POST
from .models import Exception
from django.views.generic import ListView
from django.views.generic import DetailView
from django.views.generic import DeleteView
from django.urls import reverse_lazy
from django.views.generic import CreateView
from .forms import ExceptionForm
from django.views.generic import UpdateView
from Entreprise_App.permissions import (
    OwnCompanyQuerysetMixin,
    RoleRequiredMixin,
    get_owned_object_or_404,
    get_user_company,
    is_admin,
    role_required,
)



def home(request):
    return HttpResponse("<h1>welcome to ...</h1>")

def welcome(request,name):
    return HttpResponse(f"Hello { name }")

def listExpeditions(request):
    expeditions = Exception.objects.all()
    if is_admin(request.user):
        pass
    elif request.user.is_authenticated and request.user.role == 'chargeur':
        company = get_user_company(request.user, 'chargeur')
        expeditions = expeditions.filter(entreprise=company) if company else expeditions.none()
    else:
        expeditions = expeditions.filter(statut='publiee')
    return render(request, 'expedition/list.html', {'liste': expeditions})

def detailsExpedition(request, pk):
    if is_admin(request.user) or (
        request.user.is_authenticated and request.user.role == 'chargeur'
    ):
        expedition = get_owned_object_or_404(
            request.user, Exception, 'entreprise', pk=pk
        )
    else:
        expedition = get_object_or_404(
            Exception.objects.filter(statut='publiee'), pk=pk
        )
    return render(request, 'expedition/details.html', {'exp': expedition})

@role_required('chargeur')
@require_POST
def supprimerExpedition(request, pk):
    expedition = get_owned_object_or_404(
        request.user, Exception, 'entreprise', pk=pk
    )
    expedition.delete()
    return redirect('expedition:list')


class Exception_list(ListView):
    model = Exception
    template_name = 'expedition/list.html'
    context_object_name = 'liste'

    def get_queryset(self):
        queryset = super().get_queryset()
        if is_admin(self.request.user):
            return queryset
        if self.request.user.is_authenticated and self.request.user.role == 'chargeur':
            company = get_user_company(self.request.user, 'chargeur')
            return queryset.filter(entreprise=company) if company else queryset.none()
        return queryset.filter(statut='publiee')


class Exception_details(DetailView):
    model = Exception
    template_name = 'expedition/details.html'
    context_object_name = 'exp'

    def get_queryset(self):
        queryset = super().get_queryset()
        if is_admin(self.request.user):
            return queryset
        if self.request.user.is_authenticated and self.request.user.role == 'chargeur':
            company = get_user_company(self.request.user, 'chargeur')
            return queryset.filter(entreprise=company) if company else queryset.none()
        return queryset.filter(statut='publiee')


class Expedition_delete(RoleRequiredMixin, OwnCompanyQuerysetMixin, DeleteView):
    allowed_roles = ('chargeur',)
    company_lookup = 'entreprise'
    model = Exception
    template_name = 'expedition/confirm_delete.html'
    success_url = reverse_lazy('expedition:list')


class Expedition_create(RoleRequiredMixin, CreateView):
    allowed_roles = ('chargeur',)
    model = Exception
    template_name = 'expedition/form.html'
    success_url = reverse_lazy('expedition:list')
    form_class = ExceptionForm  # Utilisez le formulaire personnalisé pour inclure le widget de date

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not is_admin(self.request.user):
            form.fields.pop('entreprise', None)
        return form

    def form_valid(self, form):
        if not is_admin(self.request.user):
            company = get_user_company(self.request.user, 'chargeur')
            if company is None:
                form.add_error(None, "Vous devez créer votre entreprise chargeur avant de publier une expédition.")
                return self.form_invalid(form)
            form.instance.entreprise = company
        return super().form_valid(form)


class Expedition_update(RoleRequiredMixin, OwnCompanyQuerysetMixin, UpdateView):
    allowed_roles = ('chargeur',)
    company_lookup = 'entreprise'
    model = Exception
    template_name = 'expedition/form.html'
    success_url = reverse_lazy('expedition:list')
    form_class = ExceptionForm

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not is_admin(self.request.user):
            form.fields.pop('entreprise', None)
        return form
    