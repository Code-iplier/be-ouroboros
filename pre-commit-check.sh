#!/bin/bash
set -e

echo "Running Black (code formatting)..."
black app tests --line-length 120 || (black app tests --line-length 120 && exit 1)

echo "Running isort (import sorting)..."
isort app tests || (isort app tests && exit 1)

echo "Running mypy (type checking)..."
mypy app --ignore-missing-imports || true

echo "Running pylint (linting)..."
pylint app --disable=all --enable=E,F || true

echo "All checks completed!"
