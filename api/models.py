import uuid
from django.db import models


class Utilisateur(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    mot_de_passe = models.CharField(max_length=255) 

    class Meta:
        db_table = "utilisateur"

    def __str__(self):
        return f"{self.nom} ({self.email})"


class Administrateur(Utilisateur):
    permissions = models.TextField(blank=True, default="")

    class Meta:
        db_table = "administrateur"


class Client(Utilisateur):
    adresse_livraison = models.TextField(blank=True, default="")
    telephone = models.CharField(max_length=20, blank=True, default="")

    class Meta:
        db_table = "client"


class Categorie(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")

    class Meta:
        db_table = "categorie"

    def __str__(self):
        return self.nom


class ProduitElectronique(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    prix = models.FloatField()
    stock = models.IntegerField(default=0)
    image = models.ImageField(upload_to="produits/", null=True, blank=True)
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.SET_NULL,
        null=True,
        related_name="produits",
    )

    class Meta:
        db_table = "produit_electronique"

    def __str__(self):
        return self.nom


class Panier(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client = models.OneToOneField(
        Client, on_delete=models.CASCADE, related_name="panier"
    )
    total = models.FloatField(default=0.0)

    class Meta:
        db_table = "panier"

    def __str__(self):
        return f"Panier de {self.client.nom}"


class LignePanier(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    panier = models.ForeignKey(
        Panier, on_delete=models.CASCADE, related_name="lignes"
    )
    produit = models.ForeignKey(
        ProduitElectronique, on_delete=models.CASCADE, related_name="lignes_panier"
    )
    quantite = models.IntegerField(default=1)
    prix_unitaire = models.FloatField()

    class Meta:
        db_table = "ligne_panier"


class Commande(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client = models.ForeignKey(
        Client, on_delete=models.CASCADE, related_name="commandes"
    )
    montant_total = models.FloatField()
    date_commande = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(
        max_length=50,
        choices=[
            ("en_attente", "En attente"),
            ("confirmee", "Confirmée"),
            ("en_livraison", "En livraison"),
            ("livree", "Livrée"),
            ("annulee", "Annulée"),
        ],
        default="en_attente",
    )

    class Meta:
        db_table = "commande"

    def __str__(self):
        return f"Commande {self.id} - {self.client.nom}"


class LigneCommande(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    commande = models.ForeignKey(
        Commande, on_delete=models.CASCADE, related_name="lignes"
    )
    produit = models.ForeignKey(
        ProduitElectronique,
        on_delete=models.SET_NULL,
        null=True,
        related_name="lignes_commande",
    )
    quantite = models.IntegerField()
    prix_unitaire = models.FloatField()

    class Meta:
        db_table = "ligne_commande"


class Paiement(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    commande = models.ForeignKey(
        Commande, on_delete=models.CASCADE, related_name="paiements"
    )
    montant = models.FloatField()
    mode_paiement = models.CharField(
        max_length=50,
        choices=[
            ("mobile_money", "Mobile Money"),
            ("carte", "Carte bancaire"),
            ("especes", "Espèces"),
        ],
    )
    date_paiement = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(
        max_length=50,
        choices=[
            ("en_attente", "En attente"),
            ("valide", "Validé"),
            ("echoue", "Échoué"),
        ],
        default="en_attente",
    )

    class Meta:
        db_table = "paiement"

    def __str__(self):
        return f"Paiement {self.id} - {self.montant} FCFA"


class Livraison(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    commande = models.OneToOneField(
        Commande, on_delete=models.CASCADE, related_name="livraison"
    )
    adresse_livraison = models.TextField()
    date_livraison = models.DateField(null=True, blank=True)
    numero_colis = models.CharField(max_length=100, blank=True, default="")

    class Meta:
        db_table = "livraison"

    def __str__(self):
        return f"Livraison commande {self.commande.id}"
