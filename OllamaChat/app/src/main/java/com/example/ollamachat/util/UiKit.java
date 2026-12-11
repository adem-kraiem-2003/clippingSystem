package com.example.ollamachat.util;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.View;
import android.view.ViewGroup;
import android.view.animation.Interpolator;
import android.view.animation.PathInterpolator;
import android.widget.EditText;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatDelegate;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

import com.example.ollamachat.R;
import com.example.ollamachat.data.prefs.Settings;
import com.example.ollamachat.ui.auth.WelcomeActivity;
import com.example.ollamachat.ui.chat.ChatActivity;
import com.example.ollamachat.ui.server.ServerSetupActivity;

/** Aides d'interface : vues, animations, marges système, navigation, thème, presse-papiers. */
public final class UiKit {

    public static final Interpolator EASE_OUT = new PathInterpolator(0.23f, 1f, 0.32f, 1f);
    public static final long STAGGER_MS = 50;

    private static final long ENTER_MS = 420;
    private static final long EXIT_MS = 150;
    private static final float ENTER_DISTANCE_DP = 14f;
    private static final int MAX_STAGGERED = 8;

    private UiKit() {
    }

    public static String text(EditText field) {
        return field.getText() == null ? "" : field.getText().toString();
    }

    public static boolean isAlive(Activity activity) {
        return !activity.isFinishing() && !activity.isDestroyed();
    }

    public static int dp(Context context, int value) {
        return Math.round(value * context.getResources().getDisplayMetrics().density);
    }

    public static void fadeUp(View view, long delayMs) {
        fadeUp(view, delayMs, ENTER_DISTANCE_DP, ENTER_MS);
    }

    public static void fadeUp(View view, long delayMs, float distanceDp, long durationMs) {
        view.animate().cancel();
        view.setAlpha(0f);
        view.setTranslationY(dp(view, distanceDp));
        view.animate().alpha(1f).translationY(0f)
                .setStartDelay(delayMs).setDuration(durationMs)
                .setInterpolator(EASE_OUT).withLayer().start();
    }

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

    public static void popIn(View view, long delayMs) {
        view.animate().cancel();
        view.setAlpha(0f);
        view.setScaleX(0.92f);
        view.setScaleY(0.92f);
        view.animate().alpha(1f).scaleX(1f).scaleY(1f)
                .setStartDelay(delayMs).setDuration(ENTER_MS)
                .setInterpolator(EASE_OUT).withLayer().start();
    }

    public static void ripple(View halo, long delayMs) {
        halo.animate().cancel();
        halo.setAlpha(0.55f);
        halo.setScaleX(1f);
        halo.setScaleY(1f);
        halo.animate().alpha(0f).scaleX(1.7f).scaleY(1.7f)
                .setStartDelay(delayMs).setDuration(900)
                .setInterpolator(EASE_OUT).start();
    }

    public static void fadeOutAndHide(final View view) {
        view.animate().alpha(0f).setStartDelay(0).setDuration(EXIT_MS)
                .setInterpolator(EASE_OUT)
                .withEndAction(() -> {
                    view.setVisibility(View.GONE);
                    view.setAlpha(1f);
                }).start();
    }

    private static float dp(View view, float value) {
        return value * view.getResources().getDisplayMetrics().density;
    }

    public static void insets(Activity activity, View topView, View bottomView) {
        ViewGroup content = activity.findViewById(android.R.id.content);
        final View root = content.getChildAt(0);
        final View top = topView != null ? topView : root;
        final View bottom = bottomView != null ? bottomView : root;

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

    private static int fixedHeightOf(View view) {
        ViewGroup.LayoutParams params = view.getLayoutParams();
        return params != null && params.height > 0 ? params.height : 0;
    }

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

    public static void openMain(Context from) {
        boolean configured = Settings.getInstance(from).isServerConfigured();
        Class<?> target = configured ? ChatActivity.class : ServerSetupActivity.class;
        startAsNewTask(from, target);
    }

    public static void restartAtWelcome(Context from) {
        startAsNewTask(from, WelcomeActivity.class);
    }

    private static void startAsNewTask(Context from, Class<?> target) {
        Intent intent = new Intent(from, target);
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
        from.startActivity(intent);
    }

    public static void applyTheme(String mode) {
        AppCompatDelegate.setDefaultNightMode(toNightMode(mode));
    }

    public static int toNightMode(String mode) {
        if (Settings.THEME_LIGHT.equals(mode)) {
            return AppCompatDelegate.MODE_NIGHT_NO;
        }
        if (Settings.THEME_DARK.equals(mode)) {
            return AppCompatDelegate.MODE_NIGHT_YES;
        }
        return AppCompatDelegate.MODE_NIGHT_FOLLOW_SYSTEM;
    }

    public static void copy(Context context, String label, String text) {
        ClipboardManager manager = (ClipboardManager) context.getSystemService(Context.CLIPBOARD_SERVICE);
        if (manager == null) {
            return;
        }
        manager.setPrimaryClip(ClipData.newPlainText(label, text));
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU) {
            Toast.makeText(context, R.string.toast_copied, Toast.LENGTH_SHORT).show();
        }
    }

    public abstract static class SimpleTextWatcher implements TextWatcher {

        @Override
        public void beforeTextChanged(CharSequence s, int start, int count, int after) {
        }

        @Override
        public void onTextChanged(CharSequence s, int start, int before, int count) {
        }

        @Override
        public void afterTextChanged(Editable s) {
            onChanged(s == null ? "" : s.toString());
        }

        protected abstract void onChanged(String text);
    }
}
