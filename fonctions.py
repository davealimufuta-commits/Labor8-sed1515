import math


def cinematique_inverse(x, y, L1=100, L2=100):
    """
    Calcule les angles alpha (épaule) et beta (coude) pour atteindre la position (x, y).
    L1 et L2 sont les longueurs des bras (en mm).
    Retourne les angles en degrés.
    """
    d = math.sqrt(x**2 + y**2)

    # Vérification de la portée
    if d > (L1 + L2):
        raise ValueError("Position hors de portée")

    # Calcul de beta (angle au coude)
    cos_beta = (L1**2 + L2**2 - d**2) / (2 * L1 * L2)
    beta = math.acos(cos_beta)

    # Calcul de alpha (angle à l'épaule)
    cos_alpha = (L1**2 + d**2 - L2**2) / (2 * L1 * d)
    alpha = math.atan2(y, x) - math.acos(cos_alpha)

    # Conversion en degrés
    alpha_deg = math.degrees(alpha)
    beta_deg = math.degrees(beta)

    return alpha_deg, beta_deg


def calibration_configuration(filename):
    """
    Lit un fichier de calibration contenant :
    angle_souhaite epaule_reel coude_reel
    Retourne un dictionnaire : 
    {angle_souhaite: {"epaule": erreur, "coude": erreur}}
    """
    table_erreurs = {}
    with open(filename, "r") as f:
        for line in f:
            if line.strip() and not line.startswith("#"):
                angle, epaule, coude = map(float, line.split())
                table_erreurs[angle] = {
                    "epaule": epaule - angle,
                    "coude": coude - angle
                }
    return table_erreurs


def interpolation(angle, table_erreurs, servo="epaule"):
    """
    Interpole l'erreur pour un angle donné si non exact dans la table.
    """
    angles = sorted(table_erreurs.keys())

    if angle in table_erreurs:
        return table_erreurs[angle][servo]

    for i in range(len(angles) - 1):
        if angles[i] <= angle <= angles[i + 1]:
            a1, a2 = angles[i], angles[i + 1]
            e1 = table_erreurs[a1][servo]
            e2 = table_erreurs[a2][servo]
            return e1 + (e2 - e1) * (angle - a1) / (a2 - a1)

    return 0.0  # Hors plage


def envoyer_angles_compenses(angle_epaule, angle_coude, table_erreurs):
    """
    Applique les corrections d'erreur aux angles souhaités.
    Retourne les angles corrigés.
    """
    corr_epaule = interpolation(angle_epaule, table_erreurs, "epaule")
    corr_coude = interpolation(angle_coude, table_erreurs, "coude")

    angle_epaule_corrige = angle_epaule + corr_epaule
    angle_coude_corrige = angle_coude + corr_coude

    print(f"Épaule corrigée : {angle_epaule_corrige:.2f}°")
    print(f"Coude corrigé : {angle_coude_corrige:.2f}°")

    return angle_epaule_corrige, angle_coude_corrige
