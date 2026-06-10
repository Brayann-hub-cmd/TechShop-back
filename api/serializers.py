from rest_framework import serializers
from .models import (
    Utilisateur,
    Administrateur,
    Client,
    Categorie,
    ProduitElectronique,
    Panier,
    LignePanier,
    Commande,
    LigneCommande,
    Paiement,
    Livraison,
)

class RegisterClientSerializer(serializers.ModelSerializer):
    mot_de_passe = serializers.CharField(write_only=True)

    class Meta:
        model = Client
        fields = ["id", "nom", "email", "mot_de_passe", "adresse_livraison", "telephone"]
        read_only_fields = ["id"]

class RegisterAdminSerializer(serializers.ModelSerializer):
    mot_de_passe = serializers.CharField(write_only=True)

    class Meta:
        model = Administrateur
        fields = ["id", "nom", "email", "mot_de_passe", "permissions"]
        read_only_fields = ["id"]

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    mot_de_passe = serializers.CharField(write_only=True)

class CategorieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categorie
        fields = ["id", "nom", "description"]
        read_only_fields = ["id"]

class ProduitSerializer(serializers.ModelSerializer):
    categorie_nom = serializers.CharField(source="categorie.nom", read_only=True)
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ProduitElectronique
        fields = ["id", "nom", "description", "prix", "stock", "categorie", "categorie_nom", "image", "image_url"]
        read_only_fields = ["id", "image_url"]

    def get_image_url(self, obj):
        request = self.context.get("request")
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None

class LignePanierSerializer(serializers.ModelSerializer):
    produit_nom = serializers.CharField(source="produit.nom", read_only=True)

    class Meta:
        model = LignePanier
        fields = ["id", "produit", "produit_nom", "quantite", "prix_unitaire"]
        read_only_fields = ["id", "prix_unitaire"]


class PanierSerializer(serializers.ModelSerializer):
    lignes = LignePanierSerializer(many=True, read_only=True)

    class Meta:
        model = Panier
        fields = ["id", "total", "lignes"]
        read_only_fields = ["id", "total"]

class LigneCommandeSerializer(serializers.ModelSerializer):
    produit_nom = serializers.CharField(source="produit.nom", read_only=True)

    class Meta:
        model = LigneCommande
        fields = ["id", "produit", "produit_nom", "quantite", "prix_unitaire"]
        read_only_fields = ["id", "prix_unitaire"]


class CommandeSerializer(serializers.ModelSerializer):
    lignes = LigneCommandeSerializer(many=True, read_only=True)
    client_nom = serializers.CharField(source="client.nom", read_only=True)

    class Meta:
        model = Commande
        fields = [
            "id", "client", "client_nom", "montant_total",
            "date_commande", "statut", "lignes",
        ]
        read_only_fields = ["id", "client", "montant_total", "date_commande"]


class CommandeCreateSerializer(serializers.Serializer):
    adresse_livraison = serializers.CharField()

class PaiementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Paiement
        fields = ["id", "commande", "montant", "mode_paiement", "date_paiement", "statut"]
        read_only_fields = ["id", "montant", "date_paiement", "statut"]


class PaiementValiderSerializer(serializers.Serializer):
    paiement_id = serializers.UUIDField()


class LivraisonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Livraison
        fields = ["id", "commande", "adresse_livraison", "date_livraison", "numero_colis"]
        read_only_fields = ["id", "commande"]
