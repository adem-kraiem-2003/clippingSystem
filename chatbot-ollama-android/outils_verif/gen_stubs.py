"""Genere, hors du projet, des doublures (stubs) de l'API Android / Material / org.json (version Android, exceptions
verifiees) et un R.java a partir des XML reels, pour lancer javac sur le code de l'application sans SDK Android.
Les doublures ne contiennent que les signatures utilisees : elles verifient la coherence INTERNE du code, pas la
conformite aux vraies API Android. Les bibliotheques AndroidX sont, elles, les vraies (cache Gradle)."""
import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

PROJ = Path(r"D:\clippingsystem\chatbot-ollama-android\app\src\main")
OUT = Path(r"C:\Users\Gigabyte\AppData\Local\Temp\claude\f08f6f8c6c6d3b5a\87e703f0-6096-4eee-bd7d-e305ee829e91\scratchpad\android_check_v2")
STUBS = OUT / "stubs"
GEN = OUT / "gen"
if OUT.exists():
    shutil.rmtree(OUT)
STUBS.mkdir(parents=True)
GEN.mkdir(parents=True)

S = {}


def add(fqn, body):
    S[fqn] = body


T = "{ throw null; }"

# ------------------------------------------------------------------------------------------------ android.content
add("android.content.Context", f"""public abstract class Context {{
  public static final String CLIPBOARD_SERVICE = "clipboard"; public static final String INPUT_METHOD_SERVICE = "input_method";
  public static final int MODE_PRIVATE = 0;
  public final String getString(int id) {T}
  public final String getString(int id, Object... args) {T}
  public android.content.res.Resources getResources() {T}
  public Object getSystemService(String name) {T}
  public void startActivity(Intent i) {{}}
  public Context getApplicationContext() {T}
  public SharedPreferences getSharedPreferences(String n, int m) {T}
}}""")
add("android.content.ContextWrapper", "public class ContextWrapper extends Context {}")
add("android.content.Intent", f"""public class Intent {{
  public static final int FLAG_ACTIVITY_NEW_TASK = 0x10000000; public static final int FLAG_ACTIVITY_CLEAR_TASK = 0x8000;
  public Intent() {{}} public Intent(Context c, Class<?> cls) {{}}
  public Intent putExtra(String n, long v) {T} public long getLongExtra(String n, long d) {{ return d; }}
  public Intent addFlags(int f) {{ return this; }}
}}""")
add("android.content.SharedPreferences", """public interface SharedPreferences {
  String getString(String k, String d); float getFloat(String k, float d); boolean getBoolean(String k, boolean d); long getLong(String k, long d);
  Editor edit();
  interface Editor { Editor putString(String k, String v); Editor putFloat(String k, float v); Editor putBoolean(String k, boolean v);
    Editor putLong(String k, long v); Editor remove(String k); void apply(); }
}""")
add("android.content.ContentValues", """public final class ContentValues {
  public void put(String k, String v) {} public void put(String k, Byte v) {} public void put(String k, Short v) {} public void put(String k, Integer v) {}
  public void put(String k, Long v) {} public void put(String k, Float v) {} public void put(String k, Double v) {} public void put(String k, Boolean v) {}
  public void put(String k, byte[] v) {} public void putNull(String k) {} }""")
add("android.content.ClipboardManager", "public class ClipboardManager { public void setPrimaryClip(ClipData c) {} }")
add("android.content.ClipData", f"public class ClipData {{ public static ClipData newPlainText(CharSequence l, CharSequence t) {T} }}")
add("android.content.DialogInterface", """public interface DialogInterface { interface OnClickListener { void onClick(DialogInterface d, int which); }
  interface OnCancelListener { void onCancel(DialogInterface d); } interface OnDismissListener { void onDismiss(DialogInterface d); } }""")
add("android.content.ComponentCallbacks", "public interface ComponentCallbacks {}")
add("android.content.res.ColorStateList", f"public class ColorStateList {{ public static ColorStateList valueOf(int c) {T} }}")
add("android.content.res.Resources", f"public class Resources {{ public String getQuantityString(int id, int q, Object... a) {T} public android.util.DisplayMetrics getDisplayMetrics() {T} }}")
add("android.content.res.Configuration", "public class Configuration {}")
add("android.util.DisplayMetrics", "public class DisplayMetrics { public float density; }")
add("android.util.Log", """public final class Log { public static int e(String t, String m) { return 0; } public static int e(String t, String m, Throwable e) { return 0; }
  public static int w(String t, String m) { return 0; } public static int w(String t, String m, Throwable e) { return 0; } }""")
add("android.util.AttributeSet", "public interface AttributeSet {}")
add("android.graphics.drawable.Drawable", "public abstract class Drawable {}")
add("android.R", "public final class R { public static final class layout { public static final int simple_dropdown_item_1line = 0; } }")
# ------------------------------------------------------------------------------------------------ android.database
add("android.database.Cursor", "public interface Cursor { boolean moveToFirst(); boolean moveToNext(); long getLong(int i); String getString(int i); boolean isNull(int i); void close(); }")
add("android.database.sqlite.SQLiteException", "public class SQLiteException extends android.database.SQLException {}")
add("android.database.SQLException", "public class SQLException extends RuntimeException {}")
add("android.database.sqlite.SQLiteConstraintException", "public class SQLiteConstraintException extends SQLiteException {}")
add("android.database.sqlite.SQLiteDatabase", f"""public class SQLiteDatabase {{
  public interface CursorFactory {{}}
  public void execSQL(String sql) {{}} public long insertOrThrow(String table, String nullColumnHack, android.content.ContentValues v) {T}
  public android.database.Cursor rawQuery(String sql, String[] args) {T}
  public int update(String t, android.content.ContentValues v, String where, String[] args) {{ return 0; }}
  public int delete(String t, String where, String[] args) {{ return 0; }} public void setForeignKeyConstraintsEnabled(boolean b) {{}}
}}""")
add("android.database.sqlite.SQLiteOpenHelper", f"""public abstract class SQLiteOpenHelper {{
  public SQLiteOpenHelper(android.content.Context c, String name, SQLiteDatabase.CursorFactory f, int version) {{}}
  public void onConfigure(SQLiteDatabase db) {{}} public abstract void onCreate(SQLiteDatabase db);
  public abstract void onUpgrade(SQLiteDatabase db, int oldVersion, int newVersion);
  public SQLiteDatabase getReadableDatabase() {T} public SQLiteDatabase getWritableDatabase() {T}
}}""")
# ------------------------------------------------------------------------------------------------ android.app / os
add("android.app.Application", "public class Application extends android.content.ContextWrapper { public void onCreate() {} }")
add("android.app.Dialog", """public class Dialog { public void setContentView(android.view.View v) {} public void show() {} public void dismiss() {} public boolean isShowing() { return false; } }""")
add("android.app.Activity", f"""public class Activity extends android.content.ContextWrapper {{
  public static final int RESULT_OK = -1; public static final int RESULT_CANCELED = 0;
  protected void onCreate(android.os.Bundle b) {{}} protected void onStart() {{}} protected void onResume() {{}} protected void onPause() {{}}
  protected void onStop() {{}} protected void onDestroy() {{}} protected void onSaveInstanceState(android.os.Bundle b) {{}}
  protected void onActivityResult(int requestCode, int resultCode, android.content.Intent data) {{}}
  public void startActivityForResult(android.content.Intent i, int requestCode) {{}}
  public void finish() {{}} public boolean isFinishing() {{ return false; }} public boolean isDestroyed() {{ return false; }}
  public android.content.Intent getIntent() {T}
  public void setContentView(android.view.View v) {{}} public void setResult(int r) {{}} public void setResult(int r, android.content.Intent d) {{}}
  public android.view.LayoutInflater getLayoutInflater() {T} public <T extends android.view.View> T findViewById(int id) {T}
  public android.app.Application getApplication() {T} public void runOnUiThread(Runnable r) {{}} public android.view.MenuInflater getMenuInflater() {T}
}}""")
add("android.os.Bundle", f"""public final class Bundle {{ public long getLong(String k, long d) {{ return d; }} public String getString(String k, String d) {{ return d; }}
  public void putLong(String k, long v) {{}} public void putString(String k, String v) {{}} }}""")
add("android.os.Looper", f"public final class Looper {{ public static Looper getMainLooper() {T} }}")
add("android.os.Handler", """public class Handler { public Handler(Looper l) {} public boolean post(Runnable r) { return true; }
  public boolean postDelayed(Runnable r, long d) { return true; } public void removeCallbacks(Runnable r) {} public void removeCallbacksAndMessages(Object t) {} }""")
add("android.os.SystemClock", "public final class SystemClock { public static long uptimeMillis() { return 0; } }")
add("android.os.Build", """public class Build { public static class VERSION { public static final int SDK_INT = 34; }
  public static class VERSION_CODES { public static final int TIRAMISU = 33; } }""")
add("android.os.Parcelable", "public interface Parcelable {}")
# ------------------------------------------------------------------------------------------------ android.text / animation
add("android.text.Editable", "public interface Editable extends CharSequence {}")
add("android.text.TextWatcher", """public interface TextWatcher { void beforeTextChanged(CharSequence s, int a, int b, int c);
  void onTextChanged(CharSequence s, int a, int b, int c); void afterTextChanged(Editable s); }""")
add("android.animation.Animator", "public abstract class Animator { public void setTarget(Object o) {} public Animator setStartDelay(long d) { return this; } public void start() {} public void cancel() {} }")
add("android.animation.AnimatorInflater", f"public class AnimatorInflater {{ public static Animator loadAnimator(android.content.Context c, int id) {T} }}")
# ------------------------------------------------------------------------------------------------ android.view
add("android.view.View", f"""public class View {{
  public static final int VISIBLE = 0; public static final int INVISIBLE = 4; public static final int GONE = 8;
  public interface OnClickListener {{ void onClick(View v); }}
  public interface OnLongClickListener {{ boolean onLongClick(View v); }}
  public interface OnFocusChangeListener {{ void onFocusChange(View v, boolean hasFocus); }}
  public interface OnCreateContextMenuListener {{}}
  public void setVisibility(int v) {{}} public void setOnClickListener(OnClickListener l) {{}} public void setOnLongClickListener(OnLongClickListener l) {{}}
  public void setOnFocusChangeListener(OnFocusChangeListener l) {{}} public boolean hasFocus() {{ return false; }} public boolean requestFocus() {{ return false; }}
  public void setBackgroundResource(int r) {{}} public void setContentDescription(CharSequence c) {{}} public void setAlpha(float a) {{}}
  public boolean canScrollVertically(int d) {{ return false; }} public void setEnabled(boolean e) {{}} public void setPadding(int l, int t, int r, int b) {{}}
  public void setTag(Object t) {{}} public Object getTag() {T} public void setLayoutParams(ViewGroup.LayoutParams p) {{}} public android.content.Context getContext() {T}
  public <T extends View> T findViewById(int id) {T}
}}""")
add("android.view.ViewGroup", """public abstract class ViewGroup extends View {
  public static class LayoutParams { public static final int MATCH_PARENT = -1; public static final int WRAP_CONTENT = -2; public LayoutParams(int w, int h) {} }
  public static class MarginLayoutParams extends LayoutParams { public int topMargin; public MarginLayoutParams(int w, int h) { super(w, h); } }
  public void addView(View v) {} public void removeView(View v) {}
}""")
add("android.view.LayoutInflater", f"""public abstract class LayoutInflater {{ public static LayoutInflater from(android.content.Context c) {T}
  public View inflate(int res, ViewGroup root) {T} public View inflate(int res, ViewGroup root, boolean attach) {T} }}""")
add("android.view.KeyEvent", "public class KeyEvent {}")
add("android.view.Menu", "public interface Menu {}")
add("android.view.MenuItem", "public interface MenuItem { int getItemId(); }")
add("android.view.MenuInflater", "public class MenuInflater { public void inflate(int res, Menu m) {} }")
add("android.view.inputmethod.EditorInfo", "public class EditorInfo { public static final int IME_ACTION_DONE = 6; }")
add("android.view.inputmethod.InputMethodManager", "public class InputMethodManager { public static final int SHOW_IMPLICIT = 1; public boolean showSoftInput(android.view.View v, int f) { return true; } }")
# ------------------------------------------------------------------------------------------------ android.widget
W = "android.widget."
add(W + "TextView", f"""public class TextView extends android.view.View {{
  public TextView() {{}} public TextView(android.content.Context c) {{}}
  public interface OnEditorActionListener {{ boolean onEditorAction(TextView v, int actionId, android.view.KeyEvent e); }}
  public void setText(CharSequence t) {{}} public void setText(int r) {{}} public CharSequence getText() {T}
  public void setTextColor(int c) {{}} public void setTextAppearance(int r) {{}}
  public void setOnEditorActionListener(OnEditorActionListener l) {{}}
}}""")
add(W + "EditText", f"""public class EditText extends TextView {{
  public EditText() {{}} public EditText(android.content.Context c) {{ super(c); }}
  public android.text.Editable getText() {T} public void setSingleLine(boolean b) {{}} public void setSelection(int i) {{}}
  public void addTextChangedListener(android.text.TextWatcher w) {{}}
}}""")
add(W + "Button", "public class Button extends TextView {}")
add(W + "CompoundButton", """public abstract class CompoundButton extends Button {
  public interface OnCheckedChangeListener { void onCheckedChanged(CompoundButton b, boolean isChecked); }
  public void setChecked(boolean c) {} public boolean isChecked() { return false; } public void setOnCheckedChangeListener(OnCheckedChangeListener l) {}
}""")
add(W + "ImageView", "public class ImageView extends android.view.View { public void setImageResource(int r) {} }")
add(W + "ImageButton", "public class ImageButton extends ImageView {}")
add(W + "FrameLayout", "public class FrameLayout extends android.view.ViewGroup { public FrameLayout(android.content.Context c) {} }")
add(W + "LinearLayout", """public class LinearLayout extends android.view.ViewGroup {
  public static class LayoutParams extends android.view.ViewGroup.MarginLayoutParams { public LayoutParams(int w, int h) { super(w, h); } }
}""")
add(W + "ListAdapter", "public interface ListAdapter {}")
add(W + "Filterable", "public interface Filterable {}")
add(W + "ArrayAdapter", "public class ArrayAdapter<T> implements ListAdapter, Filterable { public ArrayAdapter(android.content.Context c, int res, java.util.List<T> items) {} }")
add(W + "AdapterView", f"""public abstract class AdapterView<T> extends android.view.ViewGroup {{
  public interface OnItemClickListener {{ void onItemClick(AdapterView<?> parent, android.view.View view, int position, long id); }}
  public Object getItemAtPosition(int p) {T}
}}""")
add(W + "AutoCompleteTextView", """public class AutoCompleteTextView extends EditText {
  public <T extends ListAdapter & Filterable> void setAdapter(T a) {} public void setText(CharSequence t, boolean filter) {}
  public void setOnItemClickListener(AdapterView.OnItemClickListener l) {}
}""")
add(W + "PopupMenu", f"""public class PopupMenu {{
  public interface OnMenuItemClickListener {{ boolean onMenuItemClick(android.view.MenuItem item); }}
  public PopupMenu(android.content.Context c, android.view.View anchor) {{}}
  public android.view.MenuInflater getMenuInflater() {T} public android.view.Menu getMenu() {T}
  public void setOnMenuItemClickListener(OnMenuItemClickListener l) {{}} public void show() {{}} }}""")
add(W + "Toast", f"""public class Toast {{ public static final int LENGTH_SHORT = 0; public static final int LENGTH_LONG = 1;
  public static Toast makeText(android.content.Context c, CharSequence t, int d) {T} public static Toast makeText(android.content.Context c, int r, int d) {T}
  public void show() {{}} }}""")
# ------------------------------------------------------------------------------------------------ material (seules les classes utilisees dans le Java)
M = "com.google.android.material."
add(M + "button.MaterialButton", "public class MaterialButton extends android.widget.Button { public void setIcon(android.graphics.drawable.Drawable d) {} public void setIconResource(int r) {} }")
add(M + "button.MaterialButtonToggleGroup", """public class MaterialButtonToggleGroup extends android.widget.LinearLayout {
  public interface OnButtonCheckedListener { void onButtonChecked(MaterialButtonToggleGroup group, int checkedId, boolean isChecked); }
  public void check(int id) {} public void addOnButtonCheckedListener(OnButtonCheckedListener l) {} }""")
add(M + "card.MaterialCardView", "public class MaterialCardView extends android.widget.FrameLayout { public MaterialCardView(android.content.Context c) { super(c); } public void setChecked(boolean b) {} }")
add(M + "textfield.TextInputLayout", "public class TextInputLayout extends android.widget.LinearLayout { public void setError(CharSequence e) {} }")
add(M + "radiobutton.MaterialRadioButton", "public class MaterialRadioButton extends android.widget.CompoundButton {}")
add(M + "slider.Slider", """public class Slider extends android.view.View {
  public interface OnChangeListener { void onValueChange(Slider slider, float value, boolean fromUser); }
  public float getValue() { return 0; } public void setValue(float v) {} public void addOnChangeListener(OnChangeListener l) {} }""")
add(M + "bottomsheet.BottomSheetDialog", "public class BottomSheetDialog extends android.app.Dialog { public BottomSheetDialog(android.content.Context c) {} }")
# ------------------------------------------------------------------------------------------------ org.json (version Android : JSONException est VERIFIEE)
add("org.json.JSONException", "public class JSONException extends Exception { public JSONException(String m) { super(m); } }")
add("org.json.JSONObject", f"""public class JSONObject {{
  public JSONObject() {{}} public JSONObject(String json) throws JSONException {{}}
  public JSONObject put(String n, Object v) throws JSONException {T} public JSONObject put(String n, boolean v) throws JSONException {T}
  public JSONObject put(String n, double v) throws JSONException {T} public JSONObject put(String n, int v) throws JSONException {T}
  public JSONObject put(String n, long v) throws JSONException {T}
  public Object opt(String n) {T} public String optString(String n) {T} public String optString(String n, String d) {T}
  public long optLong(String n, long d) {{ return d; }} public boolean optBoolean(String n, boolean d) {{ return d; }}
  public JSONObject optJSONObject(String n) {T} public JSONArray optJSONArray(String n) {T}
  public boolean has(String n) {{ return false; }} public boolean isNull(String n) {{ return false; }}
}}""")
add("org.json.JSONArray", f"""public class JSONArray {{
  public JSONArray() {{}} public JSONArray put(Object v) {T} public int length() {{ return 0; }}
  public String optString(int i, String d) {T} public JSONObject optJSONObject(int i) {T}
}}""")

for fqn, body in S.items():
    pkg, name = fqn.rsplit(".", 1)
    p = STUBS / pkg.replace(".", "/") / f"{name}.java"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f"package {pkg};\n{body}\n", encoding="utf-8")

# ------------------------------------------------------------------------------------------------ R.java
RES = PROJ / "res"
ids, names = set(), {t: set() for t in ("string", "plurals", "color", "dimen", "drawable", "layout", "menu", "animator", "style", "bool")}
for f in RES.rglob("*.xml"):
    kind = f.parent.name.split("-")[0]
    txt = f.read_text(encoding="utf-8")
    ids.update(re.findall(r"@\+id/([A-Za-z0-9_]+)", txt))
    if kind in ("drawable", "layout", "menu", "animator", "color"):
        names[kind].add(f.stem)
    elif kind == "values":
        for el in ET.parse(f).getroot():
            n = el.get("name")
            if not n:
                continue
            if el.tag in ("string", "plurals", "color", "dimen", "bool"):
                names[el.tag].add(n)
            elif el.tag == "style":
                names["style"].add(n.replace(".", "_"))
r = ["package com.example.ollamachat;", "public final class R {"]
r.append("  public static final class id { " + " ".join(f"public static final int {i} = 0;" for i in sorted(ids)) + " }")
for k in sorted(names):
    r.append(f"  public static final class {k} {{ " + " ".join(f"public static final int {n} = 0;" for n in sorted(names[k])) + " }")
r.append("}")
(GEN / "R.java").write_text("\n".join(r), encoding="utf-8")
print(f"stubs: {len(S)}  ids: {len(ids)}  ->  {OUT}")
