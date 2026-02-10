#!/bin/bash
# Диагностика: почему не работает NodePort для get-embeddings
set -e
NS="${1:-mllab}"
SVC="get-embeddings"

echo "=== 1. Сервис (type, nodePort, port) ==="
kubectl get svc -n "$NS" "$SVC" -o wide 2>/dev/null || { echo "Сервис не найден. Применить: kubectl apply -f k8s/service.yaml"; exit 1; }
kubectl get svc -n "$NS" "$SVC" -o jsonpath='Type: {.spec.type}  Port: {.spec.ports[0].port}  NodePort: {.spec.ports[0].nodePort}{"\n"}' 2>/dev/null

echo ""
echo "=== 2. Endpoints (должны быть — иначе трафик не пойдёт в под) ==="
kubectl get endpoints -n "$NS" "$SVC" -o wide 2>/dev/null || true

echo ""
echo "=== 3. Поды (READY 1/1?) ==="
kubectl get pods -n "$NS" -l app=get-embeddings -o wide 2>/dev/null

echo ""
echo "=== 4. Если под не Ready — последние логи ==="
NOT_READY=$(kubectl get pods -n "$NS" -l app=get-embeddings --no-headers 2>/dev/null | grep -v "1/1.*Running" || true)
if [ -n "$NOT_READY" ]; then
  kubectl logs -n "$NS" -l app=get-embeddings --tail=20 2>/dev/null || true
fi

echo ""
echo "=== 5. URL для доступа с хоста (NodePort) ==="
NODE=$(kubectl get pods -n "$NS" -l app=get-embeddings -o jsonpath='{.items[0].spec.nodeName}' 2>/dev/null)
if [ -n "$NODE" ]; then
  echo "Под на ноде: $NODE"
  NODE_IP=$(kubectl get node "$NODE" -o jsonpath='{.status.addresses[?(@.type=="InternalIP")].address}' 2>/dev/null)
  NODEPORT=$(kubectl get svc -n "$NS" "$SVC" -o jsonpath='{.spec.ports[0].nodePort}' 2>/dev/null)
  echo "  URL: http://${NODE_IP}:${NODEPORT}"
  [ "$NODE" = "minikube" ] && echo "  (Minikube: можно взять IP командой: minikube ip)"
  echo "  Проверка: curl -s -o /dev/null -w '%{http_code}' http://${NODE_IP}:${NODEPORT}/health"
  printf "  Результат: "
  CODE=$(curl -s -o /dev/null -w '%{http_code}' --connect-timeout 3 "http://${NODE_IP}:${NODEPORT}/health" 2>/dev/null || echo "err")
  if [ "$CODE" = "200" ]; then
    echo "HTTP $CODE — NodePort доступен."
  else
    echo "HTTP $CODE (или таймаут) — с хоста не достучаться (файрвол/сеть?)."
  fi
fi

NODEPORT=$(kubectl get svc -n "$NS" "$SVC" -o jsonpath='{.spec.ports[0].nodePort}' 2>/dev/null || echo "30081")
echo ""
echo "=== 6. Типичные причины Connection refused ==="
echo "  • Под не Ready → нет endpoints → Service не шлёт трафик"
echo "  • Файрвол на ноде блокирует порт $NODEPORT (на ноде: sudo ss -tlnp | grep $NODEPORT)"
echo "  • Под слушает не 0.0.0.0 (в деплойменте HOST=0.0.0.0 уже стоит)"
