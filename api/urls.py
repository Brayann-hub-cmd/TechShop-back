from django.urls import path
from .views import (
    RegisterClientView,
    LoginView,
    CategorieListView,
    CategorieDetailView,
    ProduitListView,
    ProduitDetailView,
    PanierView,
    PanierAjouterView,
    PanierSupprimerLigneView,
    ValiderPanierView,
    CommandeListView,
    CommandeDetailView,
    AnnulerCommandeView,
    PaiementView,
    PaiementValiderView,
    LivraisonDetailView,
)

urlpatterns = [
    path("auth/register/", RegisterClientView.as_view(), name="register"),
    path("auth/login/", LoginView.as_view(), name="login"),

    path("categories/", CategorieListView.as_view(), name="categorie-list"),
    path("categories/<uuid:pk>/", CategorieDetailView.as_view(), name="categorie-detail"),

    path("produits/", ProduitListView.as_view(), name="produit-list"),
    path("produits/<uuid:pk>/", ProduitDetailView.as_view(), name="produit-detail"),

    path("panier/", PanierView.as_view(), name="panier"),
    path("panier/ajouter/", PanierAjouterView.as_view(), name="panier-ajouter"),
    path("panier/supprimer/<uuid:ligne_id>/", PanierSupprimerLigneView.as_view(), name="panier-supprimer-ligne"),
    path("panier/vider/", ValiderPanierView.as_view(), name="panier-vider"),

    path("commandes/", CommandeListView.as_view(), name="commande-list"),
    path("commandes/<uuid:pk>/", CommandeDetailView.as_view(), name="commande-detail"),
    path("commandes/<uuid:pk>/annuler/", AnnulerCommandeView.as_view(), name="commande-annuler"),

    path("paiements/", PaiementView.as_view(), name="paiement"),
    path("paiements/<uuid:pk>/valider/", PaiementValiderView.as_view(), name="paiement-valider"),

    path("livraisons/<uuid:commande_id>/", LivraisonDetailView.as_view(), name="livraison-detail"),
]
