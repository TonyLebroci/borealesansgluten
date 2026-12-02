# CLAUDE.md

Ce fichier guide Claude (et toute personne qui reprend ce dépôt) sur ce projet.

## Aperçu

Site vitrine statique (en français) pour **Boréale sans gluten**, chef à domicile (Chef Philippe
Blais) offrant une cuisine boréale gastronomique 100% sans gluten. Aucun framework, aucune étape de
compilation — HTML/CSS/JS écrits à la main, servis tels quels. Bâti selon la méthode des skills
`site-vitrine` / `nouveau-site-client`.

**Client tiers, pas le développeur.** Le domaine `boréalesansgluten.ca` est déjà activé côté client
sur son compte Cloudflare (confirmé par Tony le 3 septembre 2026). Le domaine et l'hébergement
Cloudflare doivent rester au nom du client — voir la section « Propriété » du skill `site-vitrine`
avant de toucher au DNS ou au compte Cloudflare.

## État du projet (4 septembre 2026)

**Le site est en ligne et vérifié** sur :
- https://xn--boralesansgluten-dqb.ca/ (boréalesansgluten.ca, apex)
- https://www.xn--boralesansgluten-dqb.ca/ (www)
- https://borealesansgluten.antoine-corbeil.workers.dev/ (URL de secours workers.dev, activée)

Déploiement automatique par Git actif : `git push` sur `main` → build Cloudflare → `npx wrangler
deploy`. Domaines personnalisés branchés sur le Worker `borealesansgluten` (apex + www) le 4
septembre 2026 ; propagation immédiate (la zone était déjà sur les serveurs de noms Cloudflare — pas
d'attente de 24h nécessaire). Toutes les pages, le 404 et les polices/images ont été revérifiés
directement sur le domaine réel après branchement.

**Nettoyage DNS effectué au branchement du domaine** : trois enregistrements GoDaddy hérités
(2 `A` sur l'apex pointant vers une page de parking GoDaddy, 1 `CNAME` `www`) bloquaient l'ajout du
domaine personnalisé et ont été supprimés pour laisser Cloudflare créer ses propres enregistrements
`Worker`. Le CNAME `_domainconnect` et le TXT `_dmarc` (tous deux liés à GoDaddy) ont été laissés
intacts — ils ne bloquaient rien et pourraient encore servir.

Structure et contenu en place à partir du brief fourni par Tony (textes réels du chef tirés de ses
publications Instagram @borealesansgluten, photos de plats et du chef fournies dans `Photos/`).
Chercher `[texte entre crochets]`, « À compléter » et « À confirmer avec le client » dans les
fichiers `public/*.html` : ce sont les marqueurs de contenu manquant, volontairement non inventé
(courriel, téléphone, zone desservie, tarification, parcours du chef, délai de réservation). Un
document `.docx` récapitulant ces éléments a été livré à Tony pour le chef.

### Reste à faire

- Recevoir les réponses de Philippe au questionnaire (`informations-manquantes-borealesansgluten.docx`)
  et remplacer les marqueurs dans les pages concernées.
- Configurer la vraie adresse de destination du formulaire de contact (`contact.html`, attribut
  `action` FormSubmit) et confirmer le courriel FormSubmit au premier envoi réel.
- Email Routing / courriel professionnel, Google Search Console, fiche Google Business (aucun
  démarré à ce jour).
- Manuel du propriétaire écrit le 2026-11-17 (`Livrables/Manuel du propriétaire.md` et son PDF, hors
  git), à remettre à Phil au souper. **Une seule note pour Phil** (demande de Tony, 2026-11-17) : tout ce
  qui lui est remis va dans ce manuel, jamais dans une deuxième note.
- **Hébergement : le Worker tourne sur le compte Cloudflare de Tony** (confirmé par Tony le 2026-11-17).
  La mention plus haut d'un compte Cloudflare du client est dépassée.

## Repository layout

- `public/` — tout ce qui est publié. Rien d'autre ne doit y être déposé.
- `medias-sources/` — originaux renommés, jamais servis (`logo.jpg`, `hero-action-*.jpg`,
  `plat-*.jpg`, issus de `Photos/`).
- `outils/convertir-images.py` — redimensionne + convertit en WebP (voir section Images).
- `outils/note-vers-pdf.py` — fait le PDF imprimable d'un livrable (`Livrables/*.md`, hors git), sans
  la propriété du haut ni les commentaires `%% … %%` ; imprime avec Google Chrome sans tête.
- `wrangler.jsonc` — config de déploiement Cloudflare Workers (racine du dépôt, non publié).
- `Photos/` — dépôt brut fourni par Tony, dans `.gitignore`, jamais publié.
- `Appels/` — une note résumée par appel avec le client (`AAAA-MM-JJ Appel avec Phil.md`), exclue
  localement par `.git/info/exclude` : le dépôt est public, ces notes ne doivent jamais y entrer.
  Ne pas garder les transcripts bruts.

## Pages

`index.html`, `menu.html`, `services.html`, `a-propos.html`, `contact.html`, `404.html`,
`confidentialite.html` — chacune un document HTML autonome, en-tête et pied de page dupliqués (pas
de moteur de gabarit). Tout changement au header/nav/footer doit être répercuté dans **tous** les
fichiers, y compris `404.html` (liens racine-relatifs, `/index.html`).

## Palette et typographie

Variables CSS dans `public/css/style.css` (`:root`) : `--forest` (fond, échantillonné du fond du
logo fourni, ≈ `#0b1712`), `--amber` (accent, ≈ `#c98a4b`, évoque l'érable et le cuivre), `--cream`
(texte clair). Polices Google Fonts : **Fraunces** (titres, serif éditorial) et **Inter** (texte
courant).

Logo : icône extraite du fichier `Photos/LOGO.jpg` (fond vert foncé) par seuillage + canal alpha —
voir `outils/` pour la méthode si à refaire (script exécuté en session, non conservé). Le texte
« Boréale / Sans gluten » est en CSS (`.logo-text`), pas dans l'image.

## Développement

```bash
python3 -m http.server 8765 --directory public
```

Puis ouvrir `http://localhost:8765/index.html`.

**Piège (10 oct. 2026)** : le port 8765 peut déjà être pris en IPv4 par le serveur d'un autre
projet (La Synthase). `http.server` démarre quand même en IPv6 : `curl localhost` voit Boréale,
mais le navigateur voit l'autre site. Vérifier le `<title>` de la page, ou prendre un autre port.

## Déploiement

Cloudflare Workers (assets statiques), `wrangler.jsonc` avec `html_handling:
"auto-trailing-slash"` et `not_found_handling: "404-page"`. Pas de commande de build — `public/`
est publié tel quel. Nom du Worker : `borealesansgluten` (sans accents, voir contrainte du skill).

**Déploiement automatique par Git prévu.** Le dépôt GitHub doit être connecté au Worker Cloudflare
via l'app GitHub "Cloudflare Workers and Pages" (voir §10 du skill `nouveau-site-client` pour l'ordre
exact des étapes). Chaque `git push` sur `main` déclenche alors un build Cloudflare automatique.

## Images

Un seul fichier `.webp` par photo dans `public/images/`. Toujours `width`/`height` explicites sur
`<img>`, `loading="lazy"` sous la ligne de flottaison. Pour ajouter une vraie photo :

```bash
python3 outils/convertir-images.py medias-sources/ma-photo.jpg 1400
```

Le script affiche les dimensions à recopier dans les attributs `width`/`height`.

Les photos actuelles proviennent du dossier `Photos/` fourni par Tony (photos personnelles du chef
et de ses assiettes) — pas d'une séance photo professionnelle dédiée. À évaluer avec le client si une
séance photo culinaire serait bénéfique.

## Formulaire de contact

**Depuis le 2026-12-02 : envoi par le Worker du site** (`src/index.js`, route `POST /envoyer`,
seule route qui réveille le Worker : `run_worker_first`). Courriel à `phil@borealesansgluten.ca`
(boîte Zoho du chef) par Cloudflare Email Routing (binding `COURRIEL`), expéditeur
`formulaire@xn--boralesansgluten-dqb.ca`, `Reply-To` = le client : Phil répond directement.
Gratuit parce que la destination est une adresse vérifiée du compte (Email Routing activé sur la
zone punycode, qui n'a aucun autre courriel ; vérification de phil@ envoyée le 2026-12-02).
Changer d'adresse = l'ajouter (`wrangler email routing addresses create`), la faire vérifier, puis
modifier `DESTINATION` et `allowed_destination_addresses`.

`js/main.js` (`initEnvoi`) poste en `fetch` (réponse JSON, < 1 s) et affiche la modale
(`afficherConfirmation`). **Secours FormSubmit** : si `/envoyer` échoue ou dépasse 15 s, le
formulaire part à FormSubmit (`_next`, `_subject`, `_captcha=false` servent à ça), lent : de 10 à
100 s mesurés le 2026-12-02, d'où le bouton « Envoi en cours… » et le mot après 10 s. Sans
JavaScript, `/envoyer` répond par une redirection vers `?envoye=1`, ou 307 vers FormSubmit en cas
d'échec. Le champ `_honey` est un piège à pourriel, doit rester caché : rempli, le Worker répond
« ok » sans rien envoyer. Test local : `npx wrangler dev`, les courriels s'écrivent dans
`.wrangler/tmp/email/` (rien n'est envoyé).

**Ne jamais ajouter de champ lié à la santé au formulaire web.** Les allergies alimentaires sont
mentionnées comme discutées hors formulaire, directement avec le chef.

## Tiers et confidentialité (Loi 25)

Aucun témoin n'est déposé par ce site : pas d'iframe tierce chargée automatiquement. Si un widget
tiers est ajouté (carte, agenda, chat, système de réservation), suivre le patron « chargé au clic »
documenté dans le skill `site-vitrine`, et mettre à jour `public/confidentialite.html` **dans le
même commit**.

## Domaine avec accent (IDN)

`boréalesansgluten.ca` existe en punycode sous `xn--boralesansgluten-dqb.ca` — c'est la forme utilisée
dans tous les `<link rel="canonical">`, `sitemap.xml`, `robots.txt` et le champ `_next` du formulaire.
La version ASCII `borealesansgluten.ca` (sans accent) a été achetée par Tony le 2026-10-22 (compte
GoDaddy de Tony jusqu'au transfert). Courriel branché le 2026-11-07 (Zoho). Redirection permanente (301) vers `https://www.xn--boralesansgluten-dqb.ca/`
par le « Forwarding » de GoDaddy, vérifiée le 2026-11-10 (avec et sans www) ; ne jamais toucher aux MX, TXT et `zmail._domainkey`.

## Référencement (depuis le 2026-11-10)

Google Search Console : propriété `https://xn--boralesansgluten-dqb.ca/` sur le compte Google de Tony,
validée par la balise `google-site-verification` de `index.html` : **ne jamais la retirer**. Le fichier
`google7d95e7830386aab7.html` ne suffit pas (Cloudflare redirige les `.html` vers l'adresse sans extension).
Le plan du site liste les adresses sans `.html`, comme les canoniques. Mots-clés et règles : note
`Référencement.md` (hors git). « Chef à domicile » + région dans chaque `<title>` et description ;
« Expérience gastronomique privée » reste en haut de l'accueil. L'onglet de `a-propos.html` s'appelle « Chef à domicile » (choix de Tony, 2026-11-10) ; pages locales `chef-a-domicile-quebec`, `chef-a-domicile-levis`, `party-de-bureau` hors du menu, reliées depuis le bas de page et la FAQ. Rien sur la santé (cœliaques) sans l'accord de Phil.

## Vérification avant toute déclaration de « terminé »

Après tout changement, vérifier que tous les liens internes de toutes les pages renvoient 200 (y
compris `404.html` et le sitemap), tester le menu mobile en Playwright (voir skill
`nouveau-site-client` §7 pour le piège `backdrop-filter`), et tester dans le navigateur, pas
seulement le fichier isolé.
