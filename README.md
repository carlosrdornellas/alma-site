# ALMA Energia

Site institucional da ALMA Energia, publicado pelo GitHub Pages.

## Seção "No Instagram"

Gerada a partir de `data/instagram.json` (Novidades do dia mais recentes + vídeos atuais, PT/EN/ES).

1. Atualize `data/instagram.json` só com links reais do @almaenergia.br (3 Novidades, da mais nova para a mais antiga; vídeos sem tema repetido).
2. Capas em `media/novidades/AAAA-MM-DD.jpg` e `media/reels/*.jpg`.
3. `python3 tools/insta.py` (confere link repetido e tema repetido e reescreve as três páginas).
4. `git commit` e `git push origin main`: o GitHub Pages publica em almaenergia.com.br.
