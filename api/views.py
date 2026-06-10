import bcrypt
import jwt
from datetime import datetime, timedelta

from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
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
from .serializers import (
    RegisterClientSerializer,
    LoginSerializer,
    CategorieSerializer,
    ProduitSerializer,
    PanierSerializer,
    LignePanierSerializer,
    CommandeSerializer,
    CommandeCreateSerializer,
    PaiementSerializer,
    LivraisonSerializer,
)

def generate_token(user_id: str, role: str) -> str:
    payload = {
        "user_id": str(user_id),
        "role": role,
        "exp": datetime.utcnow() + timedelta(hours=24),
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")

def decode_token(request):
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None
    token = auth_header.split(" ")[1]
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def get_client_from_token(request):
    payload = decode_token(request)
    if not payload or payload.get("role") != "client":
        return None, Response(
            {"error": "Authentification requise (client)."},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    try:
        client = Client.objects.get(id=payload["user_id"])
        return client, None
    except Client.DoesNotExist:
        return None, Response({"error": "Client introuvable."}, status=status.HTTP_404_NOT_FOUND)

def get_admin_from_token(request):
    payload = decode_token(request)
    if not payload or payload.get("role") != "admin":
        return None, Response(
            {"error": "Accès réservé aux administrateurs."},
            status=status.HTTP_403_FORBIDDEN,
        )
    try:
        admin = Administrateur.objects.get(id=payload["user_id"])
        return admin, None
    except Administrateur.DoesNotExist:
        return None, Response({"error": "Admin introuvable."}, status=status.HTTP_404_NOT_FOUND)

class RegisterClientView(APIView):
    def post(self, request):
        serializer = RegisterClientSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        if Client.objects.filter(email=data["email"]).exists():
            return Response({"error": "Email déjà utilisé."}, status=status.HTTP_400_BAD_REQUEST)

        hashed = bcrypt.hashpw(data["mot_de_passe"].encode(), bcrypt.gensalt()).decode()
        client = Client.objects.create(
            nom=data["nom"],
            email=data["email"],
            mot_de_passe=hashed,
            adresse_livraison=data.get("adresse_livraison", ""),
            telephone=data.get("telephone", ""),
        )
        Panier.objects.create(client=client)  # panier auto à l'inscription
        token = generate_token(client.id, "client")
        return Response({"token": token, "user_id": str(client.id)}, status=status.HTTP_201_CREATED)

class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data["email"]
        mdp = serializer.validated_data["mot_de_passe"]

        # Cherche dans Client puis Administrateur
        user = None
        role = None
        try:
            user = Client.objects.get(email=email)
            role = "client"
        except Client.DoesNotExist:
            try:
                user = Administrateur.objects.get(email=email)
                role = "admin"
            except Administrateur.DoesNotExist:
                return Response({"error": "Identifiants invalides."}, status=status.HTTP_401_UNAUTHORIZED)

        if not bcrypt.checkpw(mdp.encode(), user.mot_de_passe.encode()):
            return Response({"error": "Identifiants invalides."}, status=status.HTTP_401_UNAUTHORIZED)

        token = generate_token(user.id, role)
        return Response({"token": token, "role": role, "user_id": str(user.id)})

class CategorieListView(APIView):
    def get(self, request):
        categories = Categorie.objects.all()
        return Response(CategorieSerializer(categories, many=True).data)

    def post(self, request):
        admin, err = get_admin_from_token(request)
        if err:
            return err
        serializer = CategorieSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        categorie = serializer.save()
        return Response(CategorieSerializer(categorie).data, status=status.HTTP_201_CREATED)

class CategorieDetailView(APIView):
    def get(self, request, pk):
        cat = get_object_or_404(Categorie, pk=pk)
        return Response(CategorieSerializer(cat).data)

    def put(self, request, pk):
        admin, err = get_admin_from_token(request)
        if err:
            return err
        cat = get_object_or_404(Categorie, pk=pk)
        serializer = CategorieSerializer(cat, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        admin, err = get_admin_from_token(request)
        if err:
            return err
        cat = get_object_or_404(Categorie, pk=pk)
        cat.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class ProduitListView(APIView):
    def get(self, request):
        produits = ProduitElectronique.objects.select_related("categorie").all()
        return Response(ProduitSerializer(produits, many=True, context={"request": request}).data)

    def post(self, request):
        admin, err = get_admin_from_token(request)
        if err:
            return err
        serializer = ProduitSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        produit = serializer.save()
        return Response(ProduitSerializer(produit, context={"request": request}).data, status=status.HTTP_201_CREATED)

class ProduitDetailView(APIView):
    def get(self, request, pk):
        produit = get_object_or_404(ProduitElectronique, pk=pk)
        return Response(ProduitSerializer(produit, context={"request": request}).data)

    def put(self, request, pk):
        admin, err = get_admin_from_token(request)
        if err:
            return err
        produit = get_object_or_404(ProduitElectronique, pk=pk)
        serializer = ProduitSerializer(produit, data=request.data, partial=True, context={"request": request})
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        serializer.save()
        return Response(serializer.data)
    
class PanierView(APIView):
    def get(self, request):
        client, err = get_client_from_token(request)
        if err:
            return err
        panier = get_object_or_404(Panier, client=client)
        return Response(PanierSerializer(panier).data)

class PanierAjouterView(APIView):
    def post(self, request):
        client, err = get_client_from_token(request)
        if err:
            return err

        produit_id = request.data.get("produit_id")
        quantite = int(request.data.get("quantite", 1))

        produit = get_object_or_404(ProduitElectronique, pk=produit_id)
        if produit.stock < quantite:
            return Response({"error": "Stock insuffisant."}, status=status.HTTP_400_BAD_REQUEST)

        panier = get_object_or_404(Panier, client=client)
        ligne, created = LignePanier.objects.get_or_create(
            panier=panier,
            produit=produit,
            defaults={"quantite": quantite, "prix_unitaire": produit.prix},
        )
        if not created:
            ligne.quantite += quantite
            ligne.save()

        # Recalcul total
        panier.total = sum(l.quantite * l.prix_unitaire for l in panier.lignes.all())
        panier.save()

        return Response(PanierSerializer(panier).data)

class PanierSupprimerLigneView(APIView):
    def delete(self, request, ligne_id):
        client, err = get_client_from_token(request)
        if err:
            return err

        panier = get_object_or_404(Panier, client=client)
        ligne = get_object_or_404(LignePanier, pk=ligne_id, panier=panier)
        ligne.delete()

        panier.total = sum(l.quantite * l.prix_unitaire for l in panier.lignes.all())
        panier.save()

        return Response(PanierSerializer(panier).data)

class ValiderPanierView(APIView):
    def post(self, request):
        client, err = get_client_from_token(request)
        if err:
            return err
        panier = get_object_or_404(Panier, client=client)
        panier.lignes.all().delete()
        panier.total = 0
        panier.save()
        return Response({"message": "Panier vidé."})

class CommandeListView(APIView):
    def get(self, request):
        payload = decode_token(request)
        if not payload:
            return Response({"error": "Non authentifié."}, status=status.HTTP_401_UNAUTHORIZED)

        if payload["role"] == "admin":
            commandes = Commande.objects.prefetch_related("lignes__produit").all()
        else:
            client = get_object_or_404(Client, pk=payload["user_id"])
            commandes = Commande.objects.prefetch_related("lignes__produit").filter(client=client)

        return Response(CommandeSerializer(commandes, many=True).data)

    def post(self, request):
        client, err = get_client_from_token(request)
        if err:
            return err

        serializer = CommandeCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        panier = get_object_or_404(Panier, client=client)
        if not panier.lignes.exists():
            return Response({"error": "Panier vide."}, status=status.HTTP_400_BAD_REQUEST)

        commande = Commande.objects.create(
            client=client,
            montant_total=panier.total,
        )

        for ligne in panier.lignes.all():
            LigneCommande.objects.create(
                commande=commande,
                produit=ligne.produit,
                quantite=ligne.quantite,
                prix_unitaire=ligne.prix_unitaire,
            )
            # Décrémentation du stock
            ligne.produit.stock -= ligne.quantite
            ligne.produit.save()

        Livraison.objects.create(
            commande=commande,
            adresse_livraison=serializer.validated_data["adresse_livraison"],
        )

        # Vider le panier
        panier.lignes.all().delete()
        panier.total = 0
        panier.save()

        return Response(CommandeSerializer(commande).data, status=status.HTTP_201_CREATED)

class CommandeDetailView(APIView):
    def get(self, request, pk):
        payload = decode_token(request)
        if not payload:
            return Response({"error": "Non authentifié."}, status=status.HTTP_401_UNAUTHORIZED)
        commande = get_object_or_404(Commande, pk=pk)
        return Response(CommandeSerializer(commande).data)

    def put(self, request, pk):
        """Admin → modifier le statut d'une commande."""
        admin, err = get_admin_from_token(request)
        if err:
            return err
        commande = get_object_or_404(Commande, pk=pk)
        nouveau_statut = request.data.get("statut")
        if nouveau_statut:
            commande.statut = nouveau_statut
            commande.save()
        return Response(CommandeSerializer(commande).data)

class AnnulerCommandeView(APIView):
    def post(self, request, pk):
        client, err = get_client_from_token(request)
        if err:
            return err
        commande = get_object_or_404(Commande, pk=pk, client=client)
        if commande.statut not in ["en_attente", "confirmee"]:
            return Response(
                {"error": "Impossible d'annuler cette commande."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        commande.statut = "annulee"
        commande.save()
        return Response({"message": "Commande annulée."})

class PaiementView(APIView):
    def post(self, request):
        client, err = get_client_from_token(request)
        if err:
            return err

        commande_id = request.data.get("commande_id")
        commande = get_object_or_404(Commande, pk=commande_id, client=client)

        serializer = PaiementSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        paiement = Paiement.objects.create(
            commande=commande,
            montant=commande.montant_total,
            mode_paiement=serializer.validated_data["mode_paiement"],
        )
        return Response(PaiementSerializer(paiement).data, status=status.HTTP_201_CREATED)

class PaiementValiderView(APIView):
    def post(self, request, pk):
        admin, err = get_admin_from_token(request)
        if err:
            return err
        paiement = get_object_or_404(Paiement, pk=pk)
        paiement.statut = "valide"
        paiement.save()
        # Mise à jour statut commande
        paiement.commande.statut = "confirmee"
        paiement.commande.save()
        return Response(PaiementSerializer(paiement).data)

class LivraisonDetailView(APIView):
    def get(self, request, commande_id):
        payload = decode_token(request)
        if not payload:
            return Response({"error": "Non authentifié."}, status=status.HTTP_401_UNAUTHORIZED)
        livraison = get_object_or_404(Livraison, commande__id=commande_id)
        return Response(LivraisonSerializer(livraison).data)

    def put(self, request, commande_id):
        """Admin → mettre à jour le numéro de colis et la date."""
        admin, err = get_admin_from_token(request)
        if err:
            return err
        livraison = get_object_or_404(Livraison, commande__id=commande_id)
        serializer = LivraisonSerializer(livraison, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        serializer.save()
        return Response(serializer.data)
