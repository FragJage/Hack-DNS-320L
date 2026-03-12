# Construction du système de fichier (rootfs)

Le buildroot qui nous a permis de construire un noyau Linux a aussi généré un rootfs light à base de busybox. C'est suffisant pour tester le noyau, mais pas pour une vraie utilisation du serveur. Par exemple, le fdisk ne peut pas créer de partitions. ATTENTION, voir note en fin de doc car la manipulation est plus tordue que prévu.

## Préparation du disque
L'astuce, c'est de créer une image disque depuis un autre PC et de la copier avec dd.
Nous allons créer 3 partitions :
 - Partition 1  64 Mo   (boot ext2)
 - Partition 2  256 Mo  (swap)
 - Partition 3  le reste  (rootfs)
```
dd if=/dev/zero of=disklayout.img bs=512K count=1536
fdisk disklayout.img
n p 1 default +64M
n p 2 default +256M
n p 3 default default
t 2 82
w
```

## Création du rootfs
On utilise `mmdebstrap`, un utilitaire qui prend en charge la construction complète du rootfs.
```
sudo apt install mmdebstrap qemu-user-static binfmt-support
sudo apt install debian-archive-keyring
sudo mmdebstrap \
  --architectures=armel \
  --variant=minbase \
  --include="openssh-server,net-tools,ifupdown,iproute2,ca-certificates,apt" \
  bookworm \
  rootfs.tar \
  http://deb.debian.org/debian
```

## Formattage et copie dans l'image disque
`sudo losetup -Pf disklayout.img` pour monter l'image.
`losetup -a` pour retrouver le /dev/loopNN.
`lsblk /dev/loopNN` pour vérifier les partitions

### Fomattage
```
sudo mkfs.ext2 /dev/loopNNp1
sudo mkswap /dev/loopNNp2
sudo mkfs.ext2 /dev/loopNNp3
```
### Copie
```
mkdir tmpmnt
sudo mount /dev/loopNNp3 tmpmnt
sudo tar xpf rootfs.tar -C tmpmnt
sudo umount tmpmnt
sudo mount /dev/loopNNp1 tmpmnt
cp buildroot/output/images/uImage.kirkwood-dns320l tmpmnt
sudo umount tmpmnt
sudo losetup -d /dev/loopNN
```

## Transfert sur le NAS
Copier `disklayout.img` sur la clé USB qui contient le noyau.
Démarrer le DNS320L comme dans le chapitre [buildroot.md](buildroot.md), puis monter la clé usb.
```
cd /media
mkdir usb
mount /dev/sdc1 /media/usb
dd if=/media/usb/disklayout.img of=/dev/sda bs=1M
sync
```
Un `fdisk /dev/sda` permet de vérifier le partionnement. Ensuite, formatter les partitions. 

## Boot depuis le disque
```
ide reset
ext2load ide 0:1 0xa00000 /uImage.kirkwood-dns320l
setenv bootargs console=ttyS0,115200 root=/dev/sda3 rootwait
bootm 0xa00000
```
login root sans pwd

Finalement, le boot ne fonctionne pas, la partition sda3 n'étant pas reconnue. Peut-être à cause de la copie par dd, ou un problème d'alignement des partitions...
La partition sda1 est bien reconnue.
J'ai contourné le problème en extrayant le contenu du rootfs.tar sur ma clé USB, et en l'utilisant comme rootfs. J'ai pu formatter sda3, puis nettoyage de clé et copie du rootfs.tar, reboot du NAS et cette fois je peux extraire le rootfs.tar sur sda3. Enfin je configure le boot pour lire le noyau sur sda1 et monter le rootfs depuis sda3.
Ca fonctionne enfin, mais je n'ai pas le daemon spécifique au DNS320L, le fdisk n'est pas non plus présent.
Avant de peaufiner tout ça, je vais tenter de passer sur une version plus récente de buildroot.
Mon but final est d'avoir un arrêt des disques, SSH, nginx et mosquito.
