# calibration_angles.py
# Programme simple pour corriger les angles des servos (épaule et coude)
# en utilisant un fichier de calibration.

import math

def calibration_configuration(filename):
    """
    Lit le fichier de calibration (ex: calibration_donnees_X.txt).
    Retourne un dictionnaire avec les erreurs pour chaque angle souhaité.
    Format attendu du fichier :
    angle_souhaite epaule_reel coude_reel
    """
    table_erreurs = {}
    with open(filename, "r") as f:
        for line in f:
            # Ignorer les lignes vides ou les commentaires (#)
            if line.strip() and not line.startswith("#"):
                angle_souhaite, epaule_reel, coude_reel = map(float, line.split())
                # Calculer l'erreur = réel - souhaité
                erreur_epaule = epaule_reel - angle_souhaite
                erreur_coude = coude_reel - angle_souhaite
                # Stocker dans un dictionnaire
                table_erreurs[angle_souhaite] = {
                    "epaule": erreur_epaule,
                    "coude": erreur_coude
                }
    return table_erreurs


def interpolation(angle_souhaite, table_erreurs, servo="epaule"):
    """
    Trouve l'erreur pour un angle donné.
    Si l'angle exact n'est pas dans la table, on fait une interpolation simple
    entre les deux valeurs les plus proches.
    """
    angles = sorted(table_erreurs.keys())

    # Cas simple : angle exact dans la table
    if angle_souhaite in table_erreurs:
        return table_erreurs[angle_souhaite][servo]

    # Sinon, chercher les bornes pour interpolation
    for i in range(len(angles) - 1):
        if angles[i] <= angle_souhaite <= angles[i + 1]:
            e1 = table_erreurs[angles[i]][servo]
            e2 = table_erreurs[angles[i + 1]][servo]
            # Formule d'interpolation linéaire
            erreur = e1 + (e2 - e1) * (angle_souhaite - angles[i]) / (angles[i + 1] - angles[i])
            return erreur

    # Si l'angle est hors de la plage (moins de 0 ou plus de 180), pas de correction
    return 0.0


def envoyer_angles_compenses(angle_epaule, angle_coude, table_erreurs):
    """
    Corrige les angles souhaités pour épaule et coude.
    Retourne les angles corrigés.
    """
    correction_epaule = interpolation(angle_epaule, table_erreurs, "epaule")
    correction_coude = interpolation(angle_coude, table_erreurs, "coude")

    angle_epaule_corrige = angle_epaule + correction_epaule
    angle_coude_corrige = angle_coude + correction_coude

    # Ici tu enverrais les angles corrigés aux servos (ex: via PWM)
    # Pour l'instant, on affiche juste les résultats
    print(f"Épaule corrigée : {angle_epaule_corrige:.2f}°")
    print(f"Coude corrigé   : {angle_coude_corrige:.2f}°")

    return angle_epaule_corrige, angle_coude_corrige


# Exemple d'utilisation (test rapide)
if __name__ == "__main__":
    # Charger la table d'erreurs depuis ton fichier texte
    table = calibration_configuration("calibration_donnees_X.txt")

    # Essayer avec un angle souhaité
    envoyer_angles_compenses(45, 90, table)