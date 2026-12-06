# =====================================================================
#  MAT231 - Algorithmes et Programmation Avancée I  |  Projet Final - Grup 1
#  Konu : "Moteur de combat RPG" - D&D mantığında sıra tabanlı savaş simülasyonu
# ---------------------------------------------------------------------
#  ÇALIŞTIRMA:
#     Terminalde bu dosyanın bulunduğu klasöre gidip şunu yazın:
#         python3 combat_rpg.py        (Windows'ta: python combat_rpg.py)
#     Python 3.6 veya üstü yeterlidir, ek kütüphane gerekmez.
#     Her çalıştırmada zarlar farklı geleceği için savaş da farklı olur.
#     Aynı savaşı tekrar görmek için en alttaki random.seed(...) satırını açın.
# ---------------------------------------------------------------------
#  SINIF DAĞILIMI (kim hangi sınıfı yazdı):
#     Kişi 1 : Ekin Dölcek      ->  Personnage   (oyuncu ana sınıfı)
#     Kişi 2 : Furkan Gürkan    ->  Guerrier     (Personnage'dan miras)
#     Kişi 3 : Ali Eren Yazıcı  ->  Mage         (Personnage'dan miras)
#     Kişi 4 : Ahmet Ata Pişkin ->  Monstre      (düşman ana sınıfı)
#     Kişi 5 : Seza Faruk Özbay ->  Gobelin      (Monstre'dan miras)
#     Kişi 6 : Ata Can Yılmaz   ->  Objet        (silah / zırh / iksir)
#     Kişi 7 : Bilge Kaan Yazıcı ->  Dragon (Monstre'dan miras) ve Combat
#                                     (+ lancer_de fonksiyonu)
# ---------------------------------------------------------------------
#  İSTENEN OOP ÖZELLİKLERİ NEREDE?
#     Kalıtım (inheritance)        : Guerrier, Mage -> Personnage
#                                    Gobelin, Dragon -> Monstre
#     Üzerine yazma (overriding)   : attaquer, capacite_speciale,
#                                    peut_utiliser_capacite, rugir, jouer_tour
#     Operatör aşırı yükleme       : Personnage.__add__  (heros + objet)
#                                    Objet.__add__       (potion + potion)
#                                    __lt__              (initiative sıralaması)
#                                    __str__             (print ile yazdırma)
#     Çok biçimlilik (polymorphism): Combat, her savaşçı için sadece
#                                    "savasci.jouer_tour(...)" çağırır;
#                                    nesnenin türüne göre farklı kod çalışır.
# =====================================================================

import random
# random modülünü içe aktarıyoruz; zar atışları için randint fonksiyonunu kullanacağız.


# =====================================================================
#  ORTAK YARDIMCI FONKSİYON  —  Yazan: Kişi 7 (Bilge Kaan Yazıcı)
# =====================================================================
def lancer_de(faces):
    # "lancer_de" = zar at. faces = zarın yüz sayısı (6, 20 gibi).
    return random.randint(1, faces)
    # 1 ile faces arasında (ikisi de dahil) rastgele bir tam sayı döndürür.
    # Örnek: lancer_de(20) -> 1..20 arası bir d20 zarı.


# =====================================================================
#  SINIF 1 : Personnage (Oyuncu karakteri ana sınıfı)  —  Yazan: Kişi 1 (Ekin Dölcek)
#  Tüm oyuncu karakterlerinin ortak nitelik ve metotlarını tanımlar.
#  Guerrier ve Mage bu sınıftan miras alır.
# =====================================================================
class Personnage:
    # Oyuncu karakterleri için ana (üst) sınıfı tanımlıyoruz.

    def __init__(self, nom, pv, ca, bonus_initiative):
        # Yapıcı metot: yeni bir karakter oluşturulurken otomatik çalışır.
        self.nom = nom
        # Karakterin adı (örnek: "Arthur").
        self.pv = pv
        # PV = Points de Vie = can puanı; 0 olunca karakter düşer.
        self.pv_max = pv
        # Başlangıçtaki can puanını saklıyoruz; iyileşme bunu geçemez.
        self.ca = ca
        # CA = Classe d'Armure = zırh sınıfı; düşman zarı bunu geçerse isabet eder.
        self.bonus_initiative = bonus_initiative
        # Çeviklik bonusu; savaş başında atılan d20 zarına eklenir.
        self.bonus_attaque = 0
        # Saldırı zarına eklenen bonus; silah kuşanınca artar.
        self.inventaire = []
        # Envanter: karakterin taşıdığı Objet nesnelerinin listesi (başta boş).
        self.initiative = 0
        # Savaş başında hesaplanacak inisiyatif skoru (sırayı belirler).

    def est_vivant(self):
        # Karakter hayatta mı? True / False döndürür.
        return self.pv > 0
        # Can puanı 0'dan büyükse hayattadır.

    def subir_degats(self, degats):
        # "subir_degats" = hasar almak. degats kadar can düşer.
        self.pv = self.pv - degats
        # Hasarı can puanından çıkarıyoruz.
        if self.pv < 0:
            # Can puanı eksiye düştüyse...
            self.pv = 0
            # ...0'a sabitliyoruz (eksi can olmaz).
        print(f"      -> {self.nom} perd {degats} PV ({self.pv}/{self.pv_max})")
        # Ekrana kimin ne kadar can kaybettiğini yazıyoruz.
        if not self.est_vivant():
            # Eğer bu hasarla karakter öldüyse...
            print(f"      xx {self.nom} tombe au combat !")
            # ...düştüğünü ekrana yazıyoruz.

    def soigner(self, montant):
        # "soigner" = iyileştirmek. montant kadar can ekler.
        self.pv = self.pv + montant
        # Can puanına iyileşme miktarını ekliyoruz.
        if self.pv > self.pv_max:
            # Eğer maksimum canı aştıysa...
            self.pv = self.pv_max
            # ...maksimum cana eşitliyoruz.
        print(f"      ++ {self.nom} récupère des PV ({self.pv}/{self.pv_max})")
        # İyileşmeyi ekrana yazıyoruz.

    def ramasser(self, objet):
        # "ramasser" = yerden almak. Bir eşyayı envantere ekler.
        self.inventaire.append(objet)
        # Eşyayı envanter listesinin sonuna ekliyoruz.
        print(f"   {self.nom} ramasse : {objet}")
        # Hangi eşyayı aldığını ekrana yazıyoruz.

    def trouver_potion(self):
        # Envanterde iksir var mı diye arar; varsa ilkini, yoksa None döndürür.
        for objet in self.inventaire:
            # Envanterdeki her eşyaya tek tek bakıyoruz.
            if objet.type_objet == "potion":
                # Eşyanın türü iksir ise...
                return objet
                # ...bu iksiri döndürüp fonksiyondan çıkıyoruz.
        return None
        # Döngü bitti ve iksir bulunamadıysa None (hiçbir şey) döndürüyoruz.

    def attaquer(self, cible):
        # Temel saldırı. cible = hedef (bir Monstre nesnesi).
        # Alt sınıflar (Guerrier, Mage) bu metodu kendi kurallarıyla EZER (override).
        jet = lancer_de(20) + self.bonus_attaque
        # d20 zarı atıp saldırı bonusunu ekliyoruz.
        if jet >= cible.ca:
            # Zar sonucu hedefin zırhına eşit veya büyükse isabet.
            degats = lancer_de(4)
            # Silahsız temel hasar: 1d4.
            print(f"   {self.nom} frappe {cible.nom} (jet {jet} vs CA {cible.ca})")
            # Saldırının isabet ettiğini yazıyoruz.
            cible.subir_degats(degats)
            # Hedefin hasar almasını sağlıyoruz.
        else:
            # Zar zırhı geçemediyse...
            print(f"   {self.nom} rate {cible.nom} (jet {jet} vs CA {cible.ca})")
            # ...ıskaladığını yazıyoruz.

    def peut_utiliser_capacite(self):
        # Özel yetenek kullanılabilir mi? Ana sınıfta her zaman False.
        return False
        # Alt sınıflar bu metodu ezip kendi koşullarını yazar (öfke, mana...).

    def capacite_speciale(self, cible):
        # Özel yetenek. Ana sınıfta tanımsızdır (soyut metot gibi davranır).
        raise NotImplementedError("Chaque classe doit définir sa capacité spéciale")
        # Alt sınıf bu metodu yazmazsa program hata verir; böylece yazmak zorunlu olur.

    def jouer_tour(self, heros, monstres):
        # Karakterin bir turda ne yapacağına karar veren metot.
        # Combat sınıfı sadece bunu çağırır (çok biçimlilik buradan başlar).
        potion = self.trouver_potion()
        # Envanterde iksir var mı diye bakıyoruz.
        if potion is not None and self.pv <= self.pv_max // 3:
            # İksir varsa ve can 1/3'ün altına düştüyse...
            self + potion
            # ...iksiri içiyoruz. Burada + operatörü __add__ metodunu çağırır.
            return
            # İksir içmek bu turun eylemi; tur burada biter.
        cibles = [m for m in monstres if m.est_vivant()]
        # Hayatta olan canavarların listesini çıkarıyoruz.
        if len(cibles) == 0:
            # Saldıracak canavar kalmadıysa...
            return
            # ...hiçbir şey yapmadan turu bitiriyoruz.
        cible = cibles[0]
        # İlk hayattaki canavarı hedef seçiyoruz.
        if self.peut_utiliser_capacite():
            # Özel yetenek hazırsa (alt sınıfa göre değişir)...
            self.capacite_speciale(cible)
            # ...özel yeteneği kullanıyoruz.
        else:
            # Hazır değilse...
            self.attaquer(cible)
            # ...normal saldırı yapıyoruz (alt sınıfın attaquer'ı çalışır).

    def __add__(self, objet):
        # OPERATÖR AŞIRI YÜKLEME: "heros + objet" yazınca bu metot çalışır.
        # Anlamı: karakter eşyayı kullanır / kuşanır.
        objet.utiliser(self)
        # Eşyanın etkisini karakter üzerinde uyguluyoruz.
        if objet in self.inventaire:
            # Eşya envanterdeyse...
            self.inventaire.remove(objet)
            # ...kullanıldığı için envanterden çıkarıyoruz.
        return self
        # Karakterin kendisini döndürüyoruz (heros = heros + objet de yazılabilsin).

    def __lt__(self, autre):
        # OPERATÖR AŞIRI YÜKLEME: "a < b" yazınca bu metot çalışır.
        # İki savaşçıyı inisiyatif skoruna göre karşılaştırır.
        return self.initiative < autre.initiative
        # Kimin inisiyatifi küçükse o "daha küçük" sayılır.

    def __str__(self):
        # print(karakter) yazınca ekranda görünecek metni belirler.
        return f"{self.nom} [PV {self.pv}/{self.pv_max} | CA {self.ca}]"
        # Örnek çıktı: Arthur [PV 30/30 | CA 16]


# =====================================================================
#  SINIF 2 : Guerrier (Savaşçı)  —  Yazan: Kişi 2 (Furkan Gürkan)
#  Personnage'dan miras alır. Güçlü yakın dövüşçü; her saldırıda
#  öfke (rage) biriktirir, öfke dolunca "Coup Puissant" yapar.
# =====================================================================
class Guerrier(Personnage):
    # Guerrier sınıfı Personnage sınıfından MİRAS alır (kalıtım).

    def __init__(self, nom):
        # Savaşçı oluştururken sadece isim veriyoruz, diğer değerler sabit.
        super().__init__(nom, pv=34, ca=15, bonus_initiative=1)
        # super() ile üst sınıfın (Personnage) yapıcısını çağırıyoruz.
        # Savaşçı: çok canlı (34 PV), sağlam zırhlı (CA 15), biraz yavaş (+1).
        self.force = 3
        # Savaşçıya özel nitelik: güç; hem isabete hem hasara eklenir.
        self.rage = 0
        # Savaşçıya özel nitelik: öfke puanı; her saldırıda 1 artar.

    def attaquer(self, cible):
        # ÜZERİNE YAZMA (override): Personnage.attaquer yerine bu çalışır.
        jet = lancer_de(20) + self.force + self.bonus_attaque
        # d20 + güç + silah bonusu.
        self.rage = self.rage + 1
        # Her saldırıda öfke 1 artar (ıskalasa bile).
        if jet >= cible.ca:
            # İsabet kontrolü.
            degats = lancer_de(10) + self.force
            # Savaşçı hasarı: 1d10 + güç.
            print(f"   {self.nom} donne un coup d'épée à {cible.nom} (jet {jet})")
            # Kılıç darbesini ekrana yazıyoruz.
            cible.subir_degats(degats)
            # Hedef hasar alır.
        else:
            # Iskaladıysa...
            print(f"   {self.nom} manque son coup d'épée (jet {jet})")
            # ...ıskaladığını yazıyoruz.

    def peut_utiliser_capacite(self):
        # ÜZERİNE YAZMA: Savaşçı, öfkesi 3 olunca özel yeteneği kullanabilir.
        return self.rage >= 3
        # Öfke 3 veya fazlaysa True döner.

    def capacite_speciale(self, cible):
        # ÜZERİNE YAZMA: Savaşçının özel yeteneği "Coup Puissant" (güçlü darbe).
        print(f"   *** {self.nom} utilise COUP PUISSANT sur {cible.nom} !")
        # Yeteneğin kullanıldığını ekrana yazıyoruz.
        degats = (lancer_de(10) + self.force) * 2
        # Zar atmadan kesin isabet; hasar normalin iki katı.
        cible.subir_degats(degats)
        # Hedef hasar alır.
        self.rage = 0
        # Yetenek kullanıldı, öfke sıfırlanır.


# =====================================================================
#  SINIF 3 : Mage (Büyücü)  —  Yazan: Kişi 3 (Ali Eren Yazıcı)
#  Personnage'dan miras alır. Zayıf ama büyü gücü yüksek;
#  mana harcayarak "Boule de Feu" (ateş topu) atar.
# =====================================================================
class Mage(Personnage):
    # Mage sınıfı Personnage sınıfından MİRAS alır.

    def __init__(self, nom):
        # Büyücü oluştururken sadece isim veriyoruz.
        super().__init__(nom, pv=22, ca=12, bonus_initiative=3)
        # Üst sınıfın yapıcısı: az can (22), zayıf zırh (12), çevik (+3).
        self.mana = 10
        # Büyücüye özel nitelik: büyü enerjisi.
        self.puissance_magique = 4
        # Büyücüye özel nitelik: büyü hasarına eklenen güç.

    def attaquer(self, cible):
        # ÜZERİNE YAZMA: Büyücünün normal saldırısı asa (bâton) darbesidir.
        jet = lancer_de(20) + self.bonus_attaque
        # d20 + silah bonusu (büyücü güçlü değil, güç bonusu yok).
        self.mana = self.mana + 2
        # Normal saldırı yaparken 2 mana toplar (dinlenmiş sayılır).
        if jet >= cible.ca:
            # İsabet kontrolü.
            degats = lancer_de(6)
            # Asa hasarı: 1d6.
            print(f"   {self.nom} frappe {cible.nom} avec son bâton (jet {jet})")
            # Asa darbesini yazıyoruz.
            cible.subir_degats(degats)
            # Hedef hasar alır.
        else:
            # Iskaladıysa...
            print(f"   {self.nom} rate son coup de bâton (jet {jet})")
            # ...ıskaladığını yazıyoruz.

    def peut_utiliser_capacite(self):
        # ÜZERİNE YAZMA: En az 5 mana varsa ateş topu atabilir.
        return self.mana >= 5
        # Mana 5 veya fazlaysa True.

    def capacite_speciale(self, cible):
        # ÜZERİNE YAZMA: Büyücünün özel yeteneği "Boule de Feu".
        print(f"   *** {self.nom} lance une BOULE DE FEU sur {cible.nom} !")
        # Büyünün atıldığını yazıyoruz.
        degats = lancer_de(6) + lancer_de(6) + self.puissance_magique
        # Büyü zırhı deler, zar gerekmez; hasar: 2d6 + büyü gücü.
        cible.subir_degats(degats)
        # Hedef hasar alır.
        self.mana = self.mana - 5
        # Büyü 5 mana harcar.

    def __str__(self):
        # ÜZERİNE YAZMA: Büyücüyü yazdırırken manasını da gösteriyoruz.
        return super().__str__() + f" mana {self.mana}"
        # Üst sınıfın metnine mana bilgisini ekliyoruz.


# =====================================================================
#  SINIF 4 : Monstre (Düşman ana sınıfı)  —  Yazan: Kişi 4 (Ahmet Ata Pişkin)
#  Oyunculardan ayrı bir ana sınıftır. Gobelin ve Dragon bundan türer.
# =====================================================================
class Monstre:
    # Tüm canavarlar için ana (üst) sınıf.

    def __init__(self, nom, pv, ca, bonus_initiative, bonus_attaque, de_degats):
        # Yapıcı metot: canavarın tüm değerleri parametre olarak verilir.
        self.nom = nom
        # Canavarın adı.
        self.pv = pv
        # Can puanı.
        self.pv_max = pv
        # Maksimum can puanı.
        self.ca = ca
        # Zırh sınıfı.
        self.bonus_initiative = bonus_initiative
        # İnisiyatif (çeviklik) bonusu.
        self.bonus_attaque = bonus_attaque
        # Saldırı zarına eklenen bonus.
        self.de_degats = de_degats
        # Hasar zarının yüz sayısı (örnek: 6 ise 1d6 hasar verir).
        self.initiative = 0
        # Savaş başında hesaplanacak inisiyatif skoru.

    def est_vivant(self):
        # Canavar hayatta mı?
        return self.pv > 0
        # Can 0'dan büyükse True.

    def subir_degats(self, degats):
        # Canavarın hasar alması (Personnage'daki ile aynı mantık).
        self.pv = self.pv - degats
        # Hasarı candan düşüyoruz.
        if self.pv < 0:
            # Eksiye düştüyse...
            self.pv = 0
            # ...0'a sabitliyoruz.
        print(f"      -> {self.nom} perd {degats} PV ({self.pv}/{self.pv_max})")
        # Kaybedilen canı yazıyoruz.
        if not self.est_vivant():
            # Öldüyse...
            print(f"      xx {self.nom} est vaincu !")
            # ...yenildiğini yazıyoruz.

    def rugir(self):
        # "rugir" = kükremek. Savaş başında canavarın sesi. Alt sınıflar ezer.
        print(f"   {self.nom} grogne.")
        # Ana sınıfta basit bir homurtu.

    def attaquer(self, cible):
        # Canavarın temel saldırısı. cible = bir Personnage.
        jet = lancer_de(20) + self.bonus_attaque
        # d20 + saldırı bonusu.
        if jet >= cible.ca:
            # İsabet kontrolü.
            degats = lancer_de(self.de_degats)
            # Hasar: canavarın kendi hasar zarı.
            print(f"   {self.nom} attaque {cible.nom} (jet {jet} vs CA {cible.ca})")
            # Saldırıyı yazıyoruz.
            cible.subir_degats(degats)
            # Kahraman hasar alır.
        else:
            # Iskaladıysa...
            print(f"   {self.nom} rate {cible.nom} (jet {jet} vs CA {cible.ca})")
            # ...ıskaladığını yazıyoruz.

    def jouer_tour(self, heros, monstres):
        # Canavarın tur davranışı: rastgele bir kahramana saldırır.
        cibles = [h for h in heros if h.est_vivant()]
        # Hayatta olan kahramanları listeliyoruz.
        if len(cibles) == 0:
            # Hayatta kahraman yoksa...
            return
            # ...turu bitiriyoruz.
        cible = random.choice(cibles)
        # Listeden rastgele bir hedef seçiyoruz.
        self.attaquer(cible)
        # Hedefe saldırıyoruz (alt sınıfın attaquer'ı çalışır).

    def __lt__(self, autre):
        # OPERATÖR AŞIRI YÜKLEME: inisiyatife göre "<" karşılaştırması.
        return self.initiative < autre.initiative
        # Böylece canavar ve kahraman aynı listede sıralanabilir.

    def __str__(self):
        # print(canavar) yazınca görünecek metin.
        return f"{self.nom} [PV {self.pv}/{self.pv_max} | CA {self.ca}]"
        # Örnek: Dragon Rouge [PV 60/60 | CA 15]


# =====================================================================
#  SINIF 5 : Gobelin  —  Yazan: Kişi 5 (Seza Faruk Özbay)
#  Monstre'dan miras alır. Zayıf ama sinsi: hedefin canı azsa
#  "attaque sournoise" (sinsi saldırı) ile ekstra hasar verir.
# =====================================================================
class Gobelin(Monstre):
    # Gobelin sınıfı Monstre sınıfından MİRAS alır.

    def __init__(self, nom):
        # Goblin oluştururken sadece isim veriyoruz.
        super().__init__(nom, pv=12, ca=12, bonus_initiative=2,
                         bonus_attaque=3, de_degats=6)
        # Üst sınıfın yapıcısı: az can, hızlı, 1d6 hasar.
        self.ruse = 3
        # Goblin'e özel nitelik: sinsi saldırıda eklenen ekstra hasar.
        self.arme = "dague"
        # Goblin'e özel nitelik: kullandığı silahın adı (hançer).

    def attaquer(self, cible):
        # ÜZERİNE YAZMA: Goblin zayıflamış hedefe daha çok vurur.
        jet = lancer_de(20) + self.bonus_attaque
        # d20 + saldırı bonusu.
        if jet >= cible.ca:
            # İsabet kontrolü.
            degats = lancer_de(self.de_degats)
            # Normal hasar 1d6.
            if cible.pv < cible.pv_max // 2:
                # Hedefin canı yarının altındaysa...
                degats = degats + self.ruse
                # ...sinsi saldırı bonusu ekliyoruz.
                print(f"   {self.nom} fait une ATTAQUE SOURNOISE sur {cible.nom} !")
                # Sinsi saldırıyı yazıyoruz.
            else:
                # Hedef hâlâ sağlıklıysa...
                print(f"   {self.nom} plante sa {self.arme} dans {cible.nom} (jet {jet})")
                # ...normal hançer saldırısını yazıyoruz.
            cible.subir_degats(degats)
            # Kahraman hasar alır.
        else:
            # Iskaladıysa...
            print(f"   {self.nom} rate sa {self.arme} (jet {jet})")
            # ...ıskaladığını yazıyoruz.

    def rugir(self):
        # ÜZERİNE YAZMA: Goblin'in kendine özgü sesi.
        print(f"   {self.nom} ricane : 'Hé hé hé... de l'or !'")
        # Goblin kıkırdar.


# =====================================================================
#  SINIF 6 : Dragon  —  Yazan: Kişi 7 (Bilge Kaan Yazıcı)
#  Monstre'dan miras alır. Çok güçlü; her 3 turda bir
#  "souffle de feu" (ateş nefesi) ile TÜM kahramanlara vurur.
# =====================================================================
class Dragon(Monstre):
    # Dragon sınıfı Monstre sınıfından MİRAS alır.

    def __init__(self, nom):
        # Ejderha oluştururken sadece isim veriyoruz.
        super().__init__(nom, pv=60, ca=15, bonus_initiative=0,
                         bonus_attaque=5, de_degats=10)
        # Üst sınıfın yapıcısı: çok can, sağlam zırh, yavaş, 1d10 hasar.
        self.compteur_souffle = 0
        # Ejderhaya özel nitelik: ateş nefesi için tur sayacı.
        self.degats_souffle = 10
        # Ejderhaya özel nitelik: ateş nefesinin sabit hasar kısmı.

    def souffle_de_feu(self, heros):
        # Ejderhanın özel yeteneği: tüm kahramanlara alan hasarı.
        print(f"   *** {self.nom} crache un SOUFFLE DE FEU !")
        # Ateş nefesini yazıyoruz.
        for h in heros:
            # Her kahraman için...
            if h.est_vivant():
                # ...hayattaysa...
                h.subir_degats(lancer_de(6) + self.degats_souffle // 2)
                # ...1d6 + 5 hasar veriyoruz.

    def jouer_tour(self, heros, monstres):
        # ÜZERİNE YAZMA: Ejderha her 3. turda ateş püskürtür, diğer turlarda pençe atar.
        self.compteur_souffle = self.compteur_souffle + 1
        # Sayacı 1 artırıyoruz.
        if self.compteur_souffle == 3:
            # Sayaç 3 olduysa...
            self.souffle_de_feu(heros)
            # ...ateş nefesi kullanıyoruz.
            self.compteur_souffle = 0
            # Sayacı sıfırlıyoruz.
        else:
            # Diğer turlarda...
            super().jouer_tour(heros, monstres)
            # ...üst sınıfın (Monstre) davranışını kullanıyoruz: rastgele hedefe saldırı.

    def rugir(self):
        # ÜZERİNE YAZMA: Ejderhanın kükremesi.
        print(f"   {self.nom} rugit : 'ROOOAAARRR ! Qui ose entrer dans ma grotte ?'")
        # Ejderha kükrer.


# =====================================================================
#  SINIF 7 : Objet (Eşya: silah / zırh / iksir)  —  Yazan: Kişi 6 (Ata Can Yılmaz)
#  Karakterin saldırı, savunma veya can değeri üzerinde etki yapar.
# =====================================================================
class Objet:
    # Eşya sınıfı.

    def __init__(self, nom, type_objet, valeur):
        # Yapıcı metot.
        self.nom = nom
        # Eşyanın adı (örnek: "Épée longue").
        self.type_objet = type_objet
        # Türü: "arme" (silah), "armure" (zırh) veya "potion" (iksir).
        self.valeur = valeur
        # Etki değeri: silahta saldırı bonusu, zırhta CA bonusu, iksirde can.

    def utiliser(self, porteur):
        # Eşyayı bir karaktere uygular. porteur = eşyayı kullanan Personnage.
        if self.type_objet == "arme":
            # Silahsa...
            porteur.bonus_attaque = porteur.bonus_attaque + self.valeur
            # ...saldırı bonusunu artırıyoruz.
            print(f"   {porteur.nom} s'équipe de {self.nom} (+{self.valeur} attaque)")
            # Kuşanmayı yazıyoruz.
        elif self.type_objet == "armure":
            # Zırhsa...
            porteur.ca = porteur.ca + self.valeur
            # ...zırh sınıfını artırıyoruz.
            print(f"   {porteur.nom} s'équipe de {self.nom} (+{self.valeur} CA)")
            # Kuşanmayı yazıyoruz.
        elif self.type_objet == "potion":
            # İksirse...
            print(f"   {porteur.nom} boit {self.nom}")
            # ...içtiğini yazıyoruz.
            porteur.soigner(self.valeur)
            # Karakteri iksir değeri kadar iyileştiriyoruz.

    def decrire(self):
        # Eşyanın ne işe yaradığını açıklayan metni döndürür.
        if self.type_objet == "arme":
            # Silah açıklaması.
            return f"{self.nom} : arme, +{self.valeur} au jet d'attaque"
            # Metni döndürüyoruz.
        if self.type_objet == "armure":
            # Zırh açıklaması.
            return f"{self.nom} : armure, +{self.valeur} à la CA"
            # Metni döndürüyoruz.
        return f"{self.nom} : potion, rend {self.valeur} PV"
        # Geriye sadece iksir kalıyor; iksir açıklaması.

    def __add__(self, autre):
        # OPERATÖR AŞIRI YÜKLEME: "potion1 + potion2" -> yeni, daha güçlü bir iksir.
        if self.type_objet != "potion" or autre.type_objet != "potion":
            # İki eşyadan biri bile iksir değilse...
            raise ValueError("On ne peut mélanger que deux potions !")
            # ...hata veriyoruz: sadece iksirler karıştırılabilir.
        return Objet("Grande potion", "potion", self.valeur + autre.valeur)
        # İki iksirin değerlerini toplayıp yeni bir Objet döndürüyoruz.

    def __str__(self):
        # print(objet) yazınca görünecek metin.
        return f"{self.nom} ({self.type_objet}, {self.valeur})"
        # Örnek: Potion de soin (potion, 8)


# =====================================================================
#  SINIF 8 : Combat (Savaş yöneticisi)  —  Yazan: Kişi 7 (Bilge Kaan Yazıcı)
#  İnisiyatif zarlarını atar, sırayı belirler, turları sırayla
#  işletir ve savaşın bitip bitmediğini kontrol eder.
# =====================================================================
class Combat:
    # Savaşı yöneten sınıf.

    def __init__(self, heros, monstres):
        # Yapıcı metot. heros ve monstres birer listedir.
        self.heros = heros
        # Kahraman takımı (Personnage nesneleri listesi).
        self.monstres = monstres
        # Canavar takımı (Monstre nesneleri listesi).
        self.numero_tour = 0
        # Kaçıncı turda olduğumuzu tutan sayaç.
        self.ordre = []
        # İnisiyatife göre sıralanmış tüm savaşçılar (kim önce oynar).
        self.tour_max = 30
        # Sonsuz döngüye girmemek için en fazla 30 tur oynanır.

    def lancer_initiative(self):
        # Her savaşçı için d20 + inisiyatif bonusu atar.
        print("\n=== Jets d'initiative ===")
        # Başlık yazıyoruz.
        self.ordre = self.heros + self.monstres
        # İki listeyi birleştirip tek bir savaşçı listesi yapıyoruz.
        for savasci in self.ordre:
            # Her savaşçı için...
            savasci.initiative = lancer_de(20) + savasci.bonus_initiative
            # ...d20 atıp bonusunu ekliyoruz.
            print(f"   {savasci.nom} : {savasci.initiative}")
            # Sonucu yazıyoruz.
        self.trier_par_initiative()
        # Listeyi büyükten küçüğe sıralıyoruz.

    def trier_par_initiative(self):
        # self.ordre listesini inisiyatife göre BÜYÜKTEN KÜÇÜĞE sıralar.
        # Basit "kabarcık sıralaması" (bubble sort) kullanıyoruz.
        # (Raporda Big O analizi bu fonksiyon için yapılmıştır: O(n^2))
        n = len(self.ordre)
        # Listedeki savaşçı sayısı.
        for i in range(n - 1):
            # Dış döngü: n-1 kez tüm listeden geçiyoruz.
            for j in range(n - 1 - i):
                # İç döngü: sondaki i eleman zaten yerinde, onlara bakmıyoruz.
                if self.ordre[j] < self.ordre[j + 1]:
                    # Soldaki, sağdakinden küçükse (burada __lt__ çalışır)...
                    gecici = self.ordre[j]
                    # ...soldakini geçici değişkende saklıyoruz,
                    self.ordre[j] = self.ordre[j + 1]
                    # sağdakini sola alıyoruz,
                    self.ordre[j + 1] = gecici
                    # saklanan elemanı sağa koyuyoruz (yer değiştirme).

    def equipe_vivante(self, equipe):
        # Bir takımda hayatta olan en az bir kişi var mı?
        for membre in equipe:
            # Takımdaki her üyeye bakıyoruz.
            if membre.est_vivant():
                # Biri bile hayattaysa...
                return True
                # ...takım hâlâ savaşta.
        return False
        # Hiç kimse hayatta değilse takım yenilmiştir.

    def est_termine(self):
        # Savaş bitti mi? (bir takım tamamen yenildiyse veya tur sınırı dolduysa)
        if not self.equipe_vivante(self.heros):
            # Kahramanların hepsi düştüyse...
            return True
            # ...savaş bitti.
        if not self.equipe_vivante(self.monstres):
            # Canavarların hepsi yenildiyse...
            return True
            # ...savaş bitti.
        return self.numero_tour >= self.tour_max
        # Tur sınırına ulaşıldıysa da savaş biter.

    def jouer_un_tour(self):
        # Tek bir turu oynatır: sıradaki her savaşçı bir eylem yapar.
        self.numero_tour = self.numero_tour + 1
        # Tur sayacını artırıyoruz.
        print(f"\n------------- TOUR {self.numero_tour} -------------")
        # Tur başlığını yazıyoruz.
        for savasci in self.ordre:
            # İnisiyatif sırasıyla her savaşçı için...
            if savasci.est_vivant() and not self.est_termine():
                # ...hayattaysa ve savaş hâlâ sürüyorsa...
                savasci.jouer_tour(self.heros, self.monstres)
                # ...ÇOK BİÇİMLİLİK: Guerrier, Mage, Gobelin veya Dragon olmasına
                # göre farklı jouer_tour / attaquer metotları çalışır.

    def afficher_etat(self):
        # Tur sonunda iki takımın durumunu yazdırır.
        print("   Etat :")
        # Başlık.
        for savasci in self.heros + self.monstres:
            # Tüm savaşçılar için...
            print(f"     {savasci}")
            # ...__str__ metodu sayesinde düzgün bir satır yazdırıyoruz.

    def demarrer(self):
        # Savaşı baştan sona yöneten ana metot.
        print("=========== LE COMBAT COMMENCE ===========")
        # Açılış başlığı.
        for m in self.monstres:
            # Her canavar için...
            m.rugir()
            # ...kükreme metodu (çok biçimli: her türün sesi farklı).
        self.lancer_initiative()
        # İnisiyatif zarlarını atıp sırayı belirliyoruz.
        print("   Ordre de jeu : " + ", ".join([s.nom for s in self.ordre]))
        # Oyun sırasını yazıyoruz.
        while not self.est_termine():
            # Savaş bitmediği sürece...
            self.jouer_un_tour()
            # ...bir tur oynatıyoruz,
            self.afficher_etat()
            # ...ve durumu yazdırıyoruz.
        print("\n=========== FIN DU COMBAT ===========")
        # Kapanış başlığı.
        if self.equipe_vivante(self.heros) and not self.equipe_vivante(self.monstres):
            # Kahramanlar ayakta, canavarlar yenildiyse...
            print(f"VICTOIRE des héros en {self.numero_tour} tours !")
            # ...zafer.
        elif not self.equipe_vivante(self.heros):
            # Kahramanların hepsi düştüyse...
            print(f"DÉFAITE... les monstres l'emportent en {self.numero_tour} tours.")
            # ...yenilgi.
        else:
            # Tur sınırı dolduysa...
            print("Match nul : les deux camps se retirent.")
            # ...berabere.


# =====================================================================
#  ANA PROGRAM (Demo)  —  Tüm grup
#  Nesneleri oluşturur, eşyaları dağıtır ve savaşı başlatır.
# =====================================================================
if __name__ == "__main__":
    # Bu blok sadece dosya doğrudan çalıştırılınca çalışır (import edilince değil).

    # random.seed(42)
    # Bu satırın başındaki # işaretini silerseniz her seferinde aynı savaş olur
    # (sunumda aynı sonucu göstermek için faydalı).

    arthur = Guerrier("Arthur")
    # Guerrier sınıfından bir nesne (savaşçı) oluşturuyoruz.
    merlin = Mage("Merlin")
    # Mage sınıfından bir nesne (büyücü) oluşturuyoruz.

    epee = Objet("Épée longue", "arme", 2)
    # Bir silah oluşturuyoruz: saldırıya +2.
    bouclier = Objet("Bouclier", "armure", 2)
    # Bir zırh oluşturuyoruz: CA'ya +2.
    potion1 = Objet("Potion de soin", "potion", 8)
    # 8 can veren bir iksir.
    potion2 = Objet("Potion de soin", "potion", 8)
    # Bir tane daha.
    potion3 = Objet("Potion de soin", "potion", 10)
    # 10 can veren bir iksir.

    print("=========== PRÉPARATION ===========")
    # Hazırlık başlığı.
    print("   " + epee.decrire())
    # Silahın açıklamasını yazdırıyoruz (decrire metodu).
    arthur = arthur + epee
    # OPERATÖR AŞIRI YÜKLEME: Personnage.__add__ -> Arthur kılıcı kuşanır.
    arthur + bouclier
    # Arthur kalkanı kuşanır (sonucu atamaya gerek yok, nesne değişti).
    grande_potion = potion1 + potion2
    # OPERATÖR AŞIRI YÜKLEME: Objet.__add__ -> iki iksir birleşir (16 can).
    merlin.ramasser(grande_potion)
    # Merlin büyük iksiri envanterine alır.
    arthur.ramasser(potion3)
    # Arthur normal iksiri envanterine alır.

    heros = [arthur, merlin]
    # Kahraman takımı.
    monstres = [Gobelin("Gobelin Grincheux"), Gobelin("Gobelin Voleur"),
                Dragon("Dragon Rouge")]
    # Canavar takımı: iki goblin ve bir ejderha.

    combat = Combat(heros, monstres)
    # Combat nesnesini oluşturuyoruz.
    combat.demarrer()
    # Savaşı başlatıyoruz!
