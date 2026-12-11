package com.example.ollamachat.util;

import android.app.Activity;
import android.view.View;
import android.view.ViewGroup;

import androidx.annotation.Nullable;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

/**
 * Affichage « bord à bord » (edge-to-edge).
 *
 * <p>Depuis Android 15, l'application est dessinée sous la barre d'état (l'heure, en haut) et sous la barre
 * de gestes (en bas). Sans rien faire, l'en-tête passe sous l'heure et la zone de saisie sous la barre de
 * gestes. Android nous donne la taille de ces barres (les « insets ») : on l'ajoute en marge intérieure
 * (padding) aux bonnes vues.</p>
 *
 * <p>Le clavier est traité de la même façon : quand il s'ouvre, la vue du bas remonte au-dessus de lui.</p>
 */
public final class InsetsHelper {

    private InsetsHelper() {
    }

    /**
     * À appeler dans {@code onCreate}, juste après {@code setContentView}.
     *
     * @param topView    vue qui reçoit la hauteur de la barre d'état (en-tête) ; {@code null} = racine de l'écran
     * @param bottomView vue qui reçoit la hauteur de la barre de gestes ou du clavier ; {@code null} = racine
     */
    public static void apply(Activity activity, @Nullable View topView, @Nullable View bottomView) {
        ViewGroup content = activity.findViewById(android.R.id.content);
        final View root = content.getChildAt(0);
        final View top = topView != null ? topView : root;
        final View bottom = bottomView != null ? bottomView : root;

        // Valeurs écrites dans le XML, mémorisées une fois : les insets s'y ajoutent (sans s'accumuler).
        final int rootLeft = root.getPaddingLeft();
        final int rootTop = root.getPaddingTop();
        final int rootRight = root.getPaddingRight();
        final int rootBottom = root.getPaddingBottom();
        final int topPadding = top.getPaddingTop();
        final int bottomPadding = bottom.getPaddingBottom();
        final int topHeight = fixedHeightOf(top);
        final int bottomHeight = fixedHeightOf(bottom);

        ViewCompat.setOnApplyWindowInsetsListener(root, (view, insets) -> {
            Insets bars = insets.getInsets(
                    WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout());
            Insets keyboard = insets.getInsets(WindowInsetsCompat.Type.ime());
            int bottomInset = Math.max(bars.bottom, keyboard.bottom);

            root.setPadding(rootLeft + bars.left,
                    top == root ? rootTop + bars.top : rootTop,
                    rootRight + bars.right,
                    bottom == root ? rootBottom + bottomInset : rootBottom);
            if (top != root) {
                top.setPadding(top.getPaddingLeft(), topPadding + bars.top,
                        top.getPaddingRight(), top.getPaddingBottom());
                growHeight(top, topHeight, bars.top);
            }
            if (bottom != root) {
                bottom.setPadding(bottom.getPaddingLeft(), bottom.getPaddingTop(),
                        bottom.getPaddingRight(), bottomPadding + bottomInset);
                growHeight(bottom, bottomHeight, bottomInset);
            }
            return WindowInsetsCompat.CONSUMED;
        });
        ViewCompat.requestApplyInsets(root);
    }

    /** Hauteur fixe écrite dans le XML (ex. 56dp), ou 0 si la vue s'adapte à son contenu. */
    private static int fixedHeightOf(View view) {
        ViewGroup.LayoutParams params = view.getLayoutParams();
        return params != null && params.height > 0 ? params.height : 0;
    }

    /** Une vue de hauteur fixe doit grandir de la taille de la barre, sinon son contenu serait écrasé. */
    private static void growHeight(View view, int baseHeight, int extra) {
        if (baseHeight <= 0) {
            return;
        }
        ViewGroup.LayoutParams params = view.getLayoutParams();
        if (params.height != baseHeight + extra) {
            params.height = baseHeight + extra;
            view.setLayoutParams(params);
        }
    }
}
