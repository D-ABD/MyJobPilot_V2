# Staging — imports CSV derrière Nginx

Brouillon L1.7, à compléter et vérifier en staging isolé avant J1.
Le staging applicatif complet sera traité en L4.2.

Dans le bloc Nginx qui reçoit les requêtes vers Django, configurer :

```nginx
client_max_body_size 10m;
```

10m correspond à 10 × 1024 × 1024 octets pour le corps HTTP complet,
en incluant l'enveloppe multipart. Vérifier la configuration effective
avec nginx -t et nginx -T sur le staging autorisé. Faire recharger Nginx
par l'exploitant après validation.

Avec une session administrateur et un jeton CSRF valides, envoyer un CSV
valide sous la limite vers chacune des routes d'import élèves et entreprises.
Vérifier le bilan et l'absence de créations inattendues. Envoyer ensuite
un corps multipart dépassant 10 MiB. Vérifier HTTP 413 dans la réponse
et dans les journaux Nginx, et l'absence d'import en base. Utiliser uniquement
des données de test dans cet environnement isolé.

La garde Django refuse aussi un Content-Length déclaré supérieur à 10 MiB.
Elle ne protège pas contre un en-tête absent ou falsifié. Sans Nginx correctement
configuré, les imports volumineux restent un risque pour les ressources.
Vérifier ce point à chaque revue. Consigner les résultats et le GO/NO-GO J1
avant de déclarer la phase terminée.
