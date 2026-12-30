package local.steps;
import android.app.Activity;
import android.content.pm.PackageManager;
import android.os.Bundle;
import android.widget.Toast;

/** Opened by a tap on the panel: asks once for permission, else reads right now and closes again. */
public class Main extends Activity {
  static final String P = "android.permission.health.";
  static final String[] ASK = {P + "READ_STEPS", P + "READ_DISTANCE", P + "READ_FLOORS_CLIMBED", P + "READ_ACTIVE_CALORIES_BURNED", P + "READ_TOTAL_CALORIES_BURNED", P + "READ_HEALTH_DATA_IN_BACKGROUND"};
  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    if ("android.intent.action.VIEW_PERMISSION_USAGE".equals(getIntent().getAction())) {
      Toast.makeText(this, "Shows your steps on your own home screen. Nothing leaves the phone.", Toast.LENGTH_LONG).show(); finish(); return;
    }
    if (checkSelfPermission(ASK[0]) != PackageManager.PERMISSION_GRANTED) { if (b == null) requestPermissions(ASK, 1); } else go();
  }
  @Override public void onRequestPermissionsResult(int r, String[] p, int[] g) {
    if (checkSelfPermission(ASK[0]) == PackageManager.PERMISSION_GRANTED) go(); else finish();
  }
  void go() { Job.plan(this); Read.now(getApplicationContext(), null); finish(); overridePendingTransition(0, 0); }
}
