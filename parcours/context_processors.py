from comptes.centre_permissions import centres_administrables
from comptes.models import Utilisateur
from .models import ConfigurationParcoursCentre


def parcours_permissions(request):
    user = getattr(request, "user", None)
    est_connecte = bool(user and user.is_authenticated)
    peut_gerer = bool(
        est_connecte and centres_administrables(user).exists()
    )
    stagiaire_actif = True
    if est_connecte and getattr(user, "role", None) == Utilisateur.Role.ELEVE and user.centre_id:
        configuration = ConfigurationParcoursCentre.objects.filter(
            centre_id=user.centre_id
        ).only("est_actif").first()
        stagiaire_actif = configuration is None or configuration.est_actif
    return {
        "parcours_peut_administrer": peut_gerer,
        "parcours_stagiaire_actif": stagiaire_actif,
    }
