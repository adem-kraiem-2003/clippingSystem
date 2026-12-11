package com.example.ollamachat.util;

import android.content.Context;

import com.example.ollamachat.R;
import com.example.ollamachat.data.model.ModelInfo;

import java.net.URI;
import java.net.URISyntaxException;
import java.text.NumberFormat;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.Date;
import java.util.List;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Conversions et libellés : URL, modèles, noms, titres, dates. */
public final class Formats {

    private static final int TITLE_MAX = 40;
    private static final Pattern PARAMS = Pattern.compile("^([0-9]+(?:\\.[0-9]+)?)\\s*([A-Za-z]+)$");

    private Formats() {
    }

    public static String normalizeUrl(String raw) {
        if (raw == null) {
            return null;
        }
        String s = raw.trim();
        if (s.isEmpty()) {
            return null;
        }
        if (!s.contains("://")) {
            s = "http://" + s;
        }
        while (s.endsWith("/")) {
            s = s.substring(0, s.length() - 1);
        }
        return isValidUrl(s) ? s + "/" : null;
    }

    public static boolean isValidUrl(String url) {
        try {
            URI u = new URI(url);
            String scheme = u.getScheme();
            boolean httpScheme = "http".equalsIgnoreCase(scheme) || "https".equalsIgnoreCase(scheme);
            return httpScheme && u.getHost() != null && !u.getHost().isEmpty();
        } catch (URISyntaxException e) {
            return false;
        }
    }

    public static String displayUrl(String url) {
        if (url == null) {
            return "";
        }
        String s = url.trim();
        while (s.endsWith("/")) {
            s = s.substring(0, s.length() - 1);
        }
        return s;
    }

    public static String modelMeta(ModelInfo model, Locale locale, String gigabyteUnit) {
        List<String> parts = new ArrayList<>();
        String params = parameterSize(model.parameterSize, locale);
        if (!params.isEmpty()) {
            parts.add(params);
        }
        if (model.quantization != null && !model.quantization.trim().isEmpty()) {
            parts.add(model.quantization.trim());
        }
        if (model.size > 0) {
            parts.add(String.format(locale, "%.1f %s", model.size / 1_000_000_000.0, gigabyteUnit));
        }
        return String.join(" · ", parts);
    }

    static String parameterSize(String raw, Locale locale) {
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

    public static String initialOf(String name) {
        String trimmed = name == null ? "" : name.trim();
        return trimmed.isEmpty() ? "?" : trimmed.substring(0, 1).toUpperCase(Locale.getDefault());
    }

    public static String firstNameOf(String name) {
        String trimmed = name == null ? "" : name.trim();
        int space = trimmed.indexOf(' ');
        return space < 0 ? trimmed : trimmed.substring(0, space);
    }

    public static String titleFrom(String text) {
        String s = text == null ? "" : text.replaceAll("\\s+", " ").trim();
        return s.length() <= TITLE_MAX ? s : s.substring(0, TITLE_MAX).trim() + "…";
    }

    public static String time(long millis) {
        return new SimpleDateFormat("HH:mm", Locale.getDefault()).format(new Date(millis));
    }

    public static long startOfDay(long millis) {
        Calendar c = Calendar.getInstance();
        c.setTimeInMillis(millis);
        c.set(Calendar.HOUR_OF_DAY, 0);
        c.set(Calendar.MINUTE, 0);
        c.set(Calendar.SECOND, 0);
        c.set(Calendar.MILLISECOND, 0);
        return c.getTimeInMillis();
    }

    public static String dayLabel(Context context, long millis) {
        long day = startOfDay(millis);
        if (day == startOfDay(System.currentTimeMillis())) {
            return context.getString(R.string.date_today);
        }
        if (day == startOfYesterday()) {
            return context.getString(R.string.date_yesterday);
        }
        return shortDate(millis);
    }

    public static String listLabel(Context context, long millis) {
        long day = startOfDay(millis);
        if (day == startOfDay(System.currentTimeMillis())) {
            return time(millis);
        }
        if (day == startOfYesterday()) {
            return context.getString(R.string.date_yesterday);
        }
        return shortDate(millis);
    }

    private static long startOfYesterday() {
        Calendar c = Calendar.getInstance();
        c.setTimeInMillis(startOfDay(System.currentTimeMillis()));
        c.add(Calendar.DAY_OF_YEAR, -1);
        return c.getTimeInMillis();
    }

    private static String shortDate(long millis) {
        Calendar now = Calendar.getInstance();
        Calendar then = Calendar.getInstance();
        then.setTimeInMillis(millis);
        String pattern = now.get(Calendar.YEAR) == then.get(Calendar.YEAR) ? "d MMM" : "d MMM yyyy";
        return new SimpleDateFormat(pattern, Locale.getDefault()).format(new Date(millis));
    }
}
