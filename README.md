# Hack D-Link DNS-320L

## Objectif
L'objectif est d'installer un linux complet sur ce NAS afin d'obtenir un petit serveur basse consommation.
## Caractéristiques
 - Processeur ARM kirkwood à 800MHz
 - 256 Mo de RAM
 - Mémoire NAND de 128 Mo
 - 2 emplacements pour disques sata 3"5
 - Faible consommation électrique
## Etapes
 - Sauvegarde de la NAND [ici](sauvegarde.md)
 - Construction d'un noyau Linux avec Buildroot [ici](kernel.md)
 - Construction d'un système de fichiers (rootfs) [ici](rootfs.md)
 - Le système démarre, même le rootfs ne me convient pas vraiment, mais avant de creuser plus je décide d'utiliser une version plus récente de Buildroot.

## Références
### Documentation
https://hackriculture.fr/tag/dns-325.html
https://jamie.lentin.co.uk/devices/dlink-dns325/replacing-firmware/
### Dépôts
https://github.com/enkiusz/buildroot-dns320l/tree/master
https://gitlab.aboehler.at/andreas/dns320l-daemon
### Sources DNS-320L
https://github.com/pticon/dns-320l_GPL/tree/1.09b06