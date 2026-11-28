from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404

from .models import Entreprise


def is_admin(user):
    return user.is_authenticated and (
        user.is_superuser or getattr(user, 'role', None) == 'admin'
    )


def get_user_company(user, company_type=None):
    if not user.is_authenticated:
        return None

    companies = Entreprise.objects.filter(gerant=user)
    if company_type:
        companies = companies.filter(Type_entrprise=company_type)
    return companies.first()


def role_required(*roles):
    return user_passes_test(
        lambda user: is_admin(user) or getattr(user, 'role', None) in roles
    )


class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    allowed_roles = ()

    def test_func(self):
        return is_admin(self.request.user) or self.request.user.role in self.allowed_roles


class OwnCompanyQuerysetMixin:
    company_lookup = ''

    def get_queryset(self):
        queryset = super().get_queryset()
        if is_admin(self.request.user):
            return queryset

        company = get_user_company(self.request.user)
        if company is None:
            return queryset.none()
        return queryset.filter(**{self.company_lookup: company})


def get_owned_object_or_404(user, model, company_lookup, **filters):
    queryset = model.objects.all()
    if not is_admin(user):
        company = get_user_company(user)
        if company is None:
            queryset = queryset.none()
        else:
            queryset = queryset.filter(**{company_lookup: company})
    return get_object_or_404(queryset, **filters)
