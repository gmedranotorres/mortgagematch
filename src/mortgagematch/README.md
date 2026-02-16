uv run python -m mortgagematch.download_hmda --state IL --year 2024
uv run python -m mortgagematch.download_acs
uv run python -m mortgagematch.download_county_names
uv run python -m mortgagematch.download_lenders
uv run python -m mortgagematch.download_rates
uv run python -m mortgagematch.build
uv run python -m mortgagematch.report