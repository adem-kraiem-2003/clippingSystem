package com.example.ollamachat.util;

import android.content.Context;

import androidx.annotation.NonNull;

import com.example.ollamachat.R;

import java.text.SimpleDateFormat;
import java.util.Calendar;
import java.util.Date;
import java.util.Locale;

/** Dates affichées dans le chat (« 14:32 », « Aujourd'hui ») et dans l'historique (« Hier », « 12 nov. »). */
public final class DateFormatter {

    private DateFormatter() {
    }

    /** Heure d'un message : « 14:32 ». */
    @NonNull
    public static String time(long millis) {
        return new SimpleDateFormat("HH:mm", Locale.getDefault()).format(new Date(millis));
    }

    /** Minuit du jour contenant {@code millis} (sert à séparer les jours dans le chat). */
    public static long startOfDay(long millis) {
        Calendar c = Calendar.getInstance();
        c.setTimeInMillis(millis);
        c.set(Calendar.HOUR_OF_DAY, 0);
        c.set(Calendar.MINUTE, 0);
        c.set(Calendar.SECOND, 0);
        c.set(Calendar.MILLISECOND, 0);
        return c.getTimeInMillis();
    }

    /** Séparateur de jour du chat : « Aujourd'hui », « Hier » ou « 12 nov. ». */
    @NonNull
    public static String dayLabel(@NonNull Context context, long millis) {
        long day = startOfDay(millis);
        if (day == startOfDay(System.currentTimeMillis())) {
            return context.getString(R.string.date_today);
        }
        if (day == startOfYesterday()) {
            return context.getString(R.string.date_yesterday);
        }
        return shortDate(millis);
    }

    /** Date d'une ligne de l'historique : heure si aujourd'hui, « Hier », sinon « 12 nov. ». */
    @NonNull
    public static String listLabel(@NonNull Context context, long millis) {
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
