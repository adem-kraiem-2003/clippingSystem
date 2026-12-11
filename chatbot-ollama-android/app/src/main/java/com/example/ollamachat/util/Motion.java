package com.example.ollamachat.util;

import android.view.View;
import android.view.ViewGroup;
import android.view.animation.Interpolator;
import android.view.animation.PathInterpolator;

/**
 * Petites animations d'apparition, écrites avec {@link View#animate()} (fourni par Android, aucune bibliothèque).
 *
 * <p>Règles suivies : on n'anime que l'opacité (alpha) et la position/échelle (translation, scale), qui ne
 * recalculent pas la mise en page ; les durées restent courtes ; rien n'apparaît « de nulle part »
 * (jamais d'échelle 0). Si l'utilisateur désactive les animations dans les paramètres d'Android
 * (accessibilité), Android termine ces animations instantanément : rien à faire de plus.</p>
 */
public final class Motion {

    /** Courbe « ease-out » marquée : part vite (réponse immédiate) et se pose en douceur. */
    public static final Interpolator EASE_OUT = new PathInterpolator(0.23f, 1f, 0.32f, 1f);

    /** Décalage entre deux éléments d'une cascade. */
    public static final long STAGGER_MS = 50;

    private static final long ENTER_MS = 420;
    private static final long EXIT_MS = 150;
    private static final float ENTER_DISTANCE_DP = 14f;
    private static final int MAX_STAGGERED = 8;

    private Motion() {
    }

    /** La vue monte légèrement en devenant opaque (« fade-up »). */
    public static void fadeUp(View view, long delayMs) {
        fadeUp(view, delayMs, ENTER_DISTANCE_DP, ENTER_MS);
    }

    public static void fadeUp(View view, long delayMs, float distanceDp, long durationMs) {
        view.animate().cancel();
        view.setAlpha(0f);
        view.setTranslationY(dp(view, distanceDp));
        view.animate()
                .alpha(1f)
                .translationY(0f)
                .setStartDelay(delayMs)
                .setDuration(durationMs)
                .setInterpolator(EASE_OUT)
                .withLayer()
                .start();
    }

    /** Fait apparaître les vues l'une après l'autre, dans l'ordre donné (les vues masquées sont sautées). */
    public static void stagger(long firstDelayMs, View... views) {
        long delay = firstDelayMs;
        for (View view : views) {
            if (view == null || view.getVisibility() != View.VISIBLE) {
                continue;
            }
            fadeUp(view, delay);
            delay += STAGGER_MS;
        }
    }

    /**
     * Entrée d'un écran : les enfants directs du conteneur apparaissent en cascade, de haut en bas.
     * Au-delà de {@link #MAX_STAGGERED} éléments, les suivants partent ensemble (sinon l'écran serait lent).
     */
    public static void enterChildren(ViewGroup container) {
        int index = 0;
        for (int i = 0; i < container.getChildCount(); i++) {
            View child = container.getChildAt(i);
            if (child.getVisibility() != View.VISIBLE) {
                continue;
            }
            fadeUp(child, Math.min(index, MAX_STAGGERED) * STAGGER_MS);
            index++;
        }
    }

    /** Apparition avec un léger zoom (de 92 % à 100 %, jamais depuis 0). */
    public static void popIn(View view, long delayMs) {
        view.animate().cancel();
        view.setAlpha(0f);
        view.setScaleX(0.92f);
        view.setScaleY(0.92f);
        view.animate()
                .alpha(1f)
                .scaleX(1f)
                .scaleY(1f)
                .setStartDelay(delayMs)
                .setDuration(ENTER_MS)
                .setInterpolator(EASE_OUT)
                .withLayer()
                .start();
    }

    /** Un halo qui s'élargit et s'efface, une seule fois (comme une onde autour d'une icône). */
    public static void ripple(View halo, long delayMs) {
        halo.animate().cancel();
        halo.setAlpha(0.55f);
        halo.setScaleX(1f);
        halo.setScaleY(1f);
        halo.animate()
                .alpha(0f)
                .scaleX(1.7f)
                .scaleY(1.7f)
                .setStartDelay(delayMs)
                .setDuration(900)
                .setInterpolator(EASE_OUT)
                .start();
    }

    /** Disparition rapide (la sortie est toujours plus courte que l'entrée), puis la vue est masquée. */
    public static void fadeOutAndHide(final View view) {
        view.animate()
                .alpha(0f)
                .setStartDelay(0)
                .setDuration(EXIT_MS)
                .setInterpolator(EASE_OUT)
                .withEndAction(() -> {
                    view.setVisibility(View.GONE);
                    view.setAlpha(1f);
                })
                .start();
    }

    private static float dp(View view, float value) {
        return value * view.getResources().getDisplayMetrics().density;
    }
}
