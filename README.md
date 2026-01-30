# Téel Tier List Application

Application Web de gestion de tier lists d'entreprises avec FastAPI et Clean Architecture.

## Fonctionnalités

- ✅ Inscription et connexion utilisateurs (JWT)
- ✅ Gestion de tier lists avec 5 catégories
- ✅ Ajout de logos d'entreprise (API REST + Logo.dev)
- ✅ Export PDF avec stockage MinIO S3
- ✅ Paiement Stripe (Sandbox)
- ✅ Documentation Swagger

## Architecture

Le projet suit les principes de Clean Architecture :

```
src/
├── domain/          # Entités et règles métier
├── application/     # Cas d'usage
├── infrastructure/  # Implémentations techniques
└── presentation/    # API REST FastAPI
```

## Installation

1. Cloner le projet
2. Créer un environnement virtuel :
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

3. Installer les dépendances :
```bash
pip install -r requirements.txt
```

4. Configurer les variables d'environnement :
```bash
copy .env.example .env
# Éditer .env avec vos clés API
```

5. Lancer MySQL et MinIO avec Docker Compose :
```bash
docker-compose up -d
```

Ou individuellement :
```bash
# MySQL
docker run --name mysql-tierlist -e MYSQL_ROOT_PASSWORD=password -e MYSQL_DATABASE=tierlist_db -p 3306:3306 -d mysql:8.0

# MinIO
docker run -p 9000:9000 -p 9001:9001 --name minio -e MINIO_ROOT_USER=minioadmin -e MINIO_ROOT_PASSWORD=minioadmin quay.io/minio/minio server /data --console-address ":9001"
```

6. Lancer l'application :
```bash
python -m src.main
```

## Documentation API

Swagger UI : http://localhost:8080/swagger-ui/index.html
ReDoc : http://localhost:8080/redoc

## Tests

```bash
pytest
```

## Limites

- Maximum 10 logos d'entreprise en base
- 5 catégories pour la tier list
- Export PDF nécessite paiement Stripe validé
