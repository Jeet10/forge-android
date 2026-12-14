package com.j33t.forge;
import android.Manifest;
import android.app.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.database.sqlite.*;
import android.net.Uri;
import android.os.*;
import android.provider.Settings;
import android.webkit.*;
import android.graphics.Color;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.util.Base64;
import java.io.*;
import java.nio.charset.StandardCharsets;
import org.json.JSONObject;

public class MainActivity extends Activity {
 private WebView web; private Store store; private String exportText; private static final int EXPORT=81, IMPORT=82, PHOTO=83;
 static class Store extends SQLiteOpenHelper {
  Store(Context c){super(c,"forge.db",null,1);}
  public void onCreate(SQLiteDatabase d){d.execSQL("CREATE TABLE state (id INTEGER PRIMARY KEY, json TEXT NOT NULL)");}
  public void onUpgrade(SQLiteDatabase d,int oldV,int newV){throw new IllegalStateException("Missing migration");}
  synchronized String read(){SQLiteDatabase db=getReadableDatabase();int count;try(Cursor c=db.rawQuery("SELECT length(json) FROM state WHERE id=1",null)){if(!c.moveToFirst())return "";count=c.getInt(0);}StringBuilder result=new StringBuilder();for(int i=1;i<=count;i+=32768){try(Cursor c=db.rawQuery("SELECT substr(json,?,32768) FROM state WHERE id=1",new String[]{String.valueOf(i)})){if(!c.moveToFirst())throw new IllegalStateException("Missing data chunk");result.append(c.getString(0));}}return result.toString();}
  synchronized boolean write(String raw){try{new JSONObject(raw); SQLiteDatabase d=getWritableDatabase(); ContentValues v=new ContentValues();v.put("id",1);v.put("json",raw);return d.insertWithOnConflict("state",null,v,SQLiteDatabase.CONFLICT_REPLACE)!=-1;}catch(Exception e){return false;}}
 }
 @Override public void onCreate(Bundle b){super.onCreate(b);getWindow().setStatusBarColor(Color.rgb(9,11,10));getWindow().setNavigationBarColor(Color.rgb(16,20,16));store=new Store(this);web=new WebView(this);web.setBackgroundColor(Color.rgb(9,11,10));setContentView(web);WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setAllowFileAccessFromFileURLs(false);s.setAllowUniversalAccessFromFileURLs(false);s.setBlockNetworkLoads(true);web.setWebViewClient(new WebViewClient(){@Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){return true;}});web.setWebChromeClient(new WebChromeClient());web.addJavascriptInterface(new Bridge(),"Android");web.loadUrl("file:///android_asset/index.html");}
 class Bridge {
  @JavascriptInterface public String load(){return store.read();}
  @JavascriptInterface public boolean save(String raw){return store.write(raw);}
  @JavascriptInterface public void schedule(long end,String label,boolean sound,boolean vibrate){RestReceiver.schedule(MainActivity.this,end,label,sound,vibrate);}
  @JavascriptInterface public void cancelTimer(){RestReceiver.cancel(MainActivity.this);}
  @JavascriptInterface public void widgetPaused(long seconds,String label){RestWidget.paused(MainActivity.this,seconds,label);}
  @JavascriptInterface public void pickPhoto(){runOnUiThread(()->{Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/*");startActivityForResult(i,PHOTO);});}
  @JavascriptInterface public void permissions(){runOnUiThread(()->{if(Build.VERSION.SDK_INT>=33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED){requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS},43);return;}askExact();});}
  @JavascriptInterface public void exportFile(String name,String mime,String raw){runOnUiThread(()->{exportText=raw;Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType(mime).putExtra(Intent.EXTRA_TITLE,name);startActivityForResult(i,EXPORT);});}
  @JavascriptInterface public void importFile(){runOnUiThread(()->{Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");startActivityForResult(i,IMPORT);});}
 }
 private void askExact(){if(Build.VERSION.SDK_INT>=31&&!getSystemService(AlarmManager.class).canScheduleExactAlarms()){new AlertDialog.Builder(this).setTitle("Accurate rest reminders").setMessage("Allow exact alarms for more reliable rest notifications while the screen is locked. Without this permission, Android may delay reminders.").setNegativeButton("Not now",null).setPositiveButton("Settings",(d,w)->{try{startActivity(new Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM,Uri.parse("package:"+getPackageName())));}catch(Exception ignored){}}).show();}else android.widget.Toast.makeText(this,"Timer permissions checked",android.widget.Toast.LENGTH_SHORT).show();}
 @Override public void onRequestPermissionsResult(int r,String[] p,int[] g){super.onRequestPermissionsResult(r,p,g);if(r==43)askExact();}
 @Override protected void onActivityResult(int r,int result,Intent data){super.onActivityResult(r,result,data);if(result!=RESULT_OK||data==null||data.getData()==null)return;try{if(r==PHOTO){readPhoto(data.getData());}else if(r==EXPORT&&exportText!=null){try(OutputStream o=getContentResolver().openOutputStream(data.getData())){if(o==null)throw new IOException();o.write(exportText.getBytes(StandardCharsets.UTF_8));}exportText=null;android.widget.Toast.makeText(this,"Export saved",0).show();}else if(r==IMPORT){try(InputStream in=getContentResolver().openInputStream(data.getData());ByteArrayOutputStream out=new ByteArrayOutputStream()){if(in==null)throw new IOException();byte[] buf=new byte[8192];int n;while((n=in.read(buf))!=-1){out.write(buf,0,n);if(out.size()>25*1024*1024)throw new IOException("Backup too large");}String raw=out.toString("UTF-8");web.evaluateJavascript("window.forgeRestore("+JSONObject.quote(raw)+")",null);}}}catch(Exception e){android.widget.Toast.makeText(this,"File operation failed",1).show();}}
 private void readPhoto(Uri uri){new Thread(()->{try{BitmapFactory.Options bounds=new BitmapFactory.Options();bounds.inJustDecodeBounds=true;try(InputStream in=getContentResolver().openInputStream(uri)){BitmapFactory.decodeStream(in,null,bounds);}if(bounds.outWidth<=0||bounds.outHeight<=0)throw new IOException("Invalid image");BitmapFactory.Options opts=new BitmapFactory.Options();opts.inSampleSize=1;while(Math.max(bounds.outWidth,bounds.outHeight)/opts.inSampleSize>1600)opts.inSampleSize*=2;Bitmap bitmap;try(InputStream in=getContentResolver().openInputStream(uri)){bitmap=BitmapFactory.decodeStream(in,null,opts);}if(bitmap==null)throw new IOException("Cannot decode photo");double scale=Math.min(1.0,1000.0/Math.max(bitmap.getWidth(),bitmap.getHeight()));Bitmap resized=Bitmap.createScaledBitmap(bitmap,Math.max(1,(int)(bitmap.getWidth()*scale)),Math.max(1,(int)(bitmap.getHeight()*scale)),true);ByteArrayOutputStream bytes=new ByteArrayOutputStream();resized.compress(Bitmap.CompressFormat.JPEG,70,bytes);if(resized!=bitmap)resized.recycle();bitmap.recycle();String value="data:image/jpeg;base64,"+Base64.encodeToString(bytes.toByteArray(),Base64.NO_WRAP);if(value.length()>=950000)throw new IOException("Photo too large");runOnUiThread(()->web.evaluateJavascript("window.forgePhoto("+JSONObject.quote(value)+")",null));}catch(Exception e){runOnUiThread(()->android.widget.Toast.makeText(this,"Unable to load photo",0).show());}}).start();}
 @Override public void onBackPressed(){web.evaluateJavascript("window.forgeBack && window.forgeBack()",r->{if(!"true".equals(r))super.onBackPressed();});}
}
