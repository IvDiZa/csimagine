#!/bin/bash

# CSImagine Deployment Script for csimagine.com
# Run: chmod +x deploy.sh && ./deploy.sh

DOMAIN="csimagine.com"
EMAIL="admin@csimagine.com"  # Change to your email

echo "🌸 Deploying CSImagine to $DOMAIN 🌸"

# Install Python dependencies
pip3 install -r requirements.txt

# Create data directory
mkdir -p data

# Set up systemd service
sudo bash -c "cat > /etc/systemd/system/csimagine.service <<EOF
[Unit]
Description=CSImagine - Fairy Tale LLM with Hand Tracking
After=network.target

[Service]
User=$USER
WorkingDirectory=$(pwd)
ExecStart=$(which python3) app.py
Restart=always
Environment=GEMINI_API_KEY=${GEMINI_API_KEY}

[Install]
WantedBy=multi-user.target
EOF"

sudo systemctl daemon-reload
sudo systemctl enable csimagine
sudo systemctl restart csimagine

# Install Nginx if not present
sudo apt update
sudo apt install -y nginx

# Configure Nginx
sudo bash -c "cat > /etc/nginx/sites-available/csimagine <<EOF
server {
    listen 80;
    server_name $DOMAIN www.$DOMAIN;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_cache_bypass \$http_upgrade;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF"

sudo ln -sf /etc/nginx/sites-available/csimagine /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx

# Install SSL Certificate
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d $DOMAIN -d www.$DOMAIN --non-interactive --agree-tos --email $EMAIL

echo ""
echo "✨✨✨ CSImagine Successfully Deployed! ✨✨✨"
echo "🌙 Visit: https://$DOMAIN"
echo "🌸 Wave your hand, share dreams, and make magic!"
echo ""
echo "Don't forget to set your Gemini API key:"
echo "export GEMINI_API_KEY='your_key_here'"