mkdir -p ~/.streamlit
cat > ~/.streamlit/config.toml << EOF
[server]
headless = true
port = ${PORT:-8501}
enableCORS = false
enableXsrfProtection = false
EOF
