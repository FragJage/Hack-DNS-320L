# Sauvegarde

## Prérequis
Le NAS DNS320L est relié à un PC via un émulateur de terminal série, et la séquence de boot a été interrompu avec la touche espace suivie de la touche 1.

## Partitions de la NAND
La séquence de boot affiche les partitions de la NAND :
```
NAND device: Manufacturer ID: 0xad, Chip ID: 0xf1 (Hynix NAND 128MiB 3,3V 8-bit)
Scanning device for bad blocks
Using static partition definition
Creating 7 MTD partitions on "nand_mtd":
0x000000000000-0x000000100000 : "u-boot"
0x000000100000-0x000000600000 : "uImage"
0x000000600000-0x000000b00000 : "ramdisk"
0x000000b00000-0x000006f00000 : "image"
0x000006f00000-0x000007900000 : "rescue firmware"
0x000007900000-0x000007e00000 : "config"
0x000007e00000-0x000008000000 : "my-dlink"
```

## Taille de u-boot
La fonction `printenv` nous donne des précisions sur la taille exacte de u-boot
```
stdout=serial
stderr=serial
console=console=ttyS0,115200 mtdparts=nand_mtd:0xc0000@0(uboot)ro,0x7f00000@0x100000(root)
mainlineLinux=no
enaMonExt=no
```
Le u-boot commence en 0x0 et a une taille de 0xc0000.

## Vérification 1
Pour s'assurer que les informations obtenues sont correctes : 
 - Charger u-boot depuis la NAND vers la mémoire
 - Lancer l'exécution de u-boot
```
nand read 0x1000000 0x0 0xc0000
go 0x1000000
```
Si le u-boot se relance, c'est que la partition est correctement identifiée.

## Sauvegarde de u-boot
Le u-boot personnalisé du DNS320L n'a pas de fonction de sauvegarde, pour contourner le problème il faut :
 - Charger u-boot depuis la NAND vers la mémoire
 - Afficher un dump de la mémoire en redirigeant dans un fichier
 - Lancer un script qui parse le fichier pour générer un fichier binaire
 - Comparer le CRC du fichier binaire avec le CRC du dump mémoire 
```
nand read 0x1000000 0x0 0xc0000
md.b 0x1000000 0xc0000
```
L'émulateur de terminal série doit rediriger la sortie vers le fichier dump.log.
Sur le PC, lancer le script python log2bin, il va convertir le fichier dump.log en dump.bin dans le dossier racine, s'assurer d'avoir le même CRC :
 - `crc32 0x1000000 0xc0000` sur le NAS
 - `crc32 dump.bin` sur le PC
 Renommer le fichier `dump.bin` en `backup-DNS320L-uboot.bin`

## Vérification 2
 Beaucoup de galères avant d'y arriver : 
 - Différents système de fichiers Fat32, Fat16 et enfin ext2
 - Différentes clé USB 16Go puis 1Go
 - Différents noms de fichiers 

Au final, le DNS320L a réussi à lire le fichier sur une clé USB 1 Go, formatée en ext2, et le fichier nommé u-boot.kwb, mais je ne sais pas lequel de ces 3 élémnts a été déterminant.

Vérification ultime, s'assurer que le binaire généré peut être lancer par le DNS320L. Etapes :
 - Copier le fichier `backup-DNS320L-uboot.bin` renommé `u-boot.kwb` sur une clé USB en ext2
 - Connecter la clé USB sur le DNS320L
 - Interrompre la séquence de boot (ESPACE+1)
 - Charger le fichier dans la mémoire
 - Lancer le u-boot chargé
 ```
usb start
ext2load usb 0:1 0x1000000 /u-boot.kwb
go 0x1000000
```

Si le u-boot se relance, c'est que le fichier a été correctement lu.

