package uz.homework.calculator;

import android.app.Activity;
import android.os.Bundle;
import android.view.WindowManager;
import android.widget.MediaController;
import android.widget.Toast;
import android.widget.VideoView;

public class VideoActivity extends Activity {
    private VideoView video;
    @Override public void onWindowFocusChanged(boolean focused) {
        super.onWindowFocusChanged(focused);
        if (focused) getWindow().getDecorView().setSystemUiVisibility(
            android.view.View.SYSTEM_UI_FLAG_FULLSCREEN | android.view.View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | android.view.View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
    }
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        video = new VideoView(this);
        setContentView(video);
        MediaController controls = new MediaController(this);
        controls.setAnchorView(video);
        video.setMediaController(controls);
        video.setVideoURI(getIntent().getData());
        video.setOnPreparedListener(player -> video.start());
        video.setOnErrorListener((player, what, extra) -> {
            android.content.Intent external = new android.content.Intent(android.content.Intent.ACTION_VIEW)
                .setDataAndType(getIntent().getData(), "video/*")
                .addFlags(android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION);
            external.setClipData(android.content.ClipData.newRawUri("Video", getIntent().getData()));
            try { startActivity(external); }
            catch (android.content.ActivityNotFoundException | SecurityException e) {
                Toast.makeText(this, "Bu video uchun mos pleyer topilmadi. VLC kabi pleyerda oching.", Toast.LENGTH_LONG).show();
            }
            finish();
            return true;
        });
    }
    @Override protected void onStop() { super.onStop(); video.stopPlayback(); finish(); }
}
