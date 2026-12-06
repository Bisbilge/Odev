# =====================================================================
#  GALATASARAY ÜNİVERSİTESİ - MAT231 Algorithmes et Programmation Avancée I
#  Final Projesi - Grup 1
#  Konu : Moteur de combat RPG (D&D mantığında sıra tabanlı savaş)
# ---------------------------------------------------------------------
#  ÇALIŞTIRMA:
#     python3 combat_rpg.py          (Windows: python combat_rpg.py)
#     Python 3.6+ yeterlidir, ek kütüphane gerekmez (sadece random).
#     Zarlar rastgele olduğu için her çalıştırmada farklı bir savaş olur.
#     Aynı savaşı tekrar görmek için ana programdaki random.seed(82)
#     satırının başındaki # işaretini kaldırın.
# ---------------------------------------------------------------------
#  SINIFLAR VE YAZARLARI:
#     Personnage ............ Ekin Dölcek
#     Guerrier .............. Furkan Gürkan
#     Mage .................. Ali Eren Yazıcı
#     Monstre ............... Ahmet Ata Pişkin
#     Gobelin ............... Seza Faruk Özbay
#     Objet ................. Ata Can Yılmaz
#     Dragon, Combat ........ Bilge Kaan Yazıcı
# ---------------------------------------------------------------------
#  OOP ÖZELLİKLERİ:
#     Kalıtım            : Guerrier, Mage -> Personnage ; Gobelin, Dragon -> Monstre
#     Üzerine yazma      : attaquer, capacite_speciale, peut_utiliser_capacite,
#                          rugir, jouer_tour, __str__
#     Operatör aşırı yük.: heros + objet, potion + potion, a < b, print(nesne)
#     Çok biçimlilik     : Combat her savaşçı için sadece jouer_tour() çağırır
# =====================================================================

import random


# ---------------------------------------------------------------------
#  Yardımcı fonksiyon - Yazan: Bilge Kaan Yazıcı
# ---------------------------------------------------------------------
def lancer_de(faces):
    # "faces" yüzlü bir zar atar: 1 ile faces arasında rastgele sayı döndürür.
    return random.randint(1, faces)


# =====================================================================
#  SINIF 1 : Personnage - Yazan: Ekin Dölcek
#  Oyuncu karakterlerinin ana sınıfı. Guerrier ve Mage bundan türer.
# =====================================================================
class Personnage:

    def __init__(self, nom, pv, ca, bonus_initiative):
        self.nom = nom
        self.pv = pv                          # can puanı (Points de Vie)
        self.pv_max = pv                      # maksimum can
        self.ca = ca                          # zırh sınıfı (Classe d'Armure)
        self.bonus_initiative = bonus_initiative
        self.bonus_attaque = 0                # silah kuşanınca artar
        self.inventaire = []                  # taşınan Objet listesi
        self.initiative = 0                   # savaş başında hesaplanır

    def est_vivant(self):
        # Can 0'dan büyükse karakter hayattadır.
        return self.pv > 0

    def subir_degats(self, degats):
        # Hasar alır; can 0'ın altına düşmez.
        self.pv = self.pv - degats
        if self.pv < 0:
            self.pv = 0
        print(f"      -> {self.nom} perd {degats} PV ({self.pv}/{self.pv_max})")
        if not self.est_vivant():
            print(f"      xx {self.nom} tombe au combat !")

    def soigner(self, montant):
        # İyileşir; can maksimumu geçemez.
        self.pv = self.pv + montant
        if self.pv > self.pv_max:
            self.pv = self.pv_max
        print(f"      ++ {self.nom} récupère des PV ({self.pv}/{self.pv_max})")

    def ramasser(self, objet):
        # Bir eşyayı envantere ekler.
        self.inventaire.append(objet)
        print(f"   {self.nom} ramasse : {objet}")

    def trouver_potion(self):
        # Envanterdeki ilk iksiri döndürür, yoksa None.
        for objet in self.inventaire:
            if objet.type_objet == "potion":
                return objet
        return None

    def attaquer(self, cible):
        # Temel saldırı: d20 + bonus >= hedefin CA'sı ise 1d4 hasar.
        # Alt sınıflar bu metodu kendi kurallarıyla ezer (override).
        jet = lancer_de(20) + self.bonus_attaque
        if jet >= cible.ca:
            degats = lancer_de(4)
            print(f"   {self.nom} frappe {cible.nom} (jet {jet} vs CA {cible.ca})")
            cible.subir_degats(degats)
        else:
            print(f"   {self.nom} rate {cible.nom} (jet {jet} vs CA {cible.ca})")

    def peut_utiliser_capacite(self):
        # Ana sınıfta özel yetenek yok; alt sınıflar ezer.
        return False

    def capacite_speciale(self, cible):
        # Soyut metot: her alt sınıf kendi özel yeteneğini yazmak zorundadır.
        raise NotImplementedError("Chaque classe doit définir sa capacité spéciale")

    def jouer_tour(self, heros, monstres):
        # Karakterin bir turdaki kararı:
        # canı azsa iksir içer, yetenek hazırsa kullanır, yoksa saldırır.
        potion = self.trouver_potion()
        if potion is not None and self.pv <= self.pv_max // 3:
            self + potion                     # __add__ ile iksiri kullan
            return
        cibles = [m for m in monstres if m.est_vivant()]
        if len(cibles) == 0:
            return
        cible = cibles[0]
        if self.peut_utiliser_capacite():
            self.capacite_speciale(cible)
        else:
            self.attaquer(cible)

    def __add__(self, objet):
        # Operatör aşırı yükleme: "heros + objet" -> karakter eşyayı kullanır.
        objet.utiliser(self)
        if objet in self.inventaire:
            self.inventaire.remove(objet)
        return self

    def __lt__(self, autre):
        # Operatör aşırı yükleme: "a < b" inisiyatife göre karşılaştırır.
        return self.initiative < autre.initiative

    def __str__(self):
        return f"{self.nom} [PV {self.pv}/{self.pv_max} | CA {self.ca}]"


# =====================================================================
#  SINIF 2 : Guerrier - Yazan: Furkan Gürkan
#  Personnage'dan miras alır. Her saldırıda öfke biriktirir,
#  öfke 3 olunca "Coup Puissant" (çift hasar) yapar.
# =====================================================================
class Guerrier(Personnage):

    def __init__(self, nom):
        super().__init__(nom, pv=34, ca=15, bonus_initiative=1)
        self.force = 3                        # isabete ve hasara eklenir
        self.rage = 0                         # öfke puanı

    def attaquer(self, cible):
        # Override: kılıç darbesi, d20 + güç ile isabet, 1d10 + güç hasar.
        jet = lancer_de(20) + self.force + self.bonus_attaque
        self.rage = self.rage + 1
        if jet >= cible.ca:
            degats = lancer_de(10) + self.force
            print(f"   {self.nom} donne un coup d'épée à {cible.nom} (jet {jet})")
            cible.subir_degats(degats)
        else:
            print(f"   {self.nom} manque son coup d'épée (jet {jet})")

    def peut_utiliser_capacite(self):
        # Override: öfke 3 veya fazlaysa yetenek hazır.
        return self.rage >= 3

    def capacite_speciale(self, cible):
        # Override: kesin isabet eden, iki kat hasarlı darbe.
        print(f"   *** {self.nom} utilise COUP PUISSANT sur {cible.nom} !")
        degats = (lancer_de(10) + self.force) * 2
        cible.subir_degats(degats)
        self.rage = 0


# =====================================================================
#  SINIF 3 : Mage - Yazan: Ali Eren Yazıcı
#  Personnage'dan miras alır. Mana harcayarak "Boule de Feu" atar.
# =====================================================================
class Mage(Personnage):

    def __init__(self, nom):
        super().__init__(nom, pv=22, ca=12, bonus_initiative=3)
        self.mana = 10                        # büyü enerjisi
        self.puissance_magique = 4            # büyü hasarına eklenir

    def attaquer(self, cible):
        # Override: asa darbesi (1d6); her normal saldırıda 2 mana kazanır.
        jet = lancer_de(20) + self.bonus_attaque
        self.mana = self.mana + 2
        if jet >= cible.ca:
            degats = lancer_de(6)
            print(f"   {self.nom} frappe {cible.nom} avec son bâton (jet {jet})")
            cible.subir_degats(degats)
        else:
            print(f"   {self.nom} rate son coup de bâton (jet {jet})")

    def peut_utiliser_capacite(self):
        # Override: en az 5 mana varsa büyü yapılabilir.
        return self.mana >= 5

    def capacite_speciale(self, cible):
        # Override: zırhı delen ateş topu, 2d6 + büyü gücü hasar, 5 mana harcar.
        print(f"   *** {self.nom} lance une BOULE DE FEU sur {cible.nom} !")
        degats = lancer_de(6) + lancer_de(6) + self.puissance_magique
        cible.subir_degats(degats)
        self.mana = self.mana - 5

    def __str__(self):
        # Override: mana bilgisini de gösterir.
        return super().__str__() + f" mana {self.mana}"


# =====================================================================
#  SINIF 4 : Monstre - Yazan: Ahmet Ata Pişkin
#  Düşmanların ana sınıfı. Gobelin ve Dragon bundan türer.
# =====================================================================
class Monstre:

    def __init__(self, nom, pv, ca, bonus_initiative, bonus_attaque, de_degats):
        self.nom = nom
        self.pv = pv
        self.pv_max = pv
        self.ca = ca
        self.bonus_initiative = bonus_initiative
        self.bonus_attaque = bonus_attaque
        self.de_degats = de_degats            # hasar zarının yüz sayısı
        self.initiative = 0

    def est_vivant(self):
        return self.pv > 0

    def subir_degats(self, degats):
        # Hasar alır; can 0'ın altına düşmez.
        self.pv = self.pv - degats
        if self.pv < 0:
            self.pv = 0
        print(f"      -> {self.nom} perd {degats} PV ({self.pv}/{self.pv_max})")
        if not self.est_vivant():
            print(f"      xx {self.nom} est vaincu !")

    def rugir(self):
        # Savaş başındaki ses; alt sınıflar ezer.
        print(f"   {self.nom} grogne.")

    def attaquer(self, cible):
        # Temel saldırı: d20 + bonus >= CA ise kendi hasar zarı kadar hasar.
        jet = lancer_de(20) + self.bonus_attaque
        if jet >= cible.ca:
            degats = lancer_de(self.de_degats)
            print(f"   {self.nom} attaque {cible.nom} (jet {jet} vs CA {cible.ca})")
            cible.subir_degats(degats)
        else:
            print(f"   {self.nom} rate {cible.nom} (jet {jet} vs CA {cible.ca})")

    def jouer_tour(self, heros, monstres):
        # Hayattaki kahramanlardan rastgele birine saldırır.
        cibles = [h for h in heros if h.est_vivant()]
        if len(cibles) == 0:
            return
        cible = random.choice(cibles)
        self.attaquer(cible)

    def __lt__(self, autre):
        # Operatör aşırı yükleme: inisiyatife göre karşılaştırma.
        return self.initiative < autre.initiative

    def __str__(self):
        return f"{self.nom} [PV {self.pv}/{self.pv_max} | CA {self.ca}]"


# =====================================================================
#  SINIF 5 : Gobelin - Yazan: Seza Faruk Özbay
#  Monstre'dan miras alır. Canı yarıdan az olan hedefe sinsi saldırı yapar.
# =====================================================================
class Gobelin(Monstre):

    def __init__(self, nom):
        super().__init__(nom, pv=12, ca=12, bonus_initiative=2,
                         bonus_attaque=3, de_degats=6)
        self.ruse = 3                         # sinsi saldırı ek hasarı
        self.arme = "dague"                   # kullandığı silah

    def attaquer(self, cible):
        # Override: hedefin canı yarının altındaysa +ruse hasar.
        jet = lancer_de(20) + self.bonus_attaque
        if jet >= cible.ca:
            degats = lancer_de(self.de_degats)
            if cible.pv < cible.pv_max // 2:
                degats = degats + self.ruse
                print(f"   {self.nom} fait une ATTAQUE SOURNOISE sur {cible.nom} !")
            else:
                print(f"   {self.nom} plante sa {self.arme} dans {cible.nom} (jet {jet})")
            cible.subir_degats(degats)
        else:
            print(f"   {self.nom} rate sa {self.arme} (jet {jet})")

    def rugir(self):
        # Override
        print(f"   {self.nom} ricane : 'Hé hé hé... de l'or !'")


# =====================================================================
#  SINIF 6 : Dragon - Yazan: Bilge Kaan Yazıcı
#  Monstre'dan miras alır. Her 3 turda bir tüm kahramanlara ateş püskürtür.
# =====================================================================
class Dragon(Monstre):

    def __init__(self, nom):
        super().__init__(nom, pv=60, ca=15, bonus_initiative=0,
                         bonus_attaque=5, de_degats=10)
        self.compteur_souffle = 0             # ateş nefesi için tur sayacı
        self.degats_souffle = 10              # ateş nefesi gücü

    def souffle_de_feu(self, heros):
        # Hayattaki tüm kahramanlara 1d6 + 5 hasar verir.
        print(f"   *** {self.nom} crache un SOUFFLE DE FEU !")
        for h in heros:
            if h.est_vivant():
                h.subir_degats(lancer_de(6) + self.degats_souffle // 2)

    def jouer_tour(self, heros, monstres):
        # Override: 3. turda ateş nefesi, diğer turlarda normal saldırı.
        self.compteur_souffle = self.compteur_souffle + 1
        if self.compteur_souffle == 3:
            self.souffle_de_feu(heros)
            self.compteur_souffle = 0
        else:
            super().jouer_tour(heros, monstres)

    def rugir(self):
        # Override
        print(f"   {self.nom} rugit : 'ROOOAAARRR ! Qui ose entrer dans ma grotte ?'")


# =====================================================================
#  SINIF 7 : Objet - Yazan: Ata Can Yılmaz
#  Silah ("arme"), zırh ("armure") veya iksir ("potion").
# =====================================================================
class Objet:

    def __init__(self, nom, type_objet, valeur):
        self.nom = nom
        self.type_objet = type_objet          # "arme", "armure" veya "potion"
        self.valeur = valeur                  # etki miktarı

    def utiliser(self, porteur):
        # Eşyanın etkisini karakter üzerinde uygular.
        if self.type_objet == "arme":
            porteur.bonus_attaque = porteur.bonus_attaque + self.valeur
            print(f"   {porteur.nom} s'équipe de {self.nom} (+{self.valeur} attaque)")
        elif self.type_objet == "armure":
            porteur.ca = porteur.ca + self.valeur
            print(f"   {porteur.nom} s'équipe de {self.nom} (+{self.valeur} CA)")
        elif self.type_objet == "potion":
            print(f"   {porteur.nom} boit {self.nom}")
            porteur.soigner(self.valeur)

    def decrire(self):
        # Eşyanın ne işe yaradığını anlatan metni döndürür.
        if self.type_objet == "arme":
            return f"{self.nom} : arme, +{self.valeur} au jet d'attaque"
        if self.type_objet == "armure":
            return f"{self.nom} : armure, +{self.valeur} à la CA"
        return f"{self.nom} : potion, rend {self.valeur} PV"

    def __add__(self, autre):
        # Operatör aşırı yükleme: "potion1 + potion2" -> değerleri toplanmış
        # yeni bir "Grande potion". İksir olmayan eşyalar karıştırılamaz.
        if self.type_objet != "potion" or autre.type_objet != "potion":
            raise ValueError("On ne peut mélanger que deux potions !")
        return Objet("Grande potion", "potion", self.valeur + autre.valeur)

    def __str__(self):
        return f"{self.nom} ({self.type_objet}, {self.valeur})"


# =====================================================================
#  SINIF 8 : Combat - Yazan: Bilge Kaan Yazıcı
#  İnisiyatifi belirler, turları sırayla oynatır, savaşın bitişini yönetir.
# =====================================================================
class Combat:

    def __init__(self, heros, monstres):
        self.heros = heros                    # Personnage listesi
        self.monstres = monstres              # Monstre listesi
        self.numero_tour = 0
        self.ordre = []                       # inisiyatife göre oyun sırası
        self.tour_max = 30                    # sonsuz döngüye karşı sınır

    def lancer_initiative(self):
        # Her savaşçı d20 + inisiyatif bonusu atar, sonra liste sıralanır.
        print("\n=== Jets d'initiative ===")
        self.ordre = self.heros + self.monstres
        for savasci in self.ordre:
            savasci.initiative = lancer_de(20) + savasci.bonus_initiative
            print(f"   {savasci.nom} : {savasci.initiative}")
        self.trier_par_initiative()

    def trier_par_initiative(self):
        # Kabarcık sıralaması (bubble sort), büyükten küçüğe.
        # "<" karşılaştırması __lt__ metodunu çağırır.
        # Karmaşıklık: O(n^2)  (ayrıntılı analiz raporda)
        n = len(self.ordre)
        for i in range(n - 1):
            for j in range(n - 1 - i):
                if self.ordre[j] < self.ordre[j + 1]:
                    gecici = self.ordre[j]
                    self.ordre[j] = self.ordre[j + 1]
                    self.ordre[j + 1] = gecici

    def equipe_vivante(self, equipe):
        # Takımda en az bir kişi hayattaysa True.
        for membre in equipe:
            if membre.est_vivant():
                return True
        return False

    def est_termine(self):
        # Bir takım tamamen yenildiyse veya tur sınırı dolduysa savaş biter.
        if not self.equipe_vivante(self.heros):
            return True
        if not self.equipe_vivante(self.monstres):
            return True
        return self.numero_tour >= self.tour_max

    def jouer_un_tour(self):
        # Sıradaki her canlı savaşçı bir eylem yapar.
        # Çok biçimlilik: nesnenin türüne göre farklı jouer_tour() çalışır.
        self.numero_tour = self.numero_tour + 1
        print(f"\n------------- TOUR {self.numero_tour} -------------")
        for savasci in self.ordre:
            if savasci.est_vivant() and not self.est_termine():
                savasci.jouer_tour(self.heros, self.monstres)

    def afficher_etat(self):
        # Tur sonunda tüm savaşçıların durumunu yazdırır (__str__ kullanılır).
        print("   Etat :")
        for savasci in self.heros + self.monstres:
            print(f"     {savasci}")

    def demarrer(self):
        # Savaşı baştan sona yönetir ve sonucu ilan eder.
        print("=========== LE COMBAT COMMENCE ===========")
        for m in self.monstres:
            m.rugir()
        self.lancer_initiative()
        print("   Ordre de jeu : " + ", ".join([s.nom for s in self.ordre]))
        while not self.est_termine():
            self.jouer_un_tour()
            self.afficher_etat()
        print("\n=========== FIN DU COMBAT ===========")
        if self.equipe_vivante(self.heros) and not self.equipe_vivante(self.monstres):
            print(f"VICTOIRE des héros en {self.numero_tour} tours !")
        elif not self.equipe_vivante(self.heros):
            print(f"DÉFAITE... les monstres l'emportent en {self.numero_tour} tours.")
        else:
            print("Match nul : les deux camps se retirent.")


# =====================================================================
#  ANA PROGRAM (Demo) - Tüm grup
# =====================================================================
if __name__ == "__main__":

    # random.seed(82)    # her seferinde aynı savaş için # işaretini kaldırın

    # Kahramanlar
    arthur = Guerrier("Arthur")
    merlin = Mage("Merlin")

    # Eşyalar
    epee = Objet("Épée longue", "arme", 2)
    bouclier = Objet("Bouclier", "armure", 2)
    potion1 = Objet("Potion de soin", "potion", 8)
    potion2 = Objet("Potion de soin", "potion", 8)
    potion3 = Objet("Potion de soin", "potion", 10)

    print("=========== PRÉPARATION ===========")
    print("   " + epee.decrire())
    arthur = arthur + epee                    # Personnage.__add__ : kılıcı kuşan
    arthur + bouclier                         # kalkanı kuşan
    grande_potion = potion1 + potion2         # Objet.__add__ : 8 + 8 = 16 PV
    merlin.ramasser(grande_potion)
    arthur.ramasser(potion3)

    # Takımlar ve savaş
    heros = [arthur, merlin]
    monstres = [Gobelin("Gobelin Grincheux"), Gobelin("Gobelin Voleur"),
                Dragon("Dragon Rouge")]

    combat = Combat(heros, monstres)
    combat.demarrer()
