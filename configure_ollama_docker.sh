#!/bin/bash
# Script to install/configure Ollama on port 11435 to be accessible from Docker containers

set -e  # Exit on error

TARGET_PORT=11435
OLD_PORT=11434
MODEL_NAME="qwen2.5:1.5b"

echo "=========================================="
echo "Ollama Installation & Configuration Script"
echo "Target Port: $TARGET_PORT"
echo "=========================================="
echo ""

# Step 1: Check if Ollama is installed
echo "[1/7] Checking if Ollama is installed..."
if ! command -v ollama &> /dev/null; then
    echo "⚠️  Ollama not found. Installing Ollama..."
    curl -fsSL https://ollama.com/install.sh | sh
    echo "✓ Ollama installed successfully"
else
    echo "✓ Ollama is already installed at: $(which ollama)"
fi
echo ""

# Step 2: Check if target port 11435 is available
echo "[2/7] Checking if port $TARGET_PORT is available..."
if sudo ss -tlnp | grep -q ":$TARGET_PORT " || sudo netstat -tlnp 2>/dev/null | grep -q ":$TARGET_PORT "; then
    echo "❌ ERROR: Port $TARGET_PORT is already occupied!"
    echo ""
    echo "Process using port $TARGET_PORT:"
    sudo ss -tlnp | grep ":$TARGET_PORT " || sudo netstat -tlnp | grep ":$TARGET_PORT "
    echo ""
    echo "Please free up port $TARGET_PORT before running this script."
    exit 1
fi
echo "✓ Port $TARGET_PORT is available"
echo ""

# Step 3: Check if Ollama is currently running on old port
echo "[3/7] Checking current Ollama configuration..."
if sudo ss -tlnp | grep -q ":$OLD_PORT " || sudo netstat -tlnp 2>/dev/null | grep -q ":$OLD_PORT "; then
    echo "ℹ️  Ollama detected on port $OLD_PORT - will migrate to $TARGET_PORT"
    MIGRATION_MODE=true
else
    echo "ℹ️  No Ollama service on port $OLD_PORT - fresh configuration"
    MIGRATION_MODE=false
fi
echo ""

# Step 4: Configure Ollama to listen on port 11435
echo "[4/7] Configuring Ollama to listen on 0.0.0.0:$TARGET_PORT..."

# Create override directory
sudo mkdir -p /etc/systemd/system/ollama.service.d

# Create override configuration
echo '[Service]
Environment="OLLAMA_HOST=0.0.0.0:'$TARGET_PORT'"' | sudo tee /etc/systemd/system/ollama.service.d/override.conf > /dev/null

echo "✓ Override configuration created"

# Reload systemd
sudo systemctl daemon-reload
echo "✓ Systemd daemon reloaded"

# Restart Ollama
sudo systemctl restart ollama
echo "✓ Ollama service restarted"

# Wait for service to start
sleep 3
echo ""

# Step 5: Verify service is running on correct port
echo "[5/7] Verifying Ollama service..."
if ! sudo systemctl is-active --quiet ollama; then
    echo "❌ ERROR: Ollama service failed to start!"
    echo ""
    echo "Service status:"
    sudo systemctl status ollama --no-pager
    exit 1
fi
echo "✓ Ollama service is active"

echo ""
echo "Verifying Ollama is listening on 0.0.0.0:$TARGET_PORT:"
if sudo ss -tlnp | grep -q ":$TARGET_PORT " || sudo netstat -tlnp 2>/dev/null | grep -q ":$TARGET_PORT "; then
    sudo ss -tlnp | grep ":$TARGET_PORT " 2>/dev/null || sudo netstat -tlnp | grep ":$TARGET_PORT "
    echo "✓ Ollama is listening on port $TARGET_PORT"
else
    echo "❌ ERROR: Ollama is not listening on port $TARGET_PORT"
    exit 1
fi

if [ "$MIGRATION_MODE" = true ]; then
    if sudo ss -tlnp | grep -q ":$OLD_PORT " || sudo netstat -tlnp 2>/dev/null | grep -q ":$OLD_PORT "; then
        echo "⚠️  WARNING: Ollama still appears to be on port $OLD_PORT"
    else
        echo "✓ Port $OLD_PORT is no longer in use (migration successful)"
    fi
fi
echo ""

# Step 6: Pull required model
echo "[6/7] Checking for required model: $MODEL_NAME..."
if ollama list | grep -q "$MODEL_NAME"; then
    echo "✓ Model $MODEL_NAME is already available"
else
    echo "⚠️  Model $MODEL_NAME not found. Pulling model (this may take several minutes)..."
    echo "   Model size: ~900MB - please be patient..."
    if ollama pull "$MODEL_NAME"; then
        echo "✓ Model $MODEL_NAME pulled successfully"
    else
        echo "❌ ERROR: Failed to pull model $MODEL_NAME"
        exit 1
    fi
fi
echo ""

# Step 7: Test API connectivity
echo "[7/7] Testing Ollama API on port $TARGET_PORT..."
if curl -s http://localhost:$TARGET_PORT/api/tags > /dev/null; then
    echo "✓ Ollama API is responding on port $TARGET_PORT"
    echo ""
    echo "Available models:"
    curl -s http://localhost:$TARGET_PORT/api/tags | grep -o '"name":"[^"]*"' | cut -d'"' -f4 | sed 's/^/  - /'
else
    echo "❌ ERROR: Ollama API not responding on port $TARGET_PORT"
    exit 1
fi

echo ""
echo "=========================================="
echo "✓ Configuration complete!"
echo "=========================================="
echo ""
echo "Ollama is now:"
echo "  - Running on port $TARGET_PORT"
echo "  - Accessible from Docker containers via http://host.docker.internal:$TARGET_PORT"
echo "  - Configured with model: $MODEL_NAME"
echo ""
echo "Next steps:"
echo "  1. Update NER-recognition/.env: LLM_BASE_URL=http://host.docker.internal:$TARGET_PORT"
echo "  2. Update NER-recognition/pii_config.py default URL to use port $TARGET_PORT"
echo "  3. Restart your Docker containers to pick up the new configuration"
echo ""
