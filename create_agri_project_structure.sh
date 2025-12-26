#!/bin/bash

# Base project directory in the home folder
PROJECT_DIR="$HOME/agri_pipeline_project"

echo "Creating project structure at: $PROJECT_DIR"

# Create base directory
mkdir -p $PROJECT_DIR

# ---------------------------
# Docker folders
# ---------------------------
mkdir -p $PROJECT_DIR/docker/airflow/dags/utils
mkdir -p $PROJECT_DIR/docker/airflow/airflow_config
mkdir -p $PROJECT_DIR/docker/kafka/config
mkdir -p $PROJECT_DIR/docker/kafka/scripts
mkdir -p $PROJECT_DIR/docker/spark/jobs
mkdir -p $PROJECT_DIR/docker/spark/utils
mkdir -p $PROJECT_DIR/docker/grafana/dashboards
mkdir -p $PROJECT_DIR/docker/grafana/datasource
mkdir -p $PROJECT_DIR/docker/postgres

# ---------------------------
# Data Lake directories
# ---------------------------
mkdir -p $PROJECT_DIR/data/raw/weather
mkdir -p $PROJECT_DIR/data/raw/soil
mkdir -p $PROJECT_DIR/data/raw/rice
mkdir -p $PROJECT_DIR/data/raw/wheat

mkdir -p $PROJECT_DIR/data/processed/weather
mkdir -p $PROJECT_DIR/data/processed/soil
mkdir -p $PROJECT_DIR/data/processed/vegetation
mkdir -p $PROJECT_DIR/data/processed/agro_metrics
mkdir -p $PROJECT_DIR/data/processed/feature_vectors

mkdir -p $PROJECT_DIR/data/predictions/rice
mkdir -p $PROJECT_DIR/data/predictions/wheat

mkdir -p $PROJECT_DIR/data/models

# ---------------------------
# Source code directories
# ---------------------------
mkdir -p $PROJECT_DIR/src/synthetic_data
mkdir -p $PROJECT_DIR/src/monitoring
mkdir -p $PROJECT_DIR/src/ml
mkdir -p $PROJECT_DIR/src/utils

# ---------------------------
# Notebooks
# ---------------------------
mkdir -p $PROJECT_DIR/notebooks

# ---------------------------
# Root files placeholders
# ---------------------------
touch $PROJECT_DIR/docker-compose.yml
touch $PROJECT_DIR/README.md
touch $PROJECT_DIR/.env
touch $PROJECT_DIR/requirements.txt

echo "Folder structure created successfully!"
