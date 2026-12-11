package com.example.ollamachat.util;

import com.example.ollamachat.data.remote.dto.ModelDetails;
import com.example.ollamachat.data.remote.dto.ModelInfo;

import java.text.NumberFormat;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Ligne descriptive d'un modèle dans le sélecteur : « 4,2 B · Q4_K_M · 3,3 Go ». Classe pure (testable). */
public final class ModelFormat {

    private static final Pattern PARAMS = Pattern.compile("^([0-9]+(?:\\.[0-9]+)?)\\s*([A-Za-z]+)$");

    private ModelFormat() {
    }

    public static String meta(ModelInfo model, Locale locale, String gigabyteUnit) {
        List<String> parts = new ArrayList<>();
        ModelDetails d = model.details;
        if (d != null) {
            String params = formatParameterSize(d.parameterSize, locale);
            if (!params.isEmpty()) {
                parts.add(params);
            }
            if (d.quantizationLevel != null && !d.quantizationLevel.trim().isEmpty()) {
                parts.add(d.quantizationLevel.trim());
            }
        }
        if (model.size > 0) {
            parts.add(String.format(locale, "%.1f %s", model.size / 1_000_000_000.0, gigabyteUnit));
        }
        return String.join(" · ", parts);
    }

    /** « 4.2B » → « 4,2 B » (séparateur décimal de la langue), « 7B » → « 7 B ». */
    static String formatParameterSize(String raw, Locale locale) {
        if (raw == null || raw.trim().isEmpty()) {
            return "";
        }
        Matcher m = PARAMS.matcher(raw.trim());
        if (!m.matches()) {
            return raw.trim();
        }
        NumberFormat nf = NumberFormat.getNumberInstance(locale);
        nf.setMaximumFractionDigits(1);
        nf.setMinimumFractionDigits(0);
        return nf.format(Double.parseDouble(m.group(1))) + " " + m.group(2);
    }
}
