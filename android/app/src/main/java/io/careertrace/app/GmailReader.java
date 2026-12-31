package io.careertrace.app;

import org.json.JSONArray;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.URL;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import javax.net.ssl.HttpsURLConnection;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.function.BooleanSupplier;
import java.util.function.IntConsumer;
import java.util.regex.Pattern;
import java.util.regex.Matcher;

/** No persistence, no raw email content or credentials in the dashboard payload. */
final class GmailReader {
    private static final String BASE = "https://gmail.googleapis.com/gmail/v1/users/me/";
    private static final String QUERY = "after:2022/12/31 -in:drafts {subject:bewerbung subject:application subject:interview subject:vorstellungsgespräch subject:einladung subject:absage subject:zusage subject:recruitment subject:jobangebot subject:joboffer}";
    static final int LIMIT = 2500;
    private static final Pattern REJECT = rx("leider.{0,70}(?:absagen|nicht berücksichtigen|nicht weiterverfolgen|andere kandidaten)|absage (?:zu|für)|unfortunately.{0,90}(?:not (?:be|move|proceed)|unsuccessful)|not (?:selected|moving forward)|regret to inform");
    private static final Pattern OFFER = rx("arbeitsvertrag|wir möchten ihnen.{0,55}(?:angebot|stelle)|wir freuen uns.{0,55}(?:zusage|angebot)|offer of employment|we(?: are|'re) pleased to offer|job offer|offer letter|fachliche zusage");
    private static final Pattern INTERVIEW = rx("einladung.{0,50}(?:gespräch|interview|kennenlernen)|vorstellungsgespräch.{0,40}(?:termin|einladung)|invite.{0,50}(?:interview|call)|interview invitation|interview scheduled|einladung zum gespräch");
    private static final Pattern REQUEST = rx("bitte.{0,70}(?:senden|schicken|hochladen|nachreichen)|(?:zeugnis|unterlagen|notenspiegel).{0,30}(?:benötigen|nachreichen)|please.{0,45}(?:send|provide|submit|upload).{0,45}(?:documents|transcript|certificate|information)");
    private static final Pattern ACK = rx("eingang.{0,30}bewerbung|bewerbung.{0,50}(?:erhalten|eingegangen)|vielen dank.{0,40}bewerbung|thank you for applying|application.{0,45}(?:received|submitted)");
    private static final Pattern CULT = rx("password|passwort|verification code|bestätigungscode|security alert|sicherheitswarnung|job alert|stellenalarm");
    private static final Pattern ROLE = rx("(?:bewerbung als|bewerbung (?:für|um)(?: die stelle als)?|application for|application as|position:|stelle als)\\s+([^|\\n\\r;]{2,100})");
    private static final Pattern JOB = rx("\\b(?:JR_?\\d{5,}|MER[0-9A-Z]{7}|REF\\d{4,}[A-Z]?|A00\\d{6,}|Job[- ]?ID[: #]+[\\w-]+)\\b");
    private static Pattern rx(String p){return Pattern.compile(p,Pattern.CASE_INSENSITIVE|Pattern.UNICODE_CASE);}
    static final class ApiException extends IOException {
        final int code;
        ApiException(int code){super("Gmail API HTTP "+code);this.code=code;}
    }
    private static String enc(String x){try { return URLEncoder.encode(x, "UTF-8"); } catch (java.io.UnsupportedEncodingException e) { throw new AssertionError(e); }}
    private static JSONObject get(String path, String token) throws Exception {
        HttpsURLConnection c=(HttpsURLConnection)new URL(BASE+path).openConnection();
        c.setRequestMethod("GET");
        c.setInstanceFollowRedirects(false);
        c.setConnectTimeout(20000); c.setReadTimeout(30000);
        c.setRequestProperty("Authorization","Bearer "+token);
        c.setRequestProperty("Accept","application/json");
        try {
            int code=c.getResponseCode();
            if(code<200||code>=300)throw new ApiException(code);
            try(InputStream in=c.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                byte[] b=new byte[8192];int n,total=0;
                while((n=in.read(b))!=-1){total+=n;if(total>4*1024*1024)throw new IOException("Gmail response too large");out.write(b,0,n);}
                return new JSONObject(new String(out.toByteArray(),StandardCharsets.UTF_8));
            }
        }finally{c.disconnect();}
    }
    static JSONObject sync(String token, BooleanSupplier canceled, IntConsumer progress) throws Exception {
        List<Evidence> records=new ArrayList<>();
        Set<String> seen=new HashSet<>();
        String page="";boolean truncated=false;
        do {
            if(canceled.getAsBoolean())throw new InterruptedException();
            JSONObject batch=get("messages?q="+enc(QUERY)+"&maxResults=500&fields="+enc("messages(id,threadId),nextPageToken")+(page.isEmpty()?"":"&pageToken="+enc(page)),token);
            JSONArray refs=batch.optJSONArray("messages");
            if(refs!=null)for(int i=0;i<refs.length();i++){
                if(canceled.getAsBoolean())throw new InterruptedException();
                JSONObject ref=refs.getJSONObject(i);
                String id=ref.optString("id");
                if(id.isEmpty()||!seen.add(id))continue;
                if(seen.size()>LIMIT){truncated=true;break;}
                JSONObject message=get("messages/"+enc(id)+"?format=full&fields="+enc("id,threadId,internalDate,labelIds,snippet,payload(headers(name,value))"),token);
                Evidence item=parse(message);if(item!=null)records.add(item);
                if(seen.size()%25==0)progress.accept(seen.size());
            }
            page=batch.optString("nextPageToken");
        }while(!page.isEmpty()&&!truncated);
        return new JSONObject().put("mode","local").put("connected",true).put("accounts_count",1)
            .put("last_sync",Instant.now().toString()).put("cases",group(records)).put("truncated",truncated).put("messages_scanned",Math.min(seen.size(),LIMIT))
            .put("coverage",new JSONObject().put("since","2023-01-01").put("max_messages",LIMIT).put("truncated",truncated).put("complete",!truncated).put("listed",Math.min(seen.size(),LIMIT)).put("scanned",Math.min(seen.size(),LIMIT)).put("matched",records.size()).put("skipped",0).put("evidence","subject+snippet"));
    }
    static final class Evidence {
        String thread,job,company,role,date,kind;
        Evidence(String thread,String job,String company,String role,String date,String kind){this.thread=thread;this.job=job;this.company=company;this.role=role;this.date=date;this.kind=kind;}
    }
    static String header(JSONObject obj,String key){
        JSONObject payload=obj.optJSONObject("payload");if(payload==null)return "";
        JSONArray arr=payload.optJSONArray("headers");if(arr==null)return "";
        for(int i=0;i<arr.length();i++){JSONObject h=arr.optJSONObject(i);if(h!=null&&key.equalsIgnoreCase(h.optString("name")))return h.optString("value");}
        return "";
    }
    static Evidence parse(JSONObject msg){
        String subject=header(msg,"Subject"),snippet=msg.optString("snippet","").split("(?:\\n>|On .{0,80}wrote:|Am .{0,80}schrieb:)",2)[0];
        if(CULT.matcher(subject).find()||CULT.matcher(snippet).find())return null;
        String t=subject+" "+snippet;boolean sent=false;
        JSONArray labels=msg.optJSONArray("labelIds");if(labels!=null)for(int i=0;i<labels.length();i++)if("SENT".equals(labels.optString(i)))sent=true;
        boolean reply=rx("^(?:re|aw|fwd|fw|wg|tr)\\s*:").matcher(subject).find();String evidence=reply?snippet:t;
        String kind;
        if(sent&&!reply&&rx("bewerbung|application").matcher(subject).find())kind="applied";
        else if(sent)return null;
        else if(REJECT.matcher(evidence).find()&&OFFER.matcher(evidence).find())return null;
        else if(REJECT.matcher(evidence).find())kind="rejected";
        else if(OFFER.matcher(evidence).find())kind="offer";
        else if(INTERVIEW.matcher(evidence).find()&&!rx("if you are selected|should you be selected|falls sie ausgewählt|wenn sie ausgewählt").matcher(evidence).find())kind="invited";
        else if(REQUEST.matcher(evidence).find())kind="request";
        else if(ACK.matcher(evidence).find())kind="ack";
        else return null;
        String address=header(msg,sent?"To":"From"),company="";
        Matcher domain=rx("@([a-z0-9.-]+\\.[a-z]{2,})").matcher(address);
        if(domain.find())company=domain.group(1).toLowerCase(Locale.ROOT);
        if(company.isEmpty())company="Unknown";
        Matcher roleMatch=ROLE.matcher(subject);String role=roleMatch.find()?roleMatch.group(1).trim():"";
        Matcher jobMatch=JOB.matcher(subject);String job=jobMatch.find()?jobMatch.group().toUpperCase(Locale.ROOT):"";
        String date;try{date=Instant.ofEpochMilli(Long.parseLong(msg.optString("internalDate"))).atZone(ZoneOffset.UTC).toLocalDate().toString();}catch(Exception ex){date="";}
        if(date.isEmpty())return null;
        String thread=msg.optString("threadId",msg.optString("id"));if(thread.isEmpty())return null;
        return new Evidence(thread,job,company,role,date,kind);
    }
    static JSONArray group(List<Evidence> records) throws Exception {
        records.sort(Comparator.comparing(e->e.date)); Map<String,JSONObject> cases=new LinkedHashMap<>();
        for(Evidence e:records){
            String key=e.job.isEmpty()?e.thread:e.company+"|"+e.job;
            JSONObject c=cases.get(key);
            if(c==null){
                c=new JSONObject().put("id","gmail-"+(cases.size()+1)).put("company",e.company).put("role",e.role)
                    .put("category","unknown").put("status","open").put("applied_date",JSONObject.NULL).put("first_evidence_date",e.date)
                    .put("request",false).put("interviews",new JSONArray()).put("outcome_date",JSONObject.NULL);
                cases.put(key,c);
            }
            if(c.optString("role").isEmpty()&&!e.role.isEmpty())c.put("role",e.role);
            if(e.kind.equals("applied")&&c.isNull("applied_date"))c.put("applied_date",e.date);
            if(e.kind.equals("request"))c.put("request",true);
            if(e.kind.equals("invited")){
                JSONArray a=c.getJSONArray("interviews");boolean exists=false;
                for(int i=0;i<a.length();i++)if(e.date.equals(a.getJSONObject(i).optString("date")))exists=true;
                if(!exists)a.put(new JSONObject().put("date",e.date).put("status","invited"));
            }
            if(e.kind.equals("offer")||e.kind.equals("rejected")){
                c.put("status",e.kind);c.put("outcome_date",e.date);
            }
        }
        JSONArray result=new JSONArray();for(JSONObject c:cases.values())result.put(c);return result;
    }
}
