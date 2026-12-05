package com.alix1211.gaia.kamurocho;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.DownloadManager;
import android.net.Uri;
import android.os.Bundle;
import android.os.Environment;
import android.webkit.*;
import java.io.*;
import java.net.*;
import org.json.JSONObject;

public final class GameActivity extends Activity {
    private static final String GAME = "https://gaia.invalid/index.html";
    private static final String REPO = "Alix1211/Gaia-Olympics";
    private WebView web;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().getDecorView().setSystemUiVisibility(5894);
        web = new WebView(this);
        setContentView(web);
        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        web.setWebChromeClient(new WebChromeClient());
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                return !GAME.equals(r.getUrl().toString());
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                if (GAME.equals(r.getUrl().toString())) {
                    try { return new WebResourceResponse("text/html","utf-8",getAssets().open("index.html")); }
                    catch (IOException ignored) { }
                }
                if ("https".equals(r.getUrl().getScheme()) || "http".equals(r.getUrl().getScheme()))
                    return new WebResourceResponse("text/plain","utf-8",new ByteArrayInputStream(new byte[0]));
                return null;
            }
        });
        web.loadUrl(GAME);
        new Thread(this::checkRelease,"release-check").start();
    }

    private void checkRelease() {
        HttpURLConnection connection = null;
        try {
            connection = (HttpURLConnection)new URL("https://api.github.com/repos/"+REPO+"/releases/latest").openConnection();
            connection.setRequestProperty("User-Agent","Gaia-Android");
            connection.setConnectTimeout(5000);
            connection.setReadTimeout(5000);
            if (connection.getResponseCode()!=200) return;
            StringBuilder body=new StringBuilder();
            try(BufferedReader in=new BufferedReader(new InputStreamReader(connection.getInputStream(),"UTF-8"))){
                String line;
                while((line=in.readLine())!=null && body.length()<262144) body.append(line);
            }
            JSONObject release=new JSONObject(body.toString());
            String tag=release.getString("tag_name");
            if(!tag.matches("gaia-[0-9]{1,9}")) return;
            int version=Integer.parseInt(tag.substring(5));
            if(version<=getPackageManager().getPackageInfo(getPackageName(),0).versionCode) return;
            String url="https://github.com/"+REPO+"/releases/download/"+tag+"/Gaia.apk";
            org.json.JSONArray assets=release.getJSONArray("assets");
            for(int i=0;i<assets.length();i++) if(url.equals(assets.getJSONObject(i).optString("browser_download_url"))){
                runOnUiThread(()->{if(!isFinishing()&&!isDestroyed())new AlertDialog.Builder(this)
                    .setTitle("가이아와 같이 업데이트").setMessage("새 버전을 다운로드할까요? 다운로드가 끝나면 알림을 눌러 설치해 주세요.")
                    .setNegativeButton("나중에",null).setPositiveButton("다운로드",(dialog,id)->download(url,version)).show();});
                break;
            }
        } catch(Exception ignored) { /* The bundled game runs offline. */ }
        finally { if(connection!=null)connection.disconnect(); }
    }

    private void download(String url,int version){
        DownloadManager.Request request=new DownloadManager.Request(Uri.parse(url));
        request.setTitle("가이아와 같이 업데이트").setMimeType("application/vnd.android.package-archive")
            .setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED)
            .setDestinationInExternalFilesDir(this,Environment.DIRECTORY_DOWNLOADS,"Gaia-"+version+"-"+System.currentTimeMillis()+".apk");
        try { ((DownloadManager)getSystemService(DOWNLOAD_SERVICE)).enqueue(request); }
        catch(RuntimeException e) { android.widget.Toast.makeText(this,"다운로드를 시작할 수 없습니다.",1).show(); }
    }

    @Override protected void onPause(){web.onPause();web.pauseTimers();super.onPause();}
    @Override protected void onResume(){super.onResume();web.resumeTimers();web.onResume();}
}
