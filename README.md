# CampusHub – End-to-End DevOps Capstone

A student-record management application used to demonstrate a reproducible software delivery lifecycle: source control, automated tests, containerization, Kubernetes deployment, infrastructure automation, observability, security scanning and Blue-Green traffic switching.

## 1. Prerequisites

- Windows 10/11 with WSL2 enabled, or Linux/macOS
- Git
- Python 3.12+ (for local development)
- Docker Desktop (or Docker Engine + Compose)
- For later phases: Jenkins, kubectl, Minikube, Ansible, Trivy

## 2. Run locally

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Open http://localhost:5000. Health endpoint: http://localhost:5000/health.

## 3. Run with Docker

```bash
docker compose up --build -d
docker compose ps
```

Open http://localhost:5000. Stop with `docker compose down`. Persistent SQLite data is stored in the Compose volume.

## 4. Run tests

```bash
pip install -r requirements.txt
pytest -q
```

## 5. Kubernetes (Minikube)

Build the image in Minikube's Docker environment:

```bash
minikube start
minikube docker-env
# PowerShell: & minikube -p minikube docker-env --shell powershell | Invoke-Expression
# Bash: eval $(minikube -p minikube docker-env)
docker build -t campushub:local .
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/deployment-blue.yaml
kubectl apply -f k8s/service.yaml
kubectl get pods -n campushub
minikube service campushub -n campushub
```

For Blue-Green demonstration, deploy green, wait for readiness, then switch the Service selector:

```bash
kubectl apply -f k8s/deployment-green.yaml
kubectl rollout status deployment/campushub-green -n campushub
kubectl apply -f k8s/blue-green-switch-green.yaml
```

Rollback traffic to blue by applying `k8s/service.yaml`.

## 6. Ansible

From the `ansible` directory, after Minikube and kubectl are working:

```bash
ansible-playbook -i inventory.ini deploy.yml
```

## 7. Monitoring

Start the application on port 5000, then:

```bash
docker compose -f monitoring/docker-compose.monitoring.yml up -d
```

Prometheus: http://localhost:9090. Grafana: http://localhost:3000 (initial local demo login is admin/admin; change it immediately).

Prometheus scrapes Flask metrics from `host.docker.internal:5000`. If running outside Docker Desktop, update the target in `monitoring/prometheus.yml`.

## 8. Centralized logging (ELK)

```bash
docker compose -f logging/docker-compose.logging.yml up -d
```

Elasticsearch: http://localhost:9200; Kibana: http://localhost:5601. This compose file is a local demonstration profile with Elasticsearch security disabled; do not expose it to a public network.

## 9. Jenkins pipeline

Create a Jenkins Pipeline job pointing to this Git repository and use the included `Jenkinsfile`. The Jenkins agent needs Python 3, Docker CLI/daemon access and Trivy installed. Configure credentials in Jenkins Credentials, never in source code. The current pipeline tests and builds/scans the image; publishing and cluster deployment should be enabled only after registry and cluster credentials are configured.

## 10. Security and production notes

- Use Trivy to scan the built image: `trivy image campushub:local`.
- SonarQube can be added as a quality gate in Jenkins after a server and project token are configured.
- Replace all demo secrets; use a secrets manager for production.
- This starter uses SQLite to keep the first run simple. For a production-like multi-replica deployment, migrate to managed PostgreSQL/MySQL with persistent storage and database migrations before scaling.
- The ELK compose profile is intentionally local-only and disables Elasticsearch authentication for ease of lab demonstration.
- Blue-Green manifests demonstrate traffic switching. Both versions use the same starter image until a new image tag is built and assigned to the green Deployment.

## 11. Suggested evidence for the report

Capture genuine screenshots of: GitHub repository and commit history; app dashboard; successful pytest output; Docker containers; Jenkins stages; Trivy scan; Kubernetes pods/services; Blue-Green switch and rollback; Prometheus targets; Grafana dashboard; Kibana index; Ansible playbook recap.

## 12. Troubleshooting

- Docker not running: start Docker Desktop and wait until its engine is ready.
- Port already in use: change the host-side port in the relevant Compose file.
- Kubernetes image pull error: build the image inside Minikube's Docker environment as shown above.
- App cannot connect to database: this starter defaults to SQLite; verify the mounted `/data` volume for the Compose run.
