# Setup Instructions

## Quick Start

### 1. Environment Setup
```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 2. Configuration
```bash
# Copy template
mv config.example.yaml config.yaml

# Edit configuration
nano config.yaml
```

### 3. Run Coordinator
```bash
python -m core.coordinator
```

### 4. Register Agents
```bash
python -m agents.specialist.register
python -m agents.interface.register
```

## Development Environment

### Debug Mode
```bash
DEBUG=true python -m core.coordinator
```

### Test Run
```bash
TEST_MODE=true python -m core.coordinator --scenario=load_test
```

### Agent Simulation
```bash
# Simulate multiple agents
python -m tests.simulate_agents --count=5 --scenario=collaborative_research
```

## API Endpoints

### Coordinator Service
- POST /task: Submit new task
- GET /status/{task_id}: Check task status
- GET /results/{task_id}: Retrieve results

### Agent Registration
- POST /agents/register: Register new agent
- POST /agents/{agent_id}/heartbeat: Agent status update

## Deployment

### Docker Setup
```bash
# Build image
docker build -t immersiverareones .

# Run container
docker run -dp 8080:8080 immersiverareones
```

### Kubernetes Deployment
```bash
# Apply deployment
kubectl apply -f kubernetes/deployment.yaml

# Access service
minikube service coordinator-service
```

## Monitoring

### Dashboard
```bash
# Start monitoring
cd monitoring
python -m dashboard
```

### Metrics Endpoints
- GET /metrics: Prometheus metrics
- GET /health: Service health check
- GET /agent-status: All agent statuses

## Troubleshooting

### Common Issues
1. **Connection Refused**: Check if coordinator is running
2. **Agent Timeout**: Increase timeout in config.yaml
3. **Data Format Errors**: Validate messages against schema

### Log Analysis
```bash
# View real-time logs
python -m core.coordinator --log-level=DEBUG

# Analyze performance logs
python -m utils.analyze_logs --since=1h
```

### Recovery Procedures
```bash
# Rebuild knowledge base
python -m core.knowledge_base --rebuild

# Reset task queue  
python -m core.task_management --reset-queue
```

