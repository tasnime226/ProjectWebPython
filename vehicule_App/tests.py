from django.test import TestCase
from django.urls import reverse

from Entreprise_App.models import Entreprise, utilisateur
from Exception_App.models import Exception as Expedition
from .models import Vehicule


class RoleAccessTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.chargeur = utilisateur.objects.create_user(
            username='chargeur',
            email='chargeur@gmail.com',
            password='password',
            role='chargeur',
        )
        cls.transporteur = utilisateur.objects.create_user(
            username='transporteur',
            email='transporteur@gmail.com',
            password='password',
            role='transporteur',
        )
        cls.other_transporteur = utilisateur.objects.create_user(
            username='autre',
            email='autre@gmail.com',
            password='password',
            role='transporteur',
        )
        cls.chargeur_company = Entreprise.objects.create(
            raison_sociale='Entreprise chargeur',
            matricule_fiscale='1234567AAM000',
            adresse='Adresse de test suffisamment longue',
            Type_entrprise='chargeur',
            gerant=cls.chargeur,
        )
        cls.transporteur_company = Entreprise.objects.create(
            raison_sociale='Entreprise transporteur',
            matricule_fiscale='2345678AAM000',
            adresse='Adresse de test suffisamment longue',
            Type_entrprise='transporteur',
            gerant=cls.transporteur,
        )
        cls.other_company = Entreprise.objects.create(
            raison_sociale='Autre transporteur',
            matricule_fiscale='3456789AAM000',
            adresse='Adresse de test suffisamment longue',
            Type_entrprise='transporteur',
            gerant=cls.other_transporteur,
        )

    def test_public_can_only_open_published_expedition_list(self):
        response = self.client.get(reverse('expedition:expedition_list'))
        self.assertEqual(response.status_code, 200)

    def test_anonymous_users_are_redirected_from_private_modules(self):
        for page_name in (
            'vehicule:vehicule_list',
            'offre:offre_list',
            'entreprise:entreprise_list',
            'vehicule:vehicule_create_class',
            'offre:offre_create_class',
            'expedition:expedition_create_class',
        ):
            with self.subTest(page=page_name):
                response = self.client.get(reverse(page_name))
                self.assertEqual(response.status_code, 302)

    def test_chargeur_cannot_manage_transporters_vehicles(self):
        self.client.force_login(self.chargeur)
        response = self.client.get(reverse('vehicule:vehicule_create_class'))
        self.assertEqual(response.status_code, 403)

    def test_transporteur_can_manage_only_own_vehicles(self):
        own_vehicle = Vehicule.objects.create(
            immatriculation='AA123BB',
            type_vehicule='camionnette',
            capacite_kg=1000,
            proprietaire=self.transporteur_company,
        )
        other_vehicle = Vehicule.objects.create(
            immatriculation='CC456DD',
            type_vehicule='camionnette',
            capacite_kg=1000,
            proprietaire=self.other_company,
        )

        self.client.force_login(self.transporteur)
        response = self.client.get(reverse('vehicule:vehicule_list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['liste']), [own_vehicle])

        response = self.client.get(
            reverse('vehicule:vehicule_update_class', args=[other_vehicle.pk])
        )
        self.assertEqual(response.status_code, 404)

    def test_transporteur_cannot_create_expeditions(self):
        self.client.force_login(self.transporteur)
        response = self.client.get(reverse('expedition:expedition_create_class'))
        self.assertEqual(response.status_code, 403)

    def test_chargeur_creates_expedition_for_own_company(self):
        self.client.force_login(self.chargeur)
        response = self.client.post(
            reverse('expedition:expedition_create_class'),
            {
                'ville_depart': 'Tunis',
                'ville_arrivee': 'Sfax',
                'poids_kg': '500',
                'date_souhaitee': '2026-12-01',
                'description': 'Expédition de test',
                'statut': 'publiee',
                'entreprise': self.other_company.pk,
            },
        )

        self.assertEqual(response.status_code, 302)
        expedition = Expedition.objects.get()
        self.assertEqual(expedition.entreprise, self.chargeur_company)
