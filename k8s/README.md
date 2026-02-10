# Get Embeddings Service — Kubernetes

## Namespace

Все ресурсы в namespace `mllab`.

## Развёртывание

```bash
# из корня проекта get_embeddings
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

## Доступ к сервису

- **Внутри кластера:** `http://get-embeddings.mllab.svc.cluster.local:8000`
- **Снаружи (NodePort):** `http://<NODE_IP>:30080`

Узнать IP ноды:
```bash
kubectl get nodes -o wide
```

Тест с хоста (подставьте IP ноды):
```bash
curl http://<NODE_IP>:30080/health
```

Тест скриптом с NodePort:
```bash
# порт-форвард на локальный 8000 (опционально)
kubectl port-forward -n mllab svc/get-embeddings 8000:8000 &
uv run python scripts/test_api.py

# или указать URL ноды
uv run python scripts/test_api.py --url http://<NODE_IP>:30080
```
