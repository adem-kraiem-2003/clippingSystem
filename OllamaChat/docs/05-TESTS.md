# 05 — Tests

## 1. Principe

Les tests sont des **tests unitaires JVM** (`app/src/test`), exécutés par JUnit sans émulateur. Ils
couvrent uniquement les classes pures : formats, validation, hachage, parsing JSON, construction de
requête, classification d'erreurs.

```powershell
.\gradlew.bat :app:testDebugUnitTest
```

Rapport : `app/build/reports/tests/testDebugUnitTest/index.html`.

`org.json:json:20240303` est ajouté en `testImplementation` : la version fournie par Android est un
stub qui lève une exception sur la JVM. Les tests utilisent donc la vraie implémentation.

## 2. Couverture (10 classes, 63 méthodes)

| Classe de test | Ce qui est vérifié |
|---|---|
| `PasswordHasherTest` | le hash ne contient jamais le mot de passe ; longueurs Base64 attendues ; bon mot de passe accepté, mauvais refusé ; sel différent à chaque hash ; valeurs corrompues refusées. |
| `ValidatorsTest` | nom 2–40 ; e-mails acceptés/refusés ; mot de passe 8+ avec lettre et chiffre ; normalisation de l'e-mail. |
| `ModelInfoTest` | parsing d'un vrai modèle « thinking » ; champs `details`/`capabilities` absents tolérés. |
| `ApiExceptionTest` | extraction du champ `error` ; corps non JSON conservé ; corps vide/null ; code et message exposés. |
| `OllamaApiTest` | champs attendus dans le corps de `/api/chat` ; échappement des guillemets et retours ligne ; `think` absent si null ; `think:true` possible. |
| `StreamAccumulatorTest` | assemblage ordonné ; réflexion séparée de la réponse ; ligne d'erreur ; lignes vides/mal formées ignorées ; caractères échappés décodés. |
| `ChatContextBuilderTest` | prompt système en premier ; prompt vide non envoyé ; erreurs/streaming/vides ignorés ; réponses `STOPPED` conservées ; seuls les 20 derniers messages ; réflexion jamais renvoyée. |
| `ErrorMapperTest` | codes HTTP (404, 401/403) ; problèmes réseau ; URL invalide ; cleartext bloqué ; chaîne de causes ; inconnu. |
| `MarkdownSplitterTest` | entrée vide ; texte seul ; texte + code + texte ; bloc non refermé pendant le streaming ; bloc sans langage ; deux blocs consécutifs ; lignes vides autour du texte ; fins de ligne Windows ; indentation conservée. |
| `FormatsTest` | URL (schéma, barre finale, HTTPS, invalides, affichage) ; ligne de modèle (locale, valeurs inhabituelles, parties manquantes) ; nom (initiale, prénom) ; titre (court, coupé à 40, espaces, null). |

## 3. Méthodes par classe

### PasswordHasherTest
`hash_neverContainsThePassword`, `hash_hasExpectedBase64Lengths`,
`verify_acceptsTheRightPasswordOnly`, `sameShortcut_samePasswordGivesDifferentHashesThanksToSalt`,
`verify_returnsFalseOnCorruptedStoredValues`.

### ValidatorsTest
`displayName_acceptsTwoToFortyCharacters`, `displayName_rejectsTooShortOrTooLong`,
`email_acceptsCommonAddresses`, `email_rejectsMalformedAddresses`,
`password_needsEightCharactersOneLetterOneDigit`, `normalizeEmail_trimsAndLowercases`.

### ModelInfoTest
`parsesARealThinkingModel`, `missingDetailsAndCapabilitiesAreTolerated`.

### ApiExceptionTest
`errorFieldIsExtractedFromJson`, `nonJsonBodyIsKeptAsIs`, `emptyOrNullBody`, `exposesCodeAndMessage`.

### OllamaApiTest
`body_hasTheFieldsOllamaExpects`, `body_escapesQuotesAndNewlinesCorrectly`,
`body_omitsThinkWhenNull`, `body_canAskForThinking`.

### StreamAccumulatorTest
`plainStream_isAssembledInOrder`, `thinkingModel_keepsReasoningApartFromTheAnswer`,
`errorLine_isReportedAndEndsTheStream`, `blankAndMalformedLinesAreIgnored`,
`escapedCharactersAreDecoded`.

### ChatContextBuilderTest
`systemPromptComesFirst`, `emptySystemPromptIsNotSent`,
`errorsStreamingAndEmptyMessagesAreSkipped`, `stoppedAnswersAreKept`, `onlyTheLastMessagesAreKept`,
`reasoningIsNeverSentBack`.

### ErrorMapperTest
`httpCodes`, `networkProblems`, `invalidUrl`, `cleartextBlockedByAndroid`, `causeChainIsFollowed`,
`unknownThings`.

### MarkdownSplitterTest
`emptyInput_givesNoSegment`, `plainText_isOneTextSegment`, `textCodeText_isThreeSegments`,
`unterminatedFence_whileStreaming_isCodeUntilTheEnd`, `fenceWithoutLanguage_hasEmptyLanguage`,
`twoCodeBlocksInARow`, `blankLinesAroundTextAreRemoved`, `windowsLineEndingsAreSupported`,
`codeIndentationIsKept`.

### FormatsTest
`addsSchemeAndTrailingSlash`, `collapsesRepeatedSlashesAtTheEnd`, `keepsHttpsAndPath`,
`rejectsInvalidAddresses`, `displayDropsTheTrailingSlash`,
`parameterSize_usesTheLocaleDecimalSeparator`, `parameterSize_unusualValues`,
`meta_matchesTheMockupLine`, `meta_skipsMissingParts`,
`initialOf_takesFirstLetterUppercase`, `initialOf_emptyName_givesQuestionMark`,
`firstNameOf_keepsFirstWord`,
`shortMessageIsKept`, `longMessageIsCutAtFortyCharactersWithEllipsis`, `whitespaceIsCollapsed`,
`nullGivesEmptyTitle`.

## 4. Ce qui n'est pas testé automatiquement

- Les Activities et la navigation (nécessitent des tests instrumentés Espresso).
- `ChatManager` (dépend de SQLite et de vrais appels HTTP).
- `AppDatabase` (SQLite Android non disponible sur la JVM sans Robolectric).
- `OllamaApi.openChat` et `probe` (réseau réel).

Ces parties sont vérifiées manuellement pendant la démonstration.
