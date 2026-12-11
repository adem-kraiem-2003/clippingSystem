# Prompts Stitch — maquettes OllamaChat

> **Statut (21/11/2026)** : thème **B — Clean Mint** choisi, 12 maquettes générées (clair uniquement) et converties en XML — voir `04_ecarts_maquettes.md`. Ce fichier reste utile pour **régénérer** les maquettes manquantes (modes sombres, S8b, S2d). Stitch a utilisé la police Plus Jakarta Sans au lieu de Poppins.

Ordre de travail : **1)** choisir le thème (§1) → **2)** coller le bloc *Règles + thème* puis générer **S2 Chat en premier** (il fixe le langage visuel) → **3)** générer **S6 Bienvenue, S7 Connexion, S8 Inscription** → **4)** générer S1, S3, S4, S5 → **5)** variantes (erreurs, vide, sombre/clair) → **6)** exporter et me renvoyer le tout (§5).

> Écrans : S1 Configuration du serveur · S2 Chat · S3 Historique · S4 Paramètres · S5 Sélecteur de modèle · **S6 Bienvenue · S7 Connexion · S8 Inscription** (S6 à S8 ajoutés après coup, numérotation existante conservée).

> Les prompts sont en anglais (Stitch donne de meilleurs résultats), mais **tous les textes affichés dans l'interface sont en français**, avec les libellés exacts imposés ci-dessous : ils deviendront directement `strings.xml`.
> L'interface de Stitch évolue : si un bouton n'a pas le même nom que dans ce guide, cherche l'équivalent (choisir « App / mobile », zone de prompt, export du code).

---

## 1. Choix du thème

Les trois thèmes ont été vérifiés : texte blanc sur bulle utilisateur ≥ 4,5:1 et texte courant ≥ 4,5:1 en clair et en sombre.

| | **A — Midnight Indigo** | **B — Clean Mint** | **C — Sunset Llama** |
|---|---|---|---|
| Ambiance | Assistant IA moderne, calme, sombre d'abord | Frais, lumineux, amical, clair d'abord | Chaleureux, dynamique (clin d'œil au lama d'Ollama) |
| Couleur principale | Indigo `#4F5BD5` | Vert menthe `#0A7F63` | Orange brûlé `#C2410C` |
| Police | Inter | Poppins | Nunito |
| Mode à générer en premier | Sombre | Clair | Clair |

### Bloc thème A — Midnight Indigo
```
THEME "Midnight Indigo": modern AI-assistant look, calm and focused, dark mode first.
Font: Inter (titles semi-bold, body regular 16sp, captions 12sp).
DARK palette: background #0F1115, surface #171A21, assistant bubble #1E222B, main text #E6E8EE, secondary text #9AA1B2, primary accent #8B96FF, user bubble #4F5BD5 with white text, outline #2A2F3A, error #FF6B6B.
LIGHT palette: background #F6F7FB, surface #FFFFFF, assistant bubble #E9ECF5, main text #151821, secondary text #5E6577, primary accent #4F5BD5, user bubble #4F5BD5 with white text, outline #D5D9E5, error #B3261E.
Shapes: message bubbles 18dp radius (4dp on the corner nearest the sender), text field fully rounded (24dp), cards 16dp, buttons fully rounded. Subtle elevation only.
```

### Bloc thème B — Clean Mint
```
THEME "Clean Mint": fresh, friendly and bright, light mode first.
Font: Poppins (titles medium/semi-bold, body regular 16sp, captions 12sp).
LIGHT palette: background #F7FAF9, surface #FFFFFF, assistant bubble #E9F1EE, main text #14201C, secondary text #5B6B65, primary accent #0A7F63, user bubble #0A7F63 with white text, outline #D3DED9, error #B3261E.
DARK palette: background #0E1513, surface #151D1A, assistant bubble #1F2A26, main text #E3ECE8, secondary text #93A39C, primary accent #4FD1A5, user bubble #0A7F63 with white text, outline #2B3A34, error #FF8A80.
Shapes: message bubbles 18dp radius (4dp on the corner nearest the sender), text field fully rounded (24dp), cards 16dp, buttons fully rounded. Subtle elevation only.
```

### Bloc thème C — Sunset Llama
```
THEME "Sunset Llama": warm, cozy and energetic, light mode first.
Font: Nunito (titles bold, body regular 16sp, captions 12sp).
LIGHT palette: background #FFF8F3, surface #FFFFFF, assistant bubble #FBE9DC, main text #2B1A12, secondary text #7A5B4A, primary accent #C2410C, user bubble #C2410C with white text, outline #EBD5C7, error #B3261E.
DARK palette: background #1A1411, surface #231A15, assistant bubble #2E221B, main text #F4E8E0, secondary text #BBA392, primary accent #FF9A62, user bubble #C2410C with white text, outline #3D2E25, error #FF8A80.
Shapes: message bubbles 18dp radius (4dp on the corner nearest the sender), text field fully rounded (24dp), cards 16dp, buttons fully rounded. Subtle elevation only.
```

---

## 2. Règles communes (à coller avec le thème, une seule fois par écran)

```
PROJECT: Android mobile app "OllamaChat", a chatbot that talks to a local Ollama language model. Mobile app (not web), portrait, 412 x 915 px, Material Design 3.

[PASTE THE CHOSEN THEME BLOCK HERE]

XML-FRIENDLY RULES (this design will be rebuilt by hand with Android XML layouts, so keep it simple):
- Use only standard Material 3 components: top app bar, text field, icon button, filled / tonal / outlined button, FAB, chips, cards, list items, switch, slider, segmented button, dialog, bottom sheet, snackbar.
- Flat solid colors only. No gradients, glassmorphism, blur, glow, 3D, parallax, carousels, decorative illustrations or photos.
- Icons: Material Symbols outlined, 24dp. 8dp spacing grid. Minimum touch target 48dp.
- Single-column layouts, no overlapping or absolutely positioned decorations.
- ALL visible text in French, exactly as written in quotes below.
```

---

## 3. Prompts par écran

> Chaque prompt contient déjà la phrase « Use the same design system… » : coller **d'abord** les règles communes (§2), puis le prompt de l'écran.

### S2 — Chat (à générer en premier)
```
Screen: main chat screen of the app.
Top app bar (56dp, surface color): on the left a "history" icon button; in the center-left the title "OllamaChat" with, below it, a small tappable chip showing the active model "qwen3.5:4b" with a small dropdown arrow; on the right a "more vertical" (three dots) icon button.
Body: a scrolling conversation with exactly 5 messages, 12dp spacing between messages:
1. User message, right aligned, user bubble color, white text: "Explique-moi la différence entre une Activity et un Fragment." with a small secondary-color timestamp "14:32" below the bubble.
2. Assistant message, left aligned, with a 32dp circular avatar (sparkle icon, primary accent) to its left, assistant bubble color: a 3-sentence answer in French, followed by a short bulleted list of 2 items and one inline code word in monospace. Timestamp "14:32".
3. User message: "Donne-moi un exemple en Java." Timestamp "14:33".
4. Assistant message: one sentence, then a code block (rounded 12dp box, slightly darker than the bubble, monospace text, 6 lines of Java code, a small "copy" icon button in its top-right corner).
5. Assistant "typing" bubble: three small dots in a row inside an assistant bubble, with the avatar on the left.
Bottom composer (surface color, above the keyboard area): a fully rounded text field with placeholder "Écrire un message…" and, to its right, a 48dp circular primary-color send button with an "arrow up" icon.
Use the same design system as the rest of the app.
```

**Variante S2b — écran vide** (prompt de suivi dans le même projet) :
```
Create the EMPTY STATE variant of the chat screen: same top app bar and composer. In the center of the body: a 64dp circular badge with a sparkle icon in the primary accent color, the heading "Comment puis-je vous aider ?" and the secondary-color line "Posez une question ou choisissez une suggestion.". Below, four outlined suggestion chips stacked in a wrap layout: "Expliquer un concept", "Écrire du code Java", "Résumer un texte", "Idées de projet".
```

**Variante S2c — erreur** :
```
Create the ERROR variant of the chat screen: same layout as the conversation screen but with only 2 messages. After the user message, show an assistant bubble using the error color for its outline and text: "Serveur injoignable. Vérifiez l'adresse dans les paramètres." followed by a small outlined button "Réessayer" with a refresh icon. Keep the composer at the bottom.
```

**Variante S2d — génération en cours** :
```
Create the STREAMING variant of the chat screen: same as the conversation screen but the last assistant bubble contains a partial sentence ending with a thin text cursor, and in the composer the circular send button is replaced by a circular "stop" button (square icon) in the error/neutral color.
```

### S1 — Configuration du serveur (une seule fois, après la première connexion au compte)
```
Screen: one-time server setup screen, shown right after the user's first sign-in, to configure the connection to the Ollama server.
Centered at the top: a 72dp rounded-square app logo placeholder (sparkle icon on the primary accent color), then the title "Configuration du serveur Ollama" and the secondary-color description "OllamaChat discute avec un modèle exécuté sur votre ordinateur grâce à Ollama.".
Form (card, 16dp radius): 
- outlined text field, label "Adresse du serveur", value "http://10.0.2.2:11434", helper text "Émulateur : 10.0.2.2 · Téléphone : adresse IP de l'ordinateur".
- outlined text field, label "Clé API (optionnelle)", password style with a visibility toggle icon.
- outlined button "Tester le serveur" with a "wifi tethering" icon.
Below the card: a success status row with a check icon in a green tone and the text "Serveur joignable · Ollama 0.40.16 · 2 modèles trouvés".
At the bottom: a full-width filled primary button "Commencer".
Use the same design system as the rest of the app.
```

### S3 — Historique des conversations
```
Screen: conversation history.
Top app bar: back arrow icon button, title "Conversations", and a "search" icon button on the right.
Below the app bar: a fully rounded search field with placeholder "Rechercher…".
List of 5 conversation rows (each row: 48dp circular avatar with a chat bubble icon, bold title on one line, secondary-color one-line preview, right-aligned secondary-color date, and a "more vertical" icon button):
1. "Différence Activity et Fragment" — "Donne-moi un exemple en Java…" — "14:33"
2. "Idées pour mon projet Android" — "Voici trois idées d'application…" — "Hier"
3. "Recette de crêpes" — "Mélangez la farine et les œufs…" — "12 nov."
4. "Résumé du cours sur Room" — "Room est une couche d'abstraction…" — "10 nov."
5. "Explication d'un NullPointerException" — "Cette exception apparaît quand…" — "8 nov."
Thin outline-color dividers between rows. At the bottom right: an extended FAB "Nouvelle conversation" with a "add" icon.
Use the same design system as the rest of the app.
```

**Variante S3b — liste vide** :
```
Create the EMPTY variant of the history screen: same app bar, no search field, a centered 64dp chat-bubble icon, the heading "Aucune conversation" and the secondary text "Commencez à discuter pour la retrouver ici.", plus the extended FAB "Nouvelle conversation".
```

### S4 — Paramètres
```
Screen: settings, a scrolling page of grouped sections, each section a card (16dp radius) with a small uppercase secondary-color section label above it.
Top app bar: back arrow, title "Paramètres".
Section "COMPTE": one row with a 48dp circular avatar showing the initial "A" in white on the primary accent color, the name "Alex Martin" in bold and below it the e-mail "alex.martin@exemple.com" in secondary color; under the row a full-width outlined button "Se déconnecter" with a "logout" icon.
Section "SERVEUR OLLAMA": text field "Adresse du serveur" = "http://10.0.2.2:11434"; text field "Clé API (optionnelle)" (password style); outlined button "Tester le serveur"; status row "Serveur joignable · Ollama 0.40.16".
Section "MODÈLE": exposed dropdown field "Modèle par défaut" = "qwen3.5:4b"; a labeled slider "Température" with the current value "0,7" shown on the right (range 0,0 to 2,0) and the helper text "Plus bas : précis · plus haut : créatif"; multiline text field "Prompt système" with placeholder "Tu es un assistant utile et concis."; a row with a switch: title "Afficher la réflexion du modèle", subtitle "Pour les modèles qui réfléchissent avant de répondre" (switch off).
Section "APPARENCE": a segmented button with three segments "Système", "Clair", "Sombre" (Système selected).
Section "DONNÉES": an outlined button with error-color text and a trash icon: "Supprimer toutes mes conversations".
Footer text centered in secondary color: "OllamaChat v1.0 · Projet Développement Android".
Use the same design system as the rest of the app.
```

### S5 — Sélecteur de modèle (bottom sheet)
```
Screen: a Material 3 modal bottom sheet over the dimmed chat screen (keep the chat screen visible behind, dimmed). The sheet has a drag handle, then a header row with the title "Choisir un modèle" on the left and a "refresh" icon button on the right, and the secondary text "2 modèles sur http://10.0.2.2:11434".
Two selectable list rows with a radio button on the right:
1. "qwen3.5:4b" (bold) — secondary line "4,2 B · Q4_K_M · 3,3 Go" — a small tonal chip "Réflexion" next to the name — SELECTED.
2. "qwen2.5-coder:7b" (bold) — secondary line "7 B · 4,7 Go" — not selected.
At the bottom of the sheet: a text button "Gérer dans les paramètres".
Use the same design system as the rest of the app.
```

### S6 — Bienvenue (page d'accueil des visiteurs : créer un compte ou se connecter)
```
Screen: welcome page shown to signed-out users when the app opens.
Single column, centered, 24dp horizontal padding, no top app bar.
- Top area (about 40% of the height): a 96dp rounded-square logo badge in the primary accent color with a white sparkle icon, then the app name "OllamaChat" in a large bold display style, then the secondary-color tagline "Discutez avec votre propre IA, hébergée sur votre ordinateur.".
- Middle: three short feature rows, each with a 24dp outlined icon in the primary accent color on the left and text on the right: (bolt icon) "Réponses en direct, mot par mot"; (history icon) "Historique enregistré sur votre appareil"; (lock icon) "Vos données restent chez vous".
- Bottom area, anchored near the bottom edge: a full-width 56dp filled primary button "Créer un compte", then 12dp below it a full-width 56dp outlined button "Se connecter".
No illustrations, no photos.
Use the same design system as the rest of the app.
```

### S7 — Connexion
```
Screen: sign-in form.
Top app bar with only a back arrow (no title). Content with 24dp horizontal padding: heading "Bon retour !" (headline style, bold), below it the secondary-color text "Connectez-vous pour retrouver vos conversations.".
Form, 16dp between fields: an outlined text field labeled "Adresse e-mail" with a leading mail icon; an outlined text field labeled "Mot de passe" with a leading lock icon and a trailing eye icon to show or hide the password (password dots visible).
Below the form: a full-width 56dp filled primary button "Se connecter".
At the bottom center: the secondary-color text "Pas encore de compte ?" followed by a text button "Créer un compte".
Use the same design system as the rest of the app.
```

**Variante S7b — identifiants incorrects** :
```
Create the ERROR variant of the sign-in screen: both fields filled (e-mail "alex.martin@exemple.com", password as dots) and, above the button, a rounded container with a tonal error background, an error icon and the text "E-mail ou mot de passe incorrect." in the error color. Keep everything else identical.
```

### S8 — Inscription
```
Screen: sign-up form, vertically scrollable.
Top app bar with only a back arrow (no title). Content with 24dp horizontal padding: heading "Créer un compte" (headline style, bold), below it the secondary-color text "Quelques secondes suffisent.".
Form, 16dp between fields: an outlined field "Nom affiché" with a leading person icon; an outlined field "Adresse e-mail" with a leading mail icon; an outlined field "Mot de passe" with a leading lock icon, a trailing eye icon and the helper text "8 caractères minimum, avec une lettre et un chiffre"; an outlined field "Confirmer le mot de passe" with a leading lock icon and a trailing eye icon.
Below the form: a full-width 56dp filled primary button "Créer mon compte".
At the bottom center: the secondary-color text "Déjà un compte ?" followed by a text button "Se connecter".
Use the same design system as the rest of the app.
```

**Variante S8b — erreurs de validation** :
```
Create the VALIDATION ERRORS variant of the sign-up screen: all fields filled with example data; the e-mail field in error state (error color outline, error icon, message "Cette adresse e-mail est déjà utilisée.") and the confirmation field in error state with the message "Les mots de passe ne correspondent pas.". Keep everything else identical.
```

---

## 4. Conseils pour des maquettes cohérentes

1. **Un projet Stitch unique** pour les 8 écrans, S2 généré en premier ; ensuite chaque nouvel écran reste dans le même projet pour hériter du style.
2. Si Stitch s'écarte de la palette : corriger par un prompt de suivi, par ex. *« Use exactly these colors: … (recoller la palette) »*.
3. Si un écran est trop « web » (grille, héros, illustrations) : *« Simplify: single column, only standard Material 3 components, flat colors, no illustrations. »*
4. **Mode sombre / clair** : *« Create the dark mode version of this screen with the DARK palette »* (ou *light*) pour **chaque** écran — j'en ai besoin pour `values-night`.
5. Ne pas demander d'images générées par IA ni de photos : l'interface n'utilise que des icônes.

## 5. Ce qu'il faut me renvoyer

Dans `chatbot-ollama-android/maquettes/` (crée le dossier), pour **chaque écran et chaque mode** :

| Fichier | Contenu |
|---|---|
| `S2_chat_clair.png` / `S2_chat_sombre.png`, `S6_bienvenue_clair.png`, `S7_connexion_clair.png`, `S8_inscription_sombre.png` … | Capture de l'écran (export image) |
| `S2_chat_clair.html` … | Code exporté de l'écran (HTML/Tailwind) — il me donne les tailles, marges et couleurs exactes |
| `theme.txt` | Thème choisi, polices et codes hexadécimaux finaux (si Stitch a modifié la palette) |

Je convertis ensuite chaque maquette en layout XML, en ressources `drawable` / `values` / `values-night`, et je te dis ce que j'ai dû simplifier.
