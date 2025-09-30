# Documentation Strategy

## Structure

- Main documentation in `/docs` (Markdown format)
- Sub-project specific docs in their respective folders
  - e.g. `/telegram-grammy-cloudflare-bot/docs`

## Documentation Server

- Using MkDocs for serving documentation
- Self-hosted in a container
- Dockerfile location: `/localdev/mkdocs`
- Docker Compose file at `/localdev/docker-compose.yml`
- Will map multiple doc folders into a single documentation site

## File Structure

```plaintext
/docs/                     # Main documentation
/telegram-grammy-cloudflare-bot/
    /docs/                 # Bot-specific documentation
/localdev/
    docker-compose.yml    # Docker compose configuration
    /mkdocs/
        Dockerfile        # MkDocs container build
        mkdocs.yml       # MkDocs configuration
```

## MkDocs Configuration

### Theme and Plugins

- Using default MkDocs theme for initial version
- Required plugins:
  - `mkdocs-mermaid2-plugin` for diagram support



### Navigation Structure

```yaml
nav:
  - Home: 'index.md'
  - Projects:
    - 'Telegram Bot': 'telegram-grammy-cloudflare-bot/docs/index.md'
  - About: 'about.md'
```

### Sample mkdocs.yml

```yaml
site_name: Boterie Documentation
theme:
  name: mkdocs

plugins:
  - search
  - mermaid2

nav:
  - Home: index.md
  - Projects:
    - 'Telegram Bot': telegram-grammy-cloudflare-bot/docs/index.md
  - Documentation Strategy: documentation.md

# Additional settings
site_description: Documentation for Boterie project
repo_url: https://github.com/MarcoAAlmeida/boterie
edit_uri: edit/main/docs/
```

## Docker Setup

The documentation service will be configured to map all documentation folders into a single coherent documentation site:

```yaml
# Sample docker-compose service
services:
  docs:
    build: 
      context: ./mkdocs
      dockerfile: Dockerfile
    volumes:
      - ../docs:/docs/docs                                      # Main documentation
      - ../telegram-grammy-cloudflare-bot/docs:/docs/telegram/  # Bot documentation
    ports:
      - "8000:8000"
```
