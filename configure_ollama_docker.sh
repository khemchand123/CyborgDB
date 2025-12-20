#!/bin/bash
# Script to configure Ollama to be accessible from Docker containers

echo "Configuring Ollama to listen on all interfaces..."

# Create override directory
sudo mkdir -p /etc/systemd/system/ollama.service.d

# Create override configuration
echo '[Service]
Environment="OLLAMA_HOST=0.0.0.0:11434"' | sudo tee /etc/systemd/system/ollama.service.d/override.conf

# Reload systemd
sudo systemctl daemon-reload

# Restart Ollama
sudo systemctl restart ollama

# Wait a moment for service to start
sleep 2

# Check status
echo ""
echo "Ollama service status:"
sudo systemctl status ollama --no-pager | head -15

# Verify listening on 0.0.0.0
echo ""
echo "Verifying Ollama is listening on 0.0.0.0:11434:"
sudo netstat -tlnp | grep 11434 || sudo ss -tlnp | grep 11434

echo ""
echo "✓ Configuration complete! Ollama should now be accessible from Docker containers."
