package io.careertrace.app;

import org.json.JSONArray;
import org.json.JSONObject;
import org.junit.Test;
import java.util.ArrayList;
import java.util.List;
import static org.junit.Assert.*;

public class GmailReaderTest {
  private JSONObject mail(String thread,String subject,String snippet,boolean sent,int day) throws Exception {
      JSONArray headers=new JSONArray()
        .put(new JSONObject().put("name","Subject").put("value",subject))
        .put(new JSONObject().put("name","From").put("value","Recruiter <recruiting@fictional.example>"))
        .put(new JSONObject().put("name","To").put("value","Jobs <jobs@fictional.example>"));
      return new JSONObject().put("id","id-"+day).put("threadId",thread)
        .put("internalDate",Long.toString(1704067200000L+86400000L*day))
        .put("snippet",snippet).put("payload",new JSONObject().put("headers",headers))
        .put("labelIds",new JSONArray().put(sent?"SENT":"INBOX"));
  }
  @Test public void classifyAndGroupWithoutInventingAttendance() throws Exception {
      List<GmailReader.Evidence> records=new ArrayList<>();
      records.add(GmailReader.parse(mail("t1","Bewerbung als Engineer","",true,1)));
      records.add(GmailReader.parse(mail("t1","Re: Bewerbung als Engineer","Vielen Dank für Ihre Bewerbung.",false,2)));
      records.add(GmailReader.parse(mail("t1","Einladung zum Vorstellungsgespräch","",false,3)));
      records.add(GmailReader.parse(mail("t1","Einladung zum Vorstellungsgespräch","",false,3)));
      records.add(GmailReader.parse(mail("t1","Application","Unfortunately we will not proceed with your application.",false,4)));
      assertTrue(records.stream().allMatch(e->e!=null)); JSONArray cases=GmailReader.group(records);
      assertEquals(1,cases.length());JSONObject c=cases.getJSONObject(0);
      assertEquals("rejected",c.getString("status"));assertEquals("fictional.example",c.getString("company"));
      assertEquals("Engineer",c.getString("role"));assertEquals("2024-01-02",c.getString("applied_date"));
      assertEquals(1,c.getJSONArray("interviews").length());
      assertEquals("invited",c.getJSONArray("interviews").getJSONObject(0).getString("status"));
      assertFalse(c.has("snippet"));assertFalse(c.has("subject"));
  }
  @Test public void alertsAreExcludedAndConditionalInvitationIsNotEvidence() throws Exception {
      assertNull(GmailReader.parse(mail("a","Security alert","Your application password",false,1)));
      assertNull(GmailReader.parse(mail("b","Application","If you are selected we invite you to an interview.",false,2)));
      assertNull(GmailReader.parse(mail("c","Re: job offer","Thanks",false,3)));
  }
}
