# =================================================================
# 1. Environment Setup
# =================================================================
.PHONY: setup venv requirements

setup:
	@echo "--- Installing dependencies ---"
	pip install -r requirements.txt
	@echo "Setup complete. Run 'source venv/bin/activate' to start development."

# =================================================================
# 2. Docker Setup
# =================================================================
.PHONY: build docker-compose up

build:
	@echo "Building Docker images..."
	docker-compose build

docker-compose: build
	@echo "Starting services (FastAPI and Qdrant)..."
	docker-compose up -d

# =================================================================
# 3. Running the Application
# =================================================================
run:
	@echo "Starting the FastAPI service..."
	docker-compose run --rm rag-backend python src/app.py

# =================================================================
# 4. Cleanup
# =================================================================
clean:
	@echo "Stopping and removing containers..."
	docker-compose down -v
