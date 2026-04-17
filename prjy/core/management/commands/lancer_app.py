# -*- coding: utf-8 -*-
import sys, io, os

# Fix encoding Windows
if sys.platform == 'win32':
    os.system("")
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stdin  = io.TextIOWrapper(sys.stdin.buffer,  encoding='utf-8', errors='replace')

from django.core.management.base import BaseCommand
from django.contrib.auth import authenticate
from core.models import Utilisateur, Club, Adhesion, Evenement, Participation

# Couleurs ANSI
class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"

# Fonctions d'affichage
def clear():
    os.system("cls" if sys.platform == "win32" else "clear")

def p(texte=""):
    try: print(texte)
    except: print(texte.encode('ascii', errors='replace').decode('ascii'))

def saisir(invite):
    try: return input(f"  {C.CYAN}{C.BOLD}> {C.RESET}{C.WHITE}{invite}{C.RESET}").strip()
    except: return ""

def titre(texte, couleur=C.CYAN):
    p()
    p(f"  {couleur}{C.BOLD}{'=' * 50}{C.RESET}")
    pad = (50 - len(texte)) // 2
    p(f"  {couleur}{C.BOLD}{'=' * pad} {texte} {'=' * (50 - pad - len(texte) - 2)}{C.RESET}")
    p(f"  {couleur}{C.BOLD}{'=' * 50}{C.RESET}")

def sous_titre(texte, couleur=C.YELLOW):
    p()
    p(f"  {couleur}{C.BOLD}--- {texte} ---{C.RESET}")
    p()

def option(num, texte, couleur=C.WHITE):
    p(f"  {C.CYAN}{C.BOLD}[{num}]{C.RESET} {couleur}{texte}{C.RESET}")

def succes(texte):
    p(f"  {C.GREEN}{C.BOLD}[OK]{C.RESET} {C.GREEN}{texte}{C.RESET}")

def erreur(texte):
    p(f"  {C.RED}{C.BOLD}[!]{C.RESET}  {C.RED}{texte}{C.RESET}")

def info(texte):
    p(f"  {C.YELLOW}{C.BOLD}[i]{C.RESET}  {C.YELLOW}{texte}{C.RESET}")

def separateur():
    p(f"  {C.DIM}{'.' * 50}{C.RESET}")

def pause():
    saisir("Appuyez sur ENTREE...")


class Command(BaseCommand):
    help = "Lance l'application de gestion de clubs"

    def handle(self, *args, **kwargs):
        self.creer_admin_par_defaut()
        while True:
            clear()
            titre("GESTION DES CLUBS ETUDIANTS", C.CYAN)
            p()
            option("1", "Se connecter")
            option("2", "Creer un compte")
            option("3", "Quitter")
            p()
            separateur()
            choix = saisir("Votre choix : ")
            if choix == "1":   self.connexion()
            elif choix == "2": self.inscription()
            elif choix == "3": succes("Au revoir !"); sys.exit(0)
            else: erreur("Option invalide."); pause()

    def creer_admin_par_defaut(self):
        if not Utilisateur.objects.filter(role="ADMIN").exists() and not Utilisateur.objects.filter(is_superuser=True).exists():
            Utilisateur.objects.create_user(
                username="admin", password="admin123",
                first_name="Admin", last_name="Systeme",
                role="ADMIN", is_staff=True, is_superuser=True,
            )
            p()
            succes("Compte administrateur cree automatiquement !")
            p(f"  {C.YELLOW}{C.BOLD}   Utilisateur : admin{C.RESET}")
            p(f"  {C.YELLOW}{C.BOLD}   Mot de passe : admin123{C.RESET}")
            p()
            info("Connectez-vous en tant qu'admin pour valider les clubs.")
            pause()

    def inscription(self):
        clear()
        titre("CREATION DE COMPTE", C.GREEN)
        p()
        username = saisir("Nom d'utilisateur : ")
        if not username:
            erreur("Nom d'utilisateur vide."); pause(); return
        if Utilisateur.objects.filter(username=username).exists():
            erreur("Ce nom d'utilisateur est deja pris."); pause(); return

        password = saisir("Mot de passe      : ")
        nom      = saisir("Nom               : ")
        prenom   = saisir("Prenom            : ")
        p()
        sous_titre("Choisir un role")
        option("1", "Etudiant")
        option("2", "Responsable de club")
        p()
        role_choix = saisir("Votre role (1 ou 2) : ")
        role = "RESPONSABLE" if role_choix == "2" else "ETUDIANT"

        Utilisateur.objects.create_user(
            username=username, password=password,
            last_name=nom, first_name=prenom, role=role,
        )
        p()
        succes(f"Compte cree avec succes ! Role : {role}")
        pause()

    def connexion(self):
        clear()
        titre("CONNEXION", C.BLUE)
        p()
        username = saisir("Nom d'utilisateur : ")
        password = saisir("Mot de passe      : ")
        user = authenticate(username=username, password=password)
        if user is None:
            erreur("Identifiants incorrects."); pause(); return
        p()
        succes(f"Bienvenue {user.first_name} {user.last_name} ({user.role})")
        pause()
        self.menu_principal(user)

    def menu_principal(self, user):
        while True:
            if user.is_superuser or user.role == "ADMIN":
                continuer = self.menu_admin(user)
            elif user.role == "RESPONSABLE":
                continuer = self.menu_responsable(user)
            else:
                continuer = self.menu_etudiant(user)
            if not continuer:
                info("Deconnexion effectuee.")
                pause()
                break

    # ============== MENU ADMIN ==============
    def menu_admin(self, user):
        clear()
        titre("ADMINISTRATEUR", C.RED)
        p()
        option("1", "Clubs en attente de validation")
        option("2", "Valider un club")
        option("3", "Liste des utilisateurs")
        option("4", "Se deconnecter")
        p()
        separateur()
        choix = saisir("Votre choix : ")

        if choix == "1":
            clear()
            sous_titre("Clubs en attente", C.YELLOW)
            clubs = list(Club.objects.filter(est_valide=False))
            if not clubs: info("Aucun club en attente.")
            else:
                for c in clubs:
                    p(f"  {C.BOLD}{C.WHITE}ID {c.id}{C.RESET} {C.DIM}|{C.RESET} {C.CYAN}{c.nom}{C.RESET} {C.DIM}|{C.RESET} {C.YELLOW}{c.responsable.username}{C.RESET}")
            pause()
        elif choix == "2":
            cid = saisir("ID du club a valider : ")
            try:
                club = Club.objects.get(id=int(cid))
                club.est_valide = True
                club.save()
                succes(f"Club '{club.nom}' valide !")
            except (Club.DoesNotExist, ValueError):
                erreur("Club introuvable.")
            pause()
        elif choix == "3":
            clear()
            sous_titre("Tous les utilisateurs", C.CYAN)
            for u in Utilisateur.objects.all():
                rc = C.RED if u.role == "ADMIN" else (C.MAGENTA if u.role == "RESPONSABLE" else C.GREEN)
                p(f"  {C.WHITE}{u.username}{C.RESET} {C.DIM}|{C.RESET} {u.last_name} {u.first_name} {C.DIM}|{C.RESET} {rc}{C.BOLD}{u.role}{C.RESET}")
            pause()
        elif choix == "4":
            return False
        else:
            erreur("Option invalide."); pause()
        return True

    # ============== MENU RESPONSABLE ==============
    def menu_responsable(self, user):
        clear()
        titre("RESPONSABLE DE CLUB", C.MAGENTA)
        p()

        try:
            mon_club = Club.objects.get(responsable=user)
            statut = f"{C.GREEN}Valide{C.RESET}" if mon_club.est_valide else f"{C.YELLOW}En attente{C.RESET}"
            nb_m = Adhesion.objects.filter(club=mon_club, statut="ACCEPTEE").count()
            nb_a = Adhesion.objects.filter(club=mon_club, statut="ATTENTE").count()
            p(f"  {C.CYAN}{C.BOLD}{mon_club.nom}{C.RESET} - {statut}")
            p(f"  {C.GREEN}{nb_m} membre(s){C.RESET} {C.DIM}|{C.RESET} {C.YELLOW}{nb_a} demande(s) en attente{C.RESET}")
            p()
        except Club.DoesNotExist:
            mon_club = None
            info("Vous n'avez pas encore de club.")
            p()

        option("1", "Creer mon club")
        option("2", "Gerer les demandes d'adhesion")
        option("3", "Voir les membres du club")
        option("4", "Gerer les evenements")
        option("5", "Se deconnecter")
        p()
        separateur()
        choix = saisir("Votre choix : ")

        if choix == "1":
            if Club.objects.filter(responsable=user).exists():
                erreur("Vous avez deja un club.")
            else:
                nom  = saisir("Nom du club    : ")
                desc = saisir("Description    : ")
                Club.objects.create(nom=nom, description=desc, responsable=user)
                succes("Club cree ! En attente de validation.")
            pause()

        elif choix == "2":
            if not mon_club or not mon_club.est_valide:
                erreur("Club non disponible ou non valide."); pause(); return True
            clear()
            sous_titre(f"Demandes d'adhesion - {mon_club.nom}", C.MAGENTA)
            demandes = list(Adhesion.objects.filter(club=mon_club, statut="ATTENTE"))
            if not demandes: info("Aucune demande en attente.")
            else:
                for d in demandes:
                    p(f"  {C.WHITE}{C.BOLD}ID {d.id}{C.RESET} {C.DIM}|{C.RESET} {C.CYAN}{d.etudiant.username}{C.RESET} {C.DIM}({d.etudiant.last_name} {d.etudiant.first_name}){C.RESET}")
                p()
                did = saisir("ID demande a traiter (ENTREE pour passer) : ")
                if did:
                    try:
                        d = Adhesion.objects.get(id=int(did), club=mon_club)
                        p()
                        option("A", "Accepter", C.GREEN)
                        option("R", "Refuser", C.RED)
                        rep = saisir("Votre decision : ")
                        if rep.upper() == "A":
                            d.statut = "ACCEPTEE"; d.save(); succes("Demande acceptee !")
                        elif rep.upper() == "R":
                            d.statut = "REFUSEE"; d.save(); succes("Demande refusee.")
                        else: erreur("Reponse invalide.")
                    except (Adhesion.DoesNotExist, ValueError):
                        erreur("ID invalide.")
            pause()

        elif choix == "3":
            if not mon_club:
                erreur("Vous n'avez pas encore de club."); pause(); return True
            clear()
            sous_titre(f"Membres - {mon_club.nom}", C.MAGENTA)
            membres = list(Adhesion.objects.filter(club=mon_club, statut="ACCEPTEE").select_related("etudiant"))
            if not membres: info("Aucun membre pour le moment.")
            else:
                p(f"  {C.WHITE}{C.BOLD}Total : {len(membres)} membre(s){C.RESET}")
                p()
                for i, m in enumerate(membres, 1):
                    p(f"  {C.GREEN}{i}.{C.RESET} {C.WHITE}{C.BOLD}{m.etudiant.last_name} {m.etudiant.first_name}{C.RESET} {C.DIM}({m.etudiant.username}){C.RESET}")
            pause()

        elif choix == "4":
            if not mon_club or not mon_club.est_valide:
                erreur("Club non disponible ou non valide."); pause(); return True
            clear()
            sous_titre(f"Evenements - {mon_club.nom}", C.MAGENTA)
            option("1", "Ajouter un evenement")
            option("2", "Voir participants d'un evenement")
            p()
            opt = saisir("Choix : ")
            if opt == "1":
                p()
                t = saisir("Titre       : ")
                d = saisir("Date        : ")
                l = saisir("Lieu        : ")
                desc = saisir("Description : ")
                Evenement.objects.create(titre=t, date=d, lieu=l, description=desc, club=mon_club)
                succes("Evenement ajoute !")
            elif opt == "2":
                evts = list(Evenement.objects.filter(club=mon_club))
                if not evts: info("Aucun evenement.")
                else:
                    p()
                    for e in evts:
                        p(f"  {C.WHITE}{C.BOLD}ID {e.id}{C.RESET} {C.DIM}|{C.RESET} {C.CYAN}{e.titre}{C.RESET} {C.DIM}| {e.date}{C.RESET}")
                    eid = saisir("ID de l'evenement : ")
                    try:
                        evt = Evenement.objects.get(id=int(eid), club=mon_club)
                        parts = list(Participation.objects.filter(evenement=evt))
                        p()
                        sous_titre(f"Participants - {evt.titre}", C.CYAN)
                        if not parts: info("Aucun participant.")
                        for pp in parts:
                            p(f"  {C.GREEN}*{C.RESET} {C.WHITE}{pp.etudiant.last_name} {pp.etudiant.first_name}{C.RESET}")
                    except (Evenement.DoesNotExist, ValueError):
                        erreur("ID invalide.")
            pause()

        elif choix == "5":
            return False
        else:
            erreur("Option invalide."); pause()
        return True

    # ============== MENU ETUDIANT ==============
    def menu_etudiant(self, user):
        clear()
        titre("ESPACE ETUDIANT", C.GREEN)
        p()

        # Afficher ses clubs en haut
        mes_adhesions = list(Adhesion.objects.filter(etudiant=user).select_related("club"))
        if mes_adhesions:
            p(f"  {C.YELLOW}{C.BOLD}Mes clubs :{C.RESET}")
            for a in mes_adhesions:
                if a.statut == "ACCEPTEE":   st = f"{C.GREEN}Membre{C.RESET}"
                elif a.statut == "ATTENTE":  st = f"{C.YELLOW}En attente{C.RESET}"
                else:                        st = f"{C.RED}Refusee{C.RESET}"
                p(f"    {C.CYAN}{a.club.nom}{C.RESET} - {st}")
            p()

        option("1", "Voir les clubs + Rejoindre")
        option("2", "Voir les evenements + S'inscrire")
        option("3", "Se deconnecter")
        p()
        separateur()
        choix = saisir("Votre choix : ")

        if choix == "1":
            clear()
            sous_titre("Clubs disponibles", C.GREEN)
            clubs = list(Club.objects.filter(est_valide=True))
            if not clubs: info("Aucun club disponible.")
            else:
                for c in clubs:
                    adh = Adhesion.objects.filter(etudiant=user, club=c).first()
                    if adh:
                        if adh.statut == "ACCEPTEE":   badge = f" {C.GREEN}{C.BOLD}[MEMBRE]{C.RESET}"
                        elif adh.statut == "ATTENTE":  badge = f" {C.YELLOW}[EN ATTENTE]{C.RESET}"
                        else:                          badge = f" {C.RED}[REFUSEE]{C.RESET}"
                    else: badge = ""
                    p(f"  {C.WHITE}{C.BOLD}ID {c.id}{C.RESET} {C.DIM}|{C.RESET} {C.CYAN}{C.BOLD}{c.nom}{C.RESET}{badge}")
                    p(f"         {C.DIM}{c.description}{C.RESET}")
                    separateur()
                p()
                cid = saisir("ID du club a rejoindre (ENTREE pour passer) : ")
                if cid:
                    try:
                        club = Club.objects.get(id=int(cid), est_valide=True)
                        if Adhesion.objects.filter(etudiant=user, club=club).exists():
                            erreur("Vous avez deja une demande pour ce club.")
                        else:
                            Adhesion.objects.create(etudiant=user, club=club)
                            succes(f"Demande envoyee pour '{club.nom}' !")
                    except (Club.DoesNotExist, ValueError):
                        erreur("ID invalide.")
            pause()

        elif choix == "2":
            clear()
            sous_titre("Evenements", C.GREEN)
            evts = list(Evenement.objects.select_related("club").all())
            if not evts: info("Aucun evenement.")
            else:
                for e in evts:
                    deja = Participation.objects.filter(etudiant=user, evenement=e).exists()
                    badge = f" {C.GREEN}{C.BOLD}[INSCRIT]{C.RESET}" if deja else ""
                    p(f"  {C.WHITE}{C.BOLD}ID {e.id}{C.RESET} {C.DIM}|{C.RESET} {C.CYAN}{C.BOLD}{e.titre}{C.RESET}{badge}")
                    p(f"         {C.YELLOW}{e.date}{C.RESET} {C.DIM}|{C.RESET} {C.WHITE}{e.lieu}{C.RESET} {C.DIM}| Club: {e.club.nom}{C.RESET}")
                    separateur()
                p()
                eid = saisir("ID pour s'inscrire (ENTREE pour passer) : ")
                if eid:
                    try:
                        evt = Evenement.objects.get(id=int(eid))
                        if Participation.objects.filter(etudiant=user, evenement=evt).exists():
                            erreur("Vous etes deja inscrit.")
                        else:
                            Participation.objects.create(etudiant=user, evenement=evt)
                            succes(f"Inscrit a '{evt.titre}' !")
                    except (Evenement.DoesNotExist, ValueError):
                        erreur("ID invalide.")
            pause()

        elif choix == "3":
            return False
        else:
            erreur("Option invalide."); pause()
        return True
