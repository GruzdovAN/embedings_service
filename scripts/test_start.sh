#!/bin/bash

uv run python test_api.py --url http://192.168.49.2:30081
# или
# uv run python test_api.py --url http://$(minikube ip):30081