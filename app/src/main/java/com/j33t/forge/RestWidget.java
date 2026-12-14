package com.j33t.forge;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.SystemClock;
import android.widget.RemoteViews;
import android.view.View;
public class RestWidget extends AppWidgetProvider {
 static SharedPreferences prefs(Context c){return c.getSharedPreferences("forge_widget",0);}
 static void state(Context c,String mode,long end,long seconds,String label){prefs(c).edit().putString("mode",mode).putLong("end",end).putLong("seconds",seconds).putString("label",label).apply();update(c);}
 static void running(Context c,long end,String label){state(c,"running",end,0,label);}
 static void paused(Context c,long seconds,String label){state(c,"paused",0,seconds,label);}
 static void idle(Context c){state(c,"idle",0,0,"Open FORGE to start a timer");}
 static void finished(Context c){state(c,"finished",0,0,"Rest complete — next set");}
 static void update(Context c){AppWidgetManager m=AppWidgetManager.getInstance(c);int[] ids=m.getAppWidgetIds(new ComponentName(c,RestWidget.class));for(int id:ids)render(c,m,id);}
 static void render(Context c,AppWidgetManager m,int id){SharedPreferences p=prefs(c);String mode=p.getString("mode","idle"),label=p.getString("label","Open FORGE to start a timer");long end=p.getLong("end",0),secs=p.getLong("seconds",0);RemoteViews v=new RemoteViews(c.getPackageName(),R.layout.rest_widget);boolean running="running".equals(mode)&&end>System.currentTimeMillis();v.setViewVisibility(R.id.widget_clock,running?View.VISIBLE:View.GONE);v.setViewVisibility(R.id.widget_static,running?View.GONE:View.VISIBLE);if(running){v.setChronometerCountDown(R.id.widget_clock,true);v.setChronometer(R.id.widget_clock,SystemClock.elapsedRealtime()+Math.max(0,end-System.currentTimeMillis()),null,true);}else{v.setChronometer(R.id.widget_clock,SystemClock.elapsedRealtime(),null,false);v.setTextViewText(R.id.widget_static,"paused".equals(mode)?String.format(java.util.Locale.ROOT,"%02d:%02d",secs/60,secs%60):"00:00");if("running".equals(mode))label="Rest complete — next set";}v.setTextViewText(R.id.widget_label,label);Intent open=new Intent(c,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TOP);v.setOnClickPendingIntent(R.id.widget_root,PendingIntent.getActivity(c,111,open,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE));m.updateAppWidget(id,v);}
 @Override public void onUpdate(Context c,AppWidgetManager m,int[] ids){for(int id:ids)render(c,m,id);}
}
