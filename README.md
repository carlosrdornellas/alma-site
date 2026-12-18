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

## Agenda do setor
Seção logo depois de "Novidades do dia". Fonte: `data/eventos.json` (só eventos com data, cidade e link conferidos no site oficial do organizador; `"carlos": true` só quando a agenda ou o e-mail do Carlos mostram que ele vai).
Conferência semanal: abrir o link oficial de cada evento, corrigir data, cidade ou link se mudou, acrescentar eventos novos (até 12 na tela), atualizar `"conferido"`, rodar `python3 tools/agenda.py`, depois `git commit` e `git push origin main`. Eventos encerrados somem sozinhos no navegador.
