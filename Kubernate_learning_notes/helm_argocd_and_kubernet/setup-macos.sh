#!/bin/bash

# ⚙️ Setup Script for macOS
# This script installs all required tools for the course

set -e

echo "🚀 Starting Kubernetes Learning Environment Setup..."
echo ""

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "📥 Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
else
    echo "✅ Homebrew already installed"
fi

echo ""
echo "📦 Installing required tools..."
echo ""

# Install Docker Desktop
if ! command -v docker &> /dev/null; then
    echo "📥 Installing Docker Desktop..."
    brew install --cask docker
    echo "⚠️  Please start Docker Desktop manually from Applications folder"
else
    echo "✅ Docker already installed: $(docker --version)"
fi

# Install kubectl
if ! command -v kubectl &> /dev/null; then
    echo "📥 Installing kubectl..."
    brew install kubectl
else
    echo "✅ kubectl already installed: $(kubectl version --client --short 2>/dev/null || echo 'kubectl installed')"
fi

# Install Helm
if ! command -v helm &> /dev/null; then
    echo "📥 Installing Helm..."
    brew install helm
else
    echo "✅ Helm already installed: $(helm version --short)"
fi

# Install Minikube
if ! command -v minikube &> /dev/null; then
    echo "📥 Installing Minikube..."
    brew install minikube
else
    echo "✅ Minikube already installed: $(minikube version)"
fi

# Install ArgoCD CLI
if ! command -v argocd &> /dev/null; then
    echo "📥 Installing ArgoCD CLI..."
    brew install argocd
else
    echo "✅ ArgoCD CLI already installed: $(argocd version --short 2>/dev/null || echo 'argocd installed')"
fi

# Install Python 3
if ! command -v python3 &> /dev/null; then
    echo "📥 Installing Python 3..."
    brew install python3
else
    echo "✅ Python 3 already installed: $(python3 --version)"
fi

# Install Git
if ! command -v git &> /dev/null; then
    echo "📥 Installing Git..."
    brew install git
else
    echo "✅ Git already installed: $(git --version)"
fi

echo ""
echo "✨ Installation complete!"
echo ""
echo "📝 Next steps:"
echo ""
echo "1. Start Docker Desktop:"
echo "   - Open Applications → Docker.app"
echo ""
echo "2. Start Minikube:"
echo "   minikube start --cpus=2 --memory=2048"
echo ""
echo "3. Verify everything:"
echo "   kubectl cluster-info"
echo "   docker --version"
echo "   helm version"
echo "   argocd version"
echo ""
echo "4. Begin the course:"
echo "   cd helm_argocd_and_kubernet"
echo "   cat 01-kubernetes-basics/GUIDE.md"
echo ""
echo "🎓 Happy learning!"
