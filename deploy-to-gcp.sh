#!/bin/bash

# Script de déploiement automatisé pour GCP
# Projet: deeplearning
# Cluster: cluster1

set -e

echo "🚀 Déploiement de l'application Stress Vocal sur GCP"
echo "=================================================="

# Variables
PROJECT_ID="deeplearning-494313"
CLUSTER_NAME="cluster-stress-vocal"
ZONE="africa-south1-a"
REGION="africa-south1"

# Couleurs pour les messages
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}📋 Configuration:${NC}"
echo "  - Projet: $PROJECT_ID"
echo "  - Cluster: $CLUSTER_NAME"
echo "  - Zone: $ZONE"
echo ""

# Fonction pour vérifier les prérequis
check_prerequisites() {
    echo -e "${YELLOW}🔍 Vérification des prérequis...${NC}"
    
    # Vérifier gcloud
    if ! command -v gcloud &> /dev/null; then
        echo -e "${RED}❌ gcloud CLI n'est pas installé${NC}"
        exit 1
    fi
    
    # Vérifier kubectl
    if ! command -v kubectl &> /dev/null; then
        echo -e "${RED}❌ kubectl n'est pas installé${NC}"
        exit 1
    fi
    
    # Vérifier docker
    if ! command -v docker &> /dev/null; then
        echo -e "${RED}❌ Docker n'est pas installé${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}✅ Tous les prérequis sont satisfaits${NC}"
}

# Fonction pour configurer gcloud
setup_gcloud() {
    echo -e "${YELLOW}🔧 Configuration de gcloud...${NC}"
    
    # Authentification (si nécessaire)
    echo "Vérification de l'authentification..."
    if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | grep -q .; then
        echo "Authentification requise..."
        gcloud auth login
    fi
    
    # Configuration du projet
    gcloud config set project $PROJECT_ID
    
    # Installation du plugin GKE
    gcloud components install gke-gcloud-auth-plugin --quiet
    
    # Connexion au cluster
    gcloud container clusters get-credentials $CLUSTER_NAME --zone $ZONE --project $PROJECT_ID
    
    echo -e "${GREEN}✅ Configuration gcloud terminée${NC}"
}

# Fonction pour activer les services nécessaires
enable_services() {
    echo -e "${YELLOW}🔧 Activation des services GCP...${NC}"
    
    gcloud services enable containerregistry.googleapis.com
    gcloud services enable container.googleapis.com
    
    echo -e "${GREEN}✅ Services activés${NC}"
}

# Fonction pour configurer Docker pour GCR
setup_docker() {
    echo -e "${YELLOW}🐳 Configuration de Docker pour GCR...${NC}"
    
    gcloud auth configure-docker
    
    echo -e "${GREEN}✅ Docker configuré pour GCR${NC}"
}

# Fonction pour construire et pousser les images
build_and_push_images() {
    echo -e "${YELLOW}🏗️ Construction et push des images Docker...${NC}"
    
    # Backend
    echo "Construction de l'image backend..."
    docker build -t gcr.io/$PROJECT_ID/stress-vocal-backend:latest ./backend/
    
    echo "Push de l'image backend..."
    docker push gcr.io/$PROJECT_ID/stress-vocal-backend:latest
    
    # Frontend
    echo "Construction de l'image frontend..."
    docker build -t gcr.io/$PROJECT_ID/stress-vocal-frontend:latest ./frontend/
    
    echo "Push de l'image frontend..."
    docker push gcr.io/$PROJECT_ID/stress-vocal-frontend:latest
    
    echo -e "${GREEN}✅ Images construites et poussées${NC}"
}

# Fonction pour déployer sur Kubernetes
deploy_to_kubernetes() {
    echo -e "${YELLOW}☸️ Déploiement sur Kubernetes...${NC}"
    
    # Créer les namespaces
    echo "Création des namespaces..."
    kubectl apply -f kubernetes/namespaces.yaml
    
    # Déploiement DEV
    echo -e "${BLUE}📦 Déploiement environnement DEV (2 replicas)...${NC}"
    kubectl apply -f kubernetes/dev/
    
    # Déploiement TEST
    echo -e "${BLUE}📦 Déploiement environnement TEST (2 replicas)...${NC}"
    kubectl apply -f kubernetes/test/
    
    # Déploiement PRODUCTION
    echo -e "${BLUE}📦 Déploiement environnement PRODUCTION (3 replicas)...${NC}"
    kubectl apply -f kubernetes/production/
    
    echo -e "${GREEN}✅ Déploiement Kubernetes terminé${NC}"
}

# Fonction pour vérifier le statut des déploiements
check_deployment_status() {
    echo -e "${YELLOW}📊 Vérification du statut des déploiements...${NC}"
    
    echo -e "${BLUE}Environnement DEV:${NC}"
    kubectl get pods -n dev
    kubectl get services -n dev
    
    echo -e "${BLUE}Environnement TEST:${NC}"
    kubectl get pods -n test
    kubectl get services -n test
    
    echo -e "${BLUE}Environnement PRODUCTION:${NC}"
    kubectl get pods -n production
    kubectl get services -n production
}

# Fonction pour obtenir les URLs d'accès
get_access_urls() {
    echo -e "${YELLOW}🌐 Récupération des URLs d'accès...${NC}"
    
    echo -e "${BLUE}URLs d'accès aux applications:${NC}"
    
    # DEV
    DEV_IP=$(kubectl get service stress-frontend-service-dev -n dev -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || echo "En cours...")
    echo "  DEV: http://$DEV_IP:8501"
    
    # TEST
    TEST_IP=$(kubectl get service stress-frontend-service-test -n test -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || echo "En cours...")
    echo "  TEST: http://$TEST_IP:8501"
    
    # PRODUCTION
    PROD_IP=$(kubectl get service stress-frontend-service-prod -n production -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || echo "En cours...")
    echo "  PRODUCTION: http://$PROD_IP:8501"
    
    echo ""
    echo -e "${YELLOW}Note: Les IPs externes peuvent prendre quelques minutes à être assignées${NC}"
}

# Fonction principale
main() {
    echo -e "${GREEN}🎯 Début du déploiement...${NC}"
    
    check_prerequisites
    setup_gcloud
    enable_services
    setup_docker
    build_and_push_images
    deploy_to_kubernetes
    
    echo ""
    echo -e "${GREEN}🎉 Déploiement terminé avec succès!${NC}"
    echo ""
    
    check_deployment_status
    echo ""
    get_access_urls
    
    echo ""
    echo -e "${GREEN}✨ Votre application Stress Vocal est maintenant déployée sur GCP!${NC}"
}

# Exécution du script principal
main "$@"