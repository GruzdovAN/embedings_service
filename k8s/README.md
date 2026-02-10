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
- **Снаружи (NodePort):** `http://<NODE_IP>:30081`

Узнать IP ноды:
```bash
kubectl get nodes -o wide
# для Minikube:
minikube ip
```

Тест с хоста (подставьте IP ноды; для Minikube обычно 192.168.49.2):
```bash
curl http://<NODE_IP>:30081/health
```

Тест скриптом с NodePort:
```bash
# порт-форвард на локальный 8000 (опционально)
kubectl port-forward -n mllab svc/get-embeddings 8000:8000 &
uv run python scripts/test_api.py

# или указать URL ноды
uv run python scripts/test_api.py --url http://<NODE_IP>:30081
```

## Почему не работает NodePort (Connection refused)

Запусти диагностику:

```bash
./scripts/check_nodeport.sh
# или с другим namespace:
./scripts/check_nodeport.sh mllab
```

**Частые причины:**

1. **Нет endpoints** — под не в состоянии Ready (readiness probe не проходит или под перезапускается). Тогда Service не знает, куда слать трафик. Смотри `kubectl get endpoints -n mllab get-embeddings` и логи пода: `kubectl logs -n mllab -l app=get-embeddings --tail=50`.

2. **Файрвол на ноде** — порт 30081 закрыт на самой ноде. На ноде проверь: `sudo ss -tlnp | grep 30081` или открой порт в iptables/firewalld.

3. **Сервис не NodePort** — после смены манифеста нужно применить: `kubectl apply -f k8s/service.yaml`. Проверка: `kubectl get svc -n mllab get-embeddings` — в колонке TYPE должно быть NodePort.

4. **Не тот IP** — подключаться нужно к IP **ноды** (где крутится под), а не к IP пода. `kubectl get nodes -o wide` — смотреть InternalIP или ExternalIP.
