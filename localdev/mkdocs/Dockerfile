FROM python:3.11-slim

# Install required packages
RUN pip install --no-cache-dir \
    mkdocs-material \
    mkdocs-mermaid2-plugin

WORKDIR /docs

# Copy configuration
COPY mkdocs.yml .

# Expose MkDocs development server port
EXPOSE 8000

# Start MkDocs development server
CMD ["mkdocs", "serve", "-a", "0.0.0.0:8000"]
