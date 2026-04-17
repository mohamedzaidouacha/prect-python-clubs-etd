from django.db import models
from django.contrib.auth.models import AbstractUser

class Utilisateur(AbstractUser):
    ROLE_CHOICES = (
        ('ADMIN', 'Administrateur'),
        ('RESPONSABLE', 'Responsable de club'),
        ('ETUDIANT', 'Étudiant'),
    )
    role = models.CharField(max_length=15, choices=ROLE_CHOICES, default='ETUDIANT')

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

class Club(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    date_creation = models.DateTimeField(auto_now_add=True)
    est_valide = models.BooleanField(default=False)
    responsable = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='clubs_geres')

    def __str__(self):
        return self.nom

class Adhesion(models.Model):
    STATUT_CHOICES = (
        ('ATTENTE', 'En attente'),
        ('ACCEPTEE', 'Acceptée'),
        ('REFUSEE', 'Refusée'),
    )
    etudiant = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='adhesions')
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='demandes_adhesion')
    statut = models.CharField(max_length=10, choices=STATUT_CHOICES, default='ATTENTE')
    date_demande = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.etudiant.username} -> {self.club.nom} ({self.get_statut_display()})"

class Evenement(models.Model):
    titre = models.CharField(max_length=150)
    date = models.CharField(max_length=50) # Pour simplifier la saisie terminal (ex: "12 Octobre 2024")
    lieu = models.CharField(max_length=200)
    description = models.TextField()
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='evenements')

    def __str__(self):
        return self.titre

class Participation(models.Model):
    etudiant = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='participations')
    evenement = models.ForeignKey(Evenement, on_delete=models.CASCADE, related_name='participants')
    date_inscription = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.etudiant.username} participe à {self.evenement.titre}"
