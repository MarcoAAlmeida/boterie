.PHONY: help docs tear-down

help:
	@echo "Available targets:"
	@echo "  help        Show this help message"
	@echo "  docs        Build or serve documentation"
	@echo "  tear-down   Remove generated files and clean up"

docs:
	cd localdev && docker-compose up -d docs --build
	@echo "Documentation server starting at http://localhost:8000"

tear-down:
	@echo "Tearing down..."
