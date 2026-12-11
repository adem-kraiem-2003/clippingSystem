package com.example.ollamachat.util;

import java.util.ArrayList;
import java.util.List;

/**
 * Découpe une réponse de l'assistant en segments « texte » et « bloc de code » (```langage … ```).
 * Les segments texte sont rendus en Markdown (Markwon) ; les blocs de code ont leur propre vue
 * (view_code_block.xml) avec le bouton Copier. Classe pure (testable).
 *
 * <p>Pendant le streaming, un bloc de code non refermé est considéré comme du code jusqu'à la fin :
 * le bloc s'affiche donc correctement dès que « ``` » est reçu.</p>
 */
public final class MarkdownSplitter {

    public static final class Segment {
        public final boolean code;
        /** Langage du bloc de code (« java »), vide pour un segment texte ou un bloc sans langage. */
        public final String language;
        public final String text;

        Segment(boolean code, String language, String text) {
            this.code = code;
            this.language = language;
            this.text = text;
        }
    }

    private MarkdownSplitter() {
    }

    public static List<Segment> split(String markdown) {
        List<Segment> out = new ArrayList<>();
        if (markdown == null || markdown.isEmpty()) {
            return out;
        }
        StringBuilder buf = new StringBuilder();
        int lineCount = 0;
        boolean inCode = false;
        String language = "";

        for (String raw : markdown.split("\n", -1)) {
            String line = raw.endsWith("\r") ? raw.substring(0, raw.length() - 1) : raw;
            String trimmed = line.trim();

            if (!inCode && trimmed.startsWith("```")) {
                addText(out, buf);
                buf.setLength(0);
                lineCount = 0;
                inCode = true;
                language = trimmed.substring(3).trim();
            } else if (inCode && trimmed.startsWith("```")) {
                out.add(new Segment(true, language, stripTrailingNewlines(buf.toString())));
                buf.setLength(0);
                lineCount = 0;
                inCode = false;
                language = "";
            } else {
                if (lineCount > 0) {
                    buf.append('\n');
                }
                buf.append(line);
                lineCount++;
            }
        }

        if (inCode) {
            out.add(new Segment(true, language, stripTrailingNewlines(buf.toString())));
        } else {
            addText(out, buf);
        }
        return out;
    }

    private static void addText(List<Segment> out, StringBuilder buf) {
        String text = stripTrailingNewlines(buf.toString().replaceAll("^(\\s*\\n)+", ""));
        if (!text.isEmpty()) {
            out.add(new Segment(false, "", text));
        }
    }

    private static String stripTrailingNewlines(String s) {
        return s.replaceAll("(\\n\\s*)+$", "");
    }
}
