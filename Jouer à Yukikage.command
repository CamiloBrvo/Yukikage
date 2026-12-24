#!/bin/zsh
# Double-clic pour jouer : installe si besoin, construit la version à jour, puis ouvre le jeu dans le navigateur.
cd "$(dirname "$0")" || exit 1
recent() { command -v node >/dev/null && node -e 'const [a, b] = process.versions.node.split(".").map(Number); process.exit(a > 22 || (a === 22 && b >= 12) ? 0 : 1)' }
recent || source ~/.zshrc 2>/dev/null
recent || { echo "Il faut Node.js 22.12 ou plus récent : https://nodejs.org"; read -r; exit 1; }
if [ ! -d node_modules ] || [ package-lock.json -nt node_modules ]; then npm install && touch node_modules || exit 1; fi
if [ ! -f dist/index.html ] || [ -n "$(find index.html src public vite.config.js -type f -newer dist/index.html -print -quit)" ]; then echo "Préparation du jeu…"; npm run build || exit 1; fi
echo "Yukikage est lancé. Ferme cette fenêtre pour arrêter le jeu."
npx vite preview --port 5195 --open
