package io.careertrace.app;

import android.app.Activity;
import android.accounts.Account;
import android.content.Intent;
import android.content.IntentSender;
import com.google.android.gms.auth.api.identity.AuthorizationClient;
import com.google.android.gms.auth.api.identity.AuthorizationRequest;
import com.google.android.gms.auth.api.identity.AuthorizationResult;
import com.google.android.gms.auth.api.identity.ClearTokenRequest;
import com.google.android.gms.auth.api.identity.RevokeAccessRequest;
import com.google.android.gms.auth.api.identity.Identity;
import com.google.android.gms.auth.api.signin.GoogleSignInAccount;
import com.google.android.gms.common.api.Scope;
import com.google.android.gms.common.api.ApiException;
import java.util.List;
import android.content.ActivityNotFoundException;
import android.net.Uri;
import android.os.Bundle;
import android.graphics.Color;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.Set;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Arrays;
import java.util.Collections;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Native, memory-only Gmail authorization and application dashboard. */
public final class MainActivity extends Activity {
    private static final String HOST = "careertrace.local";
    private static final String HOME = "https://" + HOST + "/index.html";
    private static final String EMPTY = "{\"mode\":\"local\",\"connected\":false,\"accounts_count\":0,\"last_sync\":null,\"cases\":[]}";
    private static final int AUTH_GMAIL = 103, PICK_JSON = 102, MAX_BYTES = 2 * 1024 * 1024;
    private static final Set<String> ASSETS = new HashSet<>(Arrays.asList("index.html", "dashboard.css", "dashboard.js", "react-ui.js", "gmail-sync.js", "locales.js", "logo.svg"));
    private static final Set<String> CATEGORIES = new HashSet<>(Arrays.asList("tech","other","unknown"));
    private static final Set<String> STATUSES = new HashSet<>(Arrays.asList("open","rejected","offer","withdrawn","unknown"));
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private WebView web;
    private String importedJson;
    private volatile long generation = 0;
    private boolean picking = false;
    private static final String GMAIL_SCOPE = "https://www.googleapis.com/auth/gmail.readonly";
    private AuthorizationClient authorization;
    private String accessToken;
    private Account gmailAccount;
    private boolean authorizing = false, syncing = false;
    private volatile long authGeneration = 0;
    private long consentTicket = -1;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        authorization = Identity.getAuthorizationClient(this);
        web = new WebView(this);
        web.setBackgroundColor(Color.rgb(16, 45, 72));
        WebView.setWebContentsDebuggingEnabled(false);
        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true); // preferences only
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setBlockNetworkLoads(true);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        settings.setSupportMultipleWindows(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setSafeBrowsingEnabled(true);
        web.setImportantForAutofill(WebView.IMPORTANT_FOR_AUTOFILL_NO);
        web.addJavascriptInterface(new Bridge(), "CareerTraceAndroid");
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                return !trustedPage(request.getUrl());
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest req) {
                Uri uri = req.getUrl();
                String path = uri.getPath();
                String name = path == null || path.length() < 2 ? "" : path.substring(1);
                if (trustedOrigin(uri) && "GET".equals(req.getMethod()) && ASSETS.contains(name)) {
                    try {
                        String mime = name.endsWith(".js") ? "application/javascript" :
                            name.endsWith(".css") ? "text/css" :
                            name.endsWith(".svg") ? "image/svg+xml" : "text/html";
                        Map<String,String> headers = new HashMap<>();
                        headers.put("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'none'; base-uri 'none'; form-action 'none'; frame-src 'none'; object-src 'none'");
                        headers.put("X-Content-Type-Options", "nosniff");
                        headers.put("Cache-Control", "no-store");
                        return new WebResourceResponse(mime,"UTF-8",200,"OK",headers,getAssets().open(name));
                    } catch (IOException ignored) { }
                }
                return new WebResourceResponse("text/plain","UTF-8",403,"Forbidden",Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));
            }
            @Override public void onPageFinished(WebView view, String url) {
                if (HOME.equals(url) && importedJson != null) deliver(importedJson);
            }
        });
        setContentView(web);
        web.loadUrl(HOME);
    }
    private static boolean trustedOrigin(Uri uri) {
        return "https".equals(uri.getScheme()) && HOST.equals(uri.getHost()) &&
            uri.getPort() == -1 && uri.getUserInfo() == null;
    }
    private static boolean trustedPage(Uri uri) {
        return trustedOrigin(uri) && "/index.html".equals(uri.getPath()) && uri.getQuery() == null;
    }
    private boolean activePage() {
        return !isDestroyed() && !isFinishing() && trustedPage(Uri.parse(web.getUrl() == null ? "" : web.getUrl()));
    }
    private final class Bridge {
        @JavascriptInterface public void connectGmail() {
            runOnUiThread(() -> { if (activePage()) authorizeAndSync(); });
        }
        @JavascriptInterface public void syncGmail() {
            runOnUiThread(() -> { if (activePage()) authorizeAndSync(); });
        }
        @JavascriptInterface public void disconnectGmail() {
            runOnUiThread(() -> { if (activePage()) disconnect(); });
        }
        @JavascriptInterface public void importFile() {
            runOnUiThread(() -> { if (!isDestroyed() && !isFinishing() && !picking && trustedPage(Uri.parse(web.getUrl() == null ? "" : web.getUrl()))) pick(); });
        }
        @JavascriptInterface public void clearFile() {
            runOnUiThread(() -> {
                if (isDestroyed() || isFinishing()) return;
                generation++;
                importedJson = null;
                String emptyData = accessToken == null ? EMPTY : EMPTY.replace("\"connected\":false", "\"connected\":true").replace("\"accounts_count\":0", "\"accounts_count\":1");
                deliver(emptyData.substring(0, emptyData.length() - 1) + ",\"cleared\":true}");
            });
        }
    }
    private void pick() {
        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        intent.setType("application/json");
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        picking = true;
        try { startActivityForResult(intent, PICK_JSON); }
        catch (ActivityNotFoundException e) {
            picking = false;
            Toast.makeText(this, "No document picker is available.", Toast.LENGTH_LONG).show();
        }
    }
    @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == AUTH_GMAIL) {
            if (consentTicket != authGeneration) return;
            authorizing = false;
            if (resultCode != RESULT_OK || data == null) { status("cancelled", "authorization_canceled"); return; }
            try { handleAuthorization(authorization.getAuthorizationResultFromIntent(data), authGeneration); }
            catch (ApiException e) { status("error", "authorization_failed"); }
            return;
        }
        if (requestCode != PICK_JSON) return;
        picking = false;
        if (resultCode != RESULT_OK || data == null || data.getData() == null) return;
        Uri uri = data.getData();
        if (!"content".equals(uri.getScheme())) return;
        long ticket = ++generation;
        worker.execute(() -> {
            try {
                String safeJson = readAndValidate(uri);
                runOnUiThread(() -> {
                    if (isDestroyed() || isFinishing() || generation != ticket) return;
                    importedJson = safeJson;
                    deliver(safeJson);
                });
            } catch (Exception e) {
                runOnUiThread(() -> {
                    if (!isDestroyed() && !isFinishing() && generation == ticket)
                        Toast.makeText(this, "Cannot import: choose a valid dashboard JSON export (max 2 MB).", Toast.LENGTH_LONG).show();
                });
            }
        });
    }
    private String readAndValidate(Uri uri) throws IOException, JSONException {
        try (InputStream stream = getContentResolver().openInputStream(uri);
             ByteArrayOutputStream buffer = new ByteArrayOutputStream()) {
            if (stream == null) throw new IOException("Missing stream");
            byte[] chunk = new byte[8192];
            int qty, total = 0;
            while ((qty = stream.read(chunk)) != -1) {
                total += qty;
                if (total > MAX_BYTES) throw new IOException("Too large");
                buffer.write(chunk, 0, qty);
            }
            JSONObject input = new JSONObject(new String(buffer.toByteArray(), StandardCharsets.UTF_8));
            JSONArray source = input.getJSONArray("cases");
            if (source.length() > 10000) throw new JSONException("Too many cases");
            JSONObject out = new JSONObject(EMPTY);
            JSONArray cases = new JSONArray();
            for (int i = 0; i < source.length(); i++) {
                JSONObject raw = source.getJSONObject(i);
                JSONObject item = new JSONObject();
                item.put("id", bounded(raw, "id", 100));
                item.put("company", bounded(raw, "company", 160));
                item.put("role", bounded(raw, "role", 160));
                item.put("category", allowed(raw.optString("category"), CATEGORIES, "unknown"));
                item.put("status", allowed(raw.optString("status"), STATUSES, "unknown"));
                item.put("applied_date", dateOrNull(raw, "applied_date"));
                item.put("first_evidence_date", dateOrNull(raw, "first_evidence_date"));
                item.put("outcome_date", dateOrNull(raw, "outcome_date"));
                item.put("request", raw.optBoolean("request", false));
                JSONArray entries = raw.optJSONArray("interviews"), interviews = new JSONArray();
                if (entries != null) {
                    if (entries.length() > 100) throw new JSONException("Too many interview records");
                    for (int j = 0; j < entries.length(); j++) {
                        JSONObject record = entries.getJSONObject(j);
                        JSONObject interview = new JSONObject();
                        interview.put("date", dateOrNull(record, "date"));
                        interview.put("status", bounded(record, "status", 30));
                        interviews.put(interview);
                    }
                }
                item.put("interviews", interviews);
                cases.put(item);
            }
            out.put("cases", cases);
            return out.toString();
        }
    }
    private static String bounded(JSONObject object, String key, int max) {
        String value = object.optString(key, "");
        return value.length() > max ? value.substring(0, max) : value;
    }
    private static String allowed(String value, Set<String> choices, String fallback) {
        return choices.contains(value) ? value : fallback;
    }
    private static Object dateOrNull(JSONObject input, String key) {
        String val = input.optString(key, "");
        return val.matches("\\d{4}-\\d{2}-\\d{2}") ? val : JSONObject.NULL;
    }
    private void authorizeAndSync() {
        if (authorizing || syncing) return;
        authorizing = true;
        final long ticket = ++authGeneration;
        status("connecting", "authorization_in_progress");
        AuthorizationRequest.Builder builder = AuthorizationRequest.builder()
             .setOptOutIncludingGrantedScopes(true)
             .setRequestedScopes(Collections.singletonList(new Scope(GMAIL_SCOPE)));
        if (gmailAccount != null) builder.setAccount(gmailAccount);
        AuthorizationRequest request = builder.build();
        authorization.authorize(request)
            .addOnSuccessListener(this, result -> {
                if (ticket != authGeneration || !activePage()) return;
                if (result.hasResolution()) {
                    try {
                        consentTicket = ticket;
                        startIntentSenderForResult(result.getPendingIntent().getIntentSender(), AUTH_GMAIL, null, 0, 0, 0);
                    } catch (IntentSender.SendIntentException e) {
                        authorizing = false; status("error", "authorization_failed");
                    }
                } else handleAuthorization(result, ticket);
            })
            .addOnFailureListener(this, e -> {
                if (ticket != authGeneration) return;
                authorizing = false;
                status("needs_setup", "authorization_failed");
            });
    }
    private void handleAuthorization(AuthorizationResult result, long ticket) {
        authorizing = false;
        if (ticket != authGeneration || !activePage()) return;
        String token = result.getAccessToken();
        List<String> scopes = result.getGrantedScopes();
        if (token == null || token.isEmpty() || scopes == null || !scopes.contains(GMAIL_SCOPE)) {
            status("error", "scope_not_granted"); return;
        }
        // Access token stays in native memory; it is never passed to JavaScript.
        accessToken = token;
        GoogleSignInAccount identityAccount = result.toGoogleSignInAccount();
        gmailAccount = identityAccount == null ? null : identityAccount.getAccount();
        syncing = true;
        status("syncing", "sync_in_progress");
        final long dataTicket = ++generation;
        worker.execute(() -> {
            try {
                JSONObject payload = GmailReader.sync(token, () -> ticket != authGeneration || dataTicket != generation ||
                    Thread.currentThread().isInterrupted(), count -> runOnUiThread(() -> {
                        if (ticket == authGeneration && !isDestroyed()) status("syncing", "sync_progress", count);
                    }));
                runOnUiThread(() -> {
                    if (ticket != authGeneration || !activePage()) return;
                    syncing = false;
                    if (dataTicket != generation) return;
                    importedJson = payload.toString();
                    deliver(importedJson);
                    status("connected", payload.optBoolean("truncated") ? "sync_limit_reached" : "sync_complete",
                        payload.optInt("messages_scanned"));
                });
            } catch (Exception e) {
                runOnUiThread(() -> {
                    if (ticket != authGeneration || !activePage()) return;
                    syncing = false;
                    if (dataTicket != generation) return;
                    if (e instanceof GmailReader.ApiException) {
                        int code = ((GmailReader.ApiException)e).code;
                        if (code == 401) {
                            clearToken(); status("error", "authorization_expired");
                        } else if (code == 403) status("error", "gmail_access_denied");
                        else if (code == 429) status("error", "gmail_rate_limited");
                        else status("error", "gmail_sync_failed");
                    } else status("error", "gmail_sync_failed");
                });
            }
        });
    }
    private void clearToken() {
        String token = accessToken; accessToken = null;
        if (token != null) authorization.clearToken(ClearTokenRequest.builder().setToken(token).build());
    }
    private void disconnect() {
        authGeneration++; generation++; authorizing = false; syncing = false;
        clearToken(); importedJson = null;
        deliver(EMPTY.substring(0, EMPTY.length() - 1) + ",\"cleared\":true}");
        Account account = gmailAccount;
        gmailAccount = null;
        final long ticket = authGeneration;
        try {
            RevokeAccessRequest.Builder builder = RevokeAccessRequest.builder()
                 .setScopes(Collections.singletonList(new Scope(GMAIL_SCOPE)));
            if (account != null) builder.setAccount(account);
            authorization.revokeAccess(builder.build())
                 .addOnSuccessListener(this, result -> { if(ticket == authGeneration) status("disconnected", "access_revoked"); })
                 .addOnFailureListener(this, error -> { if(ticket == authGeneration) status("disconnected", "local_disconnected_revoke_failed"); });
        } catch (RuntimeException error) { status("disconnected", "local_disconnected_revoke_failed"); }
    }
    private void status(String state, String message) { status(state, message, -1); }
    private void status(String state, String message, int count) {
        if (!activePage()) return;
        try {
            JSONObject value = new JSONObject().put("state", state).put("message", message);
            if (count >= 0) value.put("count", count);
            String serialized = JSONObject.quote(value.toString());
            web.evaluateJavascript("if (typeof window.careerTraceGmailStatus === 'function') window.careerTraceGmailStatus(JSON.parse(" + serialized + "));", null);
        } catch (JSONException ignored) { }
    }
    private void deliver(String data) {
        // JSON-quote the entire object. Imported fields can never supply script syntax.
        String serialized = JSONObject.quote(data).replace("\u2028", "\\u2028").replace("\u2029", "\\u2029");
        web.evaluateJavascript("if (typeof window.careerTraceImport === 'function') window.careerTraceImport(JSON.parse(" + serialized + "));", null);
    }
    @Override protected void onDestroy() {
        authGeneration++; generation++; accessToken = null; gmailAccount = null; importedJson = null;
        worker.shutdownNow();
        if (web != null) {
            web.removeJavascriptInterface("CareerTraceAndroid");
            web.destroy();
        }
        super.onDestroy();
    }
}
