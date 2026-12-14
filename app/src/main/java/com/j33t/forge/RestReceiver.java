package com.j33t.forge;
import android.app.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.media.*;
import android.os.Build;
import android.os.SystemClock;
import android.Manifest;

public class RestReceiver extends BroadcastReceiver {
 private static final int REQUEST=101, NOTICE=102;
 private static PendingIntent pending(Context c,Intent i,int flags){return PendingIntent.getBroadcast(c,REQUEST,i,flags|PendingIntent.FLAG_IMMUTABLE);}
 static void cancel(Context c){AlarmManager a=c.getSystemService(AlarmManager.class);PendingIntent p=pending(c,new Intent(c,RestReceiver.class),PendingIntent.FLAG_NO_CREATE);if(p!=null){a.cancel(p);p.cancel();}c.getSystemService(NotificationManager.class).cancel(NOTICE);RestWidget.idle(c);}
 static void schedule(Context c,long end,String label,boolean sound,boolean vibrate){cancel(c);Intent i=new Intent(c,RestReceiver.class).putExtra("label",label).putExtra("sound",sound).putExtra("vibrate",vibrate);PendingIntent p=pending(c,i,PendingIntent.FLAG_UPDATE_CURRENT);AlarmManager a=c.getSystemService(AlarmManager.class);long at=SystemClock.elapsedRealtime()+Math.max(0,end-System.currentTimeMillis());RestWidget.running(c,end,label);try{if(Build.VERSION.SDK_INT<31||a.canScheduleExactAlarms()){a.setExactAndAllowWhileIdle(AlarmManager.ELAPSED_REALTIME_WAKEUP,at,p);}else{a.setAndAllowWhileIdle(AlarmManager.ELAPSED_REALTIME_WAKEUP,at,p);}}catch(SecurityException e){a.setAndAllowWhileIdle(AlarmManager.ELAPSED_REALTIME_WAKEUP,at,p);}}
 @Override public void onReceive(Context c,Intent i){RestWidget.finished(c);if(Build.VERSION.SDK_INT>=33&&c.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED)return;boolean sound=i.getBooleanExtra("sound",true),vib=i.getBooleanExtra("vibrate",true);String channel="rest_"+(sound?"s":"q")+(vib?"v":"n");NotificationManager nm=c.getSystemService(NotificationManager.class);NotificationChannel nc=new NotificationChannel(channel,"Rest reminders "+(sound?"sound":"silent")+(vib?" + vibration":""),NotificationManager.IMPORTANCE_HIGH);nc.enableVibration(vib);if(vib)nc.setVibrationPattern(new long[]{0,250,100,250});if(!sound)nc.setSound(null,null);else nc.setSound(RingtoneManager.getDefaultUri(RingtoneManager.TYPE_NOTIFICATION),new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_NOTIFICATION).build());nm.createNotificationChannel(nc);PendingIntent open=PendingIntent.getActivity(c,103,new Intent(c,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);nm.notify(NOTICE,new Notification.Builder(c,channel).setSmallIcon(R.drawable.ic_forge).setContentTitle("Rest complete — next set!").setContentText(i.getStringExtra("label")).setContentIntent(open).setAutoCancel(true).setCategory(Notification.CATEGORY_REMINDER).build());}
}
