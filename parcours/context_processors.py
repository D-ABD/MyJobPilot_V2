from comptes.centre_permissions import centres_administrables


def parcours_permissions(request):
    user = getattr(request, "user", None)
    peut_gerer = bool(
        user and user.is_authenticated and centres_administrables(user).exists()
    )
    return {"parcours_peut_administrer": peut_gerer}
