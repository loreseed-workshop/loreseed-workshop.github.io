# loreseed-workshop.github.io

Sito vetrina di Loreseed Workshop. Pagine statiche in inglese, senza cookie e senza servizi esterni.

- **Dati:** titolo, stato, data e link agli store vengono da `loreseed-workshop/catalog`. Un titolo entra solo con `release_state: released` e almeno uno store.
- **Testi:** descrizione breve, scaffale e modo di gioco stanno in `tools/site.yml`.
- **Copertine:** `assets/covers/<id>.jpg`, 630x500. Senza file, il sito disegna una bustina provvisoria.
- **Progetti sul web:** ambientazioni e giochi con un sito proprio, elencati in `sites` di `tools/site.yml`, con immagine `assets/sites/<id>.jpg` (800x420). Non vengono dal catalogo.
- **Gratis:** il sito dice che tutti i titoli sono gratuiti su itch.io (controllato il 2026-12-22). Se un titolo diventa a pagamento, correggere `tools/home.html` e `tools/build.py`.
- **Aspetto:** `assets/style.css`. La struttura è in `tools/page.html` e `tools/home.html`.
- **Dominio:** `loreseed.zotiquestgames.com`, nel file `CNAME` e in `URL` di `tools/build.py`. Il DNS è un record CNAME `loreseed` verso `loreseed-workshop.github.io`.
- **Non modificare a mano** `index.html`, `privacy.html`, `404.html`, `sitemap.xml`, `robots.txt`: sono generati.

Per aggiornare il sito, con Python e PyYAML:

    python tools/build.py ../catalog

Poi aprire una pull request. Con GitHub Pages attivo, ogni merge su `main` va online.

Caratteri: Rubik e Figtree, SIL Open Font License 1.1 (`assets/fonts/`).
