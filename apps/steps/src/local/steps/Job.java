package local.steps;
import android.app.job.*;
import android.content.ComponentName;
import android.content.Context;

/** Every 15 minutes, when Android lets it: one read, one hand-over, gone. */
public class Job extends JobService {
  static void plan(Context c) {
    JobScheduler s = c.getSystemService(JobScheduler.class);
    if (s.getPendingJob(1) == null) s.schedule(new JobInfo.Builder(1, new ComponentName(c, Job.class)).setPeriodic(15 * 60000L).setPersisted(true).build());
  }
  @Override public boolean onStartJob(JobParameters p) { Read.now(this, () -> jobFinished(p, false)); return true; }
  @Override public boolean onStopJob(JobParameters p) { return false; }
}
