package uz.homework.calculator;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;
import android.webkit.MimeTypeMap;
import java.io.File;
import java.io.FileNotFoundException;
import java.util.Locale;

public class VaultProvider extends ContentProvider {
    public boolean onCreate() { return true; }
    private File file(Uri uri) throws FileNotFoundException {
        try {
            File root = new File(getContext().getFilesDir(), "vault").getCanonicalFile();
            if (uri.getPathSegments().size() != 2) throw new FileNotFoundException();
            File f = new File(new File(root, uri.getPathSegments().get(0)), uri.getPathSegments().get(1)).getCanonicalFile();
            if (!f.getPath().startsWith(root.getPath() + File.separator) || !f.isFile()) throw new FileNotFoundException();
            return f;
        } catch (java.io.IOException e) { throw new FileNotFoundException(); }
    }
    static String mime(String name) {
        int dot = name.lastIndexOf('.');
        String value = dot < 0 ? null : MimeTypeMap.getSingleton().getMimeTypeFromExtension(name.substring(dot + 1).toLowerCase(Locale.ROOT));
        return value == null ? "application/octet-stream" : value;
    }
    public String getType(Uri uri) { return mime(uri.getLastPathSegment()); }
    public ParcelFileDescriptor openFile(Uri uri, String mode) throws FileNotFoundException {
        if (!"r".equals(mode)) throw new FileNotFoundException("Read only");
        return ParcelFileDescriptor.open(file(uri), ParcelFileDescriptor.MODE_READ_ONLY);
    }
    public Cursor query(Uri uri, String[] projection, String selection, String[] args, String order) {
        String[] cols = projection == null ? new String[]{OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE} : projection;
        MatrixCursor c = new MatrixCursor(cols);
        try {
            File f = file(uri);
            Object[] values = new Object[cols.length];
            for (int i = 0; i < cols.length; i++) {
                if (OpenableColumns.DISPLAY_NAME.equals(cols[i])) values[i] = f.getName();
                else if (OpenableColumns.SIZE.equals(cols[i])) values[i] = f.length();
            }
            c.addRow(values);
        } catch (FileNotFoundException ignored) { }
        return c;
    }
    public Uri insert(Uri uri, ContentValues values) { throw new UnsupportedOperationException(); }
    public int update(Uri uri, ContentValues values, String selection, String[] args) { throw new UnsupportedOperationException(); }
    public int delete(Uri uri, String selection, String[] args) { throw new UnsupportedOperationException(); }
}
