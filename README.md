# ALMA Energia

Site institucional da ALMA Energia, publicado pelo GitHub Pages.

## Seções do Instagram

Geradas a partir de `data/instagram.json`, em PT/EN/ES, em dois lugares da página:
- "Novidades do dia" (`#novidades`), logo depois dos três índices (`#painel`);
- "Vídeos atuais" (`#insta`), entre Na mídia e o contato.

1. Atualize `data/instagram.json` só com links reais do @almaenergia.br (3 Novidades, da mais nova para a mais antiga; vídeos sem tema repetido).
2. Capas em `media/novidades/AAAA-MM-DD.jpg` e `media/reels/*.jpg`.
3. `python3 tools/insta.py` (confere link repetido e tema repetido e reescreve as duas seções nas três páginas; pode rodar quantas vezes quiser).
4. `git commit` e `git push origin main`: o GitHub Pages publica em almaenergia.com.br.
