package uz.homework.calculator;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.database.Cursor;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.provider.OpenableColumns;
import android.text.TextUtils;
import android.text.format.Formatter;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.widget.*;
import java.io.*;
import java.util.*;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends Activity {
    private static final int PICK = 10, EXPORT = 11, INSTALL_PERMISSION = 12;
    private static final int BG = 0xff080808, PANEL = 0xff191919, GOLD = 0xffffffff;
    private static final ExecutorService IO = Executors.newSingleThreadExecutor();
    private LinearLayout root;
    private TextView display, status, preview;
    private String expression = "";
    private boolean unlocked, picking, busy, answered;
    private File exportFile;
    private File pendingInstall;
    private int filter;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        if (state != null) {
            String path = state.getString("export");
            if (path != null) exportFile = new File(path);
            String pending = state.getString("install");
            if (pending != null) pendingInstall = new File(pending);
        }
        calculator();
    }
    @Override protected void onSaveInstanceState(Bundle out) {
        if (exportFile != null) out.putString("export", exportFile.getPath());
        if (pendingInstall != null) out.putString("install", pendingInstall.getPath());
        super.onSaveInstanceState(out);
    }
    @Override public void onWindowFocusChanged(boolean focused) {
        super.onWindowFocusChanged(focused);
        if (focused) getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
    }
    @Override protected void onStop() {
        super.onStop();
        if (!picking) { unlocked = false; expression = ""; calculator(); }
    }
    @Override public void onBackPressed() {
        if (unlocked) { unlocked = false; expression = ""; calculator(); }
        else super.onBackPressed();
    }
    private int dp(int n) { return Math.round(n * getResources().getDisplayMetrics().density); }
    private GradientDrawable shape(int color, int radius) {
        GradientDrawable d = new GradientDrawable(); d.setColor(color); d.setCornerRadius(dp(radius)); return d;
    }
    private TextView text(String value, int size, int color) {
        TextView t = new TextView(this); t.setText(value); t.setTextSize(size); t.setTextColor(color); return t;
    }
    private void base() {
        root = new LinearLayout(this); root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(18), dp(20), dp(18), dp(16)); root.setBackgroundColor(BG); setContentView(root);
    }
    private Button button(String label, int color, View.OnClickListener click) {
        Button b = new Button(this); b.setText(label); b.setTextSize(18); b.setTextColor(color == GOLD ? BG : Color.WHITE);
        b.setAllCaps(false); b.setBackground(shape(color, 14)); b.setOnClickListener(click); return b;
    }
    private void calculator() {
        base();
        TextView title = text("Calculator", 22, Color.WHITE); title.setTypeface(null, Typeface.BOLD); root.addView(title);
        TextView subtitle = text("Sodda. Aniq. Har kuni.", 12, 0xff999999); subtitle.setPadding(0, dp(6), 0, dp(20)); root.addView(subtitle);
        display = text(expression.isEmpty() ? "0" : expression, 42, Color.WHITE);
        display.setBackground(shape(PANEL, 18));
        display.setGravity(Gravity.CENTER_VERTICAL | Gravity.END); display.setPadding(dp(16), dp(12), dp(16), dp(12));
        display.setAutoSizeTextTypeUniformWithConfiguration(18, 52, 2, android.util.TypedValue.COMPLEX_UNIT_SP);
        root.addView(display, new LinearLayout.LayoutParams(-1, 0, 1));
        preview = text("Natija uchun = bosing", 13, 0xff999999); preview.setGravity(Gravity.END); preview.setPadding(0, dp(8), dp(8), dp(16)); root.addView(preview);
        String[][] keys = {{"AC", "⌫", "%", "÷"}, {"7", "8", "9", "×"}, {"4", "5", "6", "−"}, {"1", "2", "3", "+"}, {"00", "0", ".", "="}};
        for (String[] row : keys) {
            LinearLayout line = new LinearLayout(this);
            for (String key : row) {
                boolean accent = key.equals("=");
                Button b = button(key, accent ? GOLD : PANEL, v -> key(key));
                b.setTextSize(24);
                LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, -1, 1); p.setMargins(dp(4), dp(4), dp(4), dp(4)); line.addView(b, p);
            }
            root.addView(line, new LinearLayout.LayoutParams(-1, 0, 0.42f));
        }
    }
    private void key(String key) {
        if (key.equals("AC")) { expression = ""; answered = false; }
        else if (key.equals("⌫")) { if (!expression.isEmpty()) expression = expression.substring(0, expression.length() - 1); answered = false; }
        else if (key.equals("=")) {
            try { expression = Calculation.evaluate(expression.isEmpty() ? "0" : expression); answered = true; }
            catch (RuntimeException e) { toast("Hisobni tekshiring. Nolga bo‘lish mumkin emas."); }
        } else {
            String k = key.equals("−") ? "-" : key;
            boolean number = k.matches("[0-9]+") || k.equals(".");
            if (answered && number) expression = "";
            answered = false;
            expression = Calculation.append(expression, k);
        }
        if (expression.equals("1677")) { expression = ""; unlocked = true; vault(); }
        else {
            display.setText(expression.isEmpty() ? "0" : expression);
            try {
                String result = Calculation.evaluate(expression);
                preview.setText(answered ? "Natija" : !result.equals(expression) ? "= " + result : "Natija uchun = bosing");
            } catch (RuntimeException e) { preview.setText(expression.isEmpty() ? "Natija uchun = bosing" : "Keyingi sonni kiriting"); }
        }
    }
    private File vaultDir() { File f = new File(getFilesDir(), "vault"); f.mkdirs(); return f; }
    private List<File> files() {
        ArrayList<File> result = new ArrayList<>();
        File[] dirs = vaultDir().listFiles();
        if (dirs != null) for (File dir : dirs) {
            File[] contents = dir.listFiles((f) -> !f.getName().equals(".importing"));
            if (contents != null) Collections.addAll(result, contents);
        }
        result.sort((a,b) -> Long.compare(b.lastModified(), a.lastModified())); return result;
    }
    private void vault() {
        base();
        LinearLayout header = new LinearLayout(this); header.setGravity(Gravity.CENTER_VERTICAL);
        TextView title = text("Fayllar", 25, Color.WHITE); title.setTypeface(null, Typeface.BOLD);
        header.addView(title, new LinearLayout.LayoutParams(0, -2, 1));
        header.addView(button("Yopish", PANEL, v -> { unlocked = false; expression = ""; calculator(); })); root.addView(header);
        List<File> all = files(); long total = 0; for (File f : all) total += f.length();
        TextView info = text(all.size() + " ta fayl · " + Formatter.formatFileSize(this, total), 14, 0xff999999);
        info.setPadding(0, dp(12), 0, dp(16)); root.addView(info);
        Button addTop = button("+ Qo‘shish", GOLD, v -> pick()); addTop.setEnabled(!busy);
        LinearLayout.LayoutParams addTopParams = new LinearLayout.LayoutParams(-1, dp(52));
        addTopParams.setMargins(0, 0, 0, dp(14)); root.addView(addTop, addTopParams);
        LinearLayout tabs = new LinearLayout(this);
        String[] labels = {"Barchasi", "Videolar", "O‘yin/fayl"};
        for (int i = 0; i < labels.length; i++) {
            final int index = i;
            Button b = button(labels[i], filter == i ? GOLD : PANEL, v -> { filter = index; vault(); }); b.setTextSize(13);
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, dp(44), 1); p.setMargins(0, 0, dp(5), dp(12)); tabs.addView(b, p);
        }
        root.addView(tabs);
        List<File> visible = new ArrayList<>();
        for (File f : all) { boolean video = VaultProvider.mime(f.getName()).startsWith("video/"); if (filter == 0 || filter == 1 && video || filter == 2 && !video) visible.add(f); }
        ListView list = new ListView(this); list.setDividerHeight(dp(8));
        list.setAdapter(new ArrayAdapter<File>(this, android.R.layout.simple_list_item_2, android.R.id.text1, visible) {
            @Override public View getView(int position, View convert, android.view.ViewGroup parent) {
                File f = getItem(position);
                LinearLayout row = new LinearLayout(MainActivity.this); row.setGravity(Gravity.CENTER_VERTICAL);
                row.setBackground(shape(PANEL, 14)); row.setPadding(dp(14), dp(16), dp(14), dp(16));
                LinearLayout labels = new LinearLayout(MainActivity.this); labels.setOrientation(LinearLayout.VERTICAL);
                TextView name = text(f.getName(), 16, Color.WHITE); name.setMaxLines(2); name.setEllipsize(TextUtils.TruncateAt.END); labels.addView(name);
                labels.addView(text(Formatter.formatFileSize(MainActivity.this, f.length()) + " · ⋯", 12, 0xff999999));
                row.addView(labels, new LinearLayout.LayoutParams(0, -2, 1));
                Button open = button("Ochish", GOLD, v -> openFile(f)); open.setTextSize(14);
                LinearLayout.LayoutParams openParams = new LinearLayout.LayoutParams(dp(84), dp(46)); openParams.setMargins(dp(10), 0, 0, 0); row.addView(open, openParams);
                labels.setOnClickListener(v -> fileMenu(f));
                return row;
            }
        });
        list.setOnItemClickListener((parent, view, position, id) -> fileMenu(visible.get(position)));
        if (visible.isEmpty()) {
            TextView empty = text("Hozircha fayl yo‘q\n\nVideo yoki o‘yin faylini\n+ orqali qo‘shing", 20, 0xff999999); empty.setGravity(Gravity.CENTER); root.addView(empty, new LinearLayout.LayoutParams(-1, 0, 1));
        } else root.addView(list, new LinearLayout.LayoutParams(-1, 0, 1));
        status = text(busy ? "Fayllar ko‘chirilmoqda…" : "Ochish — faylni ko‘rish · Fayl nomi — boshqa amallar", 12, 0xff999999); status.setPadding(0, dp(10), 0, dp(10)); root.addView(status);
        Button add = button("+   Fayl qo‘shish", GOLD, v -> pick()); add.setEnabled(!busy); root.addView(add, new LinearLayout.LayoutParams(-1, dp(58)));
    }
    private void pick() {
        if (busy) return;
        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).setType("*/*").addCategory(Intent.CATEGORY_OPENABLE);
        i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true); picking = true;
        try { startActivityForResult(i, PICK); } catch (RuntimeException e) { picking = false; toast("Fayl tanlash oynasi mavjud emas"); }
    }
    private Uri uri(File f) { return new Uri.Builder().scheme("content").authority(getPackageName() + ".files").appendPath(f.getParentFile().getName()).appendPath(f.getName()).build(); }
    private void openFile(File f) {
        if (!f.isFile()) { toast("Fayl topilmadi. Qayta qo‘shing."); return; }
        String mime = VaultProvider.mime(f.getName());
        if (mime.startsWith("video/")) startActivity(new Intent(this, VideoActivity.class).setData(uri(f)));
        else {
            if (f.getName().toLowerCase(java.util.Locale.ROOT).endsWith(".apk")) {
                if (!getPackageManager().canRequestPackageInstalls()) {
                    pendingInstall = f; picking = true;
                    toast("Android sozlamasida bu ilovadan o‘rnatishga ruxsat bering, so‘ng orqaga qayting.");
                    try { startActivityForResult(new Intent(android.provider.Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + getPackageName())), INSTALL_PERMISSION); }
                    catch (android.content.ActivityNotFoundException e) { pendingInstall = null; picking = false; toast("APKni eksport qilib fayl menejeridan oching."); }
                    return;
                }
                mime = "application/vnd.android.package-archive";
            }
            Intent intent = new Intent(Intent.ACTION_VIEW).setDataAndType(uri(f), mime.equals("application/octet-stream") ? "*/*" : mime).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            intent.setClipData(android.content.ClipData.newRawUri("Fayl", uri(f)));
            try { startActivity(intent); }
            catch (android.content.ActivityNotFoundException e) { toast("Bu fayl uchun mos ilova topilmadi. Eksport qilib ochishingiz mumkin."); }
            catch (SecurityException e) { toast("Android fayl ochishga ruxsat bermadi. Eksport qilib oching."); }
        }
    }
    private void fileMenu(File f) {
        new AlertDialog.Builder(this).setTitle(f.getName()).setItems(new String[]{"Ochish", "Telefonga eksport qilish", "O‘chirish"}, (dialog, which) -> {
            if (which == 0) {
                openFile(f);
            } else if (which == 1) {
                exportFile = f;
                Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT).setType(VaultProvider.mime(f.getName())).addCategory(Intent.CATEGORY_OPENABLE).putExtra(Intent.EXTRA_TITLE, f.getName());
                picking = true;
                try { startActivityForResult(i, EXPORT); } catch (RuntimeException e) { picking = false; toast("Eksport oynasi ochilmadi"); }
            } else new AlertDialog.Builder(this).setTitle("Fayl o‘chirilsinmi?").setMessage(f.getName()).setNegativeButton("Bekor qilish", null).setPositiveButton("O‘chirish", (d,w) -> {
                if (!f.delete()) toast("O‘chirib bo‘lmadi"); else f.getParentFile().delete(); vault();
            }).show();
        }).show();
    }
    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data); picking = false;
        if (request == INSTALL_PERMISSION) {
            File pending = pendingInstall; pendingInstall = null;
            if (pending != null && getPackageManager().canRequestPackageInstalls()) openFile(pending);
            else toast("O‘rnatish ruxsati berilmadi.");
            return;
        }
        if (result != RESULT_OK || data == null) return;
        if (request == PICK) {
            ArrayList<Uri> uris = new ArrayList<>();
            if (data.getClipData() != null) for (int n = 0; n < data.getClipData().getItemCount(); n++) uris.add(data.getClipData().getItemAt(n).getUri());
            else if (data.getData() != null) uris.add(data.getData());
            busy = true; if (unlocked) vault();
            IO.execute(() -> {
                int success = 0;
                for (Uri u : uris) { try { importFile(u); success++; } catch (Exception ignored) { } }
                final String message = success + " ta fayl saqlandi" + (success < uris.size() ? ". Ayrim fayllar nusxalanmadi: xotira yoki fayl ruxsatini tekshiring." : "");
                runOnUiThread(() -> { busy = false; if (!isDestroyed()) { toast(message); if (unlocked) vault(); } });
            });
        } else if (request == EXPORT && data.getData() != null && exportFile != null) {
            final File source = exportFile; final Uri destination = data.getData(); exportFile = null;
            IO.execute(() -> {
                String message;
                try (InputStream in = new FileInputStream(source); OutputStream out = getContentResolver().openOutputStream(destination, "wt")) { copy(in, out); message = "Fayl eksport qilindi"; }
                catch (Exception e) { message = "Eksport bajarilmadi. Xotirani tekshiring."; }
                final String resultText = message; runOnUiThread(() -> { if (!isDestroyed()) toast(resultText); });
            });
        }
    }
    private void importFile(Uri uri) throws IOException {
        String name = "fayl";
        try (Cursor c = getContentResolver().query(uri, new String[]{OpenableColumns.DISPLAY_NAME}, null, null, null)) {
            if (c != null && c.moveToFirst() && !c.isNull(0)) name = c.getString(0);
        }
        name = name.replaceAll("[\\\\/\\p{Cntrl}]", "_");
        if (name.startsWith(".") || name.isEmpty()) name = "fayl_" + name;
        File dir = new File(vaultDir(), UUID.randomUUID().toString());
        if (!dir.mkdirs()) throw new IOException("Folder");
        File temp = new File(dir, ".importing");
        boolean done = false;
        try {
            try (InputStream in = getContentResolver().openInputStream(uri); OutputStream out = new FileOutputStream(temp)) { copy(in, out); }
            if (!temp.renameTo(new File(dir, name))) throw new IOException("Rename");
            done = true;
        } finally { if (!done) { temp.delete(); dir.delete(); } }
    }
    private static void copy(InputStream in, OutputStream out) throws IOException {
        if (in == null || out == null) throw new IOException("Stream");
        byte[] buffer = new byte[128 * 1024]; int n;
        while ((n = in.read(buffer)) != -1) out.write(buffer, 0, n);
        out.flush();
    }
    private void toast(String value) { Toast.makeText(this, value, Toast.LENGTH_LONG).show(); }
}
