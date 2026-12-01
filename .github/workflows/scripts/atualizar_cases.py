name: Atualizar imagens dos cases
on:
  schedule:
    - cron: "0 7 * * *"
  workflow_dispatch:
    inputs:
      teste:
        description: "true = so mostra o que mudaria, sem salvar"
        default: "true"
permissions:
  contents: write
jobs:
  atualizar:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install requests beautifulsoup4
      - name: Rodar script
        env:
          TESTE: ${{ github.event.inputs.teste || 'false' }}
        run: python .github/workflows/scripts/atualizar_cases.py
      - name: Salvar mudancas
        if: ${{ (github.event.inputs.teste || 'false') != 'true' }}
        run: |
          git config user.name "atualizador-cases"
          git config user.email "actions@users.noreply.github.com"
          git add -A
          git diff --cached --quiet || (git commit -m "Atualiza imagens dos cases" && git push)
