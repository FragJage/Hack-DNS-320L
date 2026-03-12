# Buildroot

Ici, nous allons reconstruire un noyau linux récent pour le NAS DNS320L. L'outil Buildroot permet d'automatiser toute la démarche.

Le u-boot qui démarre le NAS est en version 1.1.4, c'est très ancien, et il ne supporte pas le format zImage et ne peut pas passer le device tree au noyau. Buildroot pourrait nous générer un u-boot mais l'insérer dans la NAND reste une opération risquée, en cas de problème le NAS peut devenir inutilisable.

Nous allons donc demander à Buildroot de générer un format uImage, et le device tree sera directement intégré au noyau.

## Construction
Nous clonerons le dépôt Buildroot qui contient l'outil et buildroot-dns320l qui contient tout la configuration pour le DNS320L.

La commande `make menuconfig` est optionnelle, elle permet de modifier le paramétrage ou d'ajouter des paquets, pour qu'elle fonctionne il faudra sans doute faire un `sudo apt install libncurses-dev` avant.

Dans Kernel -> Kernel version, saisir 6.10.14.
Dans kirkwood-dns320l.dts, modification des includes pour ajouter marvell/ car il y a eu une réorganisation des chemins dans buildroot
Réécriture partielle de dns320l-daemon.mk, il pointait vers un dépôt git qui a été déplacé.


```
git clone https://github.com/buildroot/buildroot.git
git clone https://github.com/enkiusz/buildroot-dns320l
cd buildroot
git checkout 2024.08.x
make BR2_EXTERNAL=../buildroot-dns320l dns320l_defconfig
make menuconfig
```

```
make
```

Les fichers générés se trouve dans output/images.

## Démarrage
usb start
ext2load usb 0:1 0xa00000 /uImage.kirkwood-dns320l
ext2load usb 0:1 0x1a00000 /rootfs.cpio.uboot
bootm 0xa00000 0x1a00000

Le login est root, sans mot de passe.

## Vérification
### Processeur
`cat /proc/cpuinfo`
On attend :
 - Processor  : Feroceon 88FR131 rev 1 (v5l)
 - Hardware   : Marvell Kirkwood
### RAM
`cat /proc/cpuinfo`
On doit être aux alentour de 256 Mo
### Ethernet
`ip a` pour retrouver l'interface réseau, a priori `eth0`
`dmesg | grep eth` doit afficher le driver `mv643xx_eth`
### SATA
`dmesg | grep sata` doit afficher `sata_mv f1080000.sata: version 1.28`
`ls /dev/sd*` doit lister les disques
### Disques
`fdisk -l` doit afficher les partitions des disques
`cd /mnt`
`mkdir test`
`mount /dev/sdax /mnt/test` permet de monter un disque pour le parcourir
### USB
`lsusb` doit afficher 2 device, le controleur et la clé USB contenant les fichiers de boot.
### Device Tree
`dmesg | grep Machine` doit afficher D-Link DNS-320L.
### Daemon personnalsé
`ps | grep dns320l-daemon` doit renvoyer la ligne `/usr/bin/dns320l-daemon`
Autre contrôle, la LED power ne doit plus cligonter.
### DHCP
`udhcpc -i eth0` doit afficher `udhcpc: lease of 192.168.x.x obtained from ...`
### Erreurs diverses
On peut aussi faire `dmesg | grep -i error` pour identifier des erreurs pendant le boot.