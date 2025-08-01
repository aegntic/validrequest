# 🔧 Google OAuth Update for VALID REQUEST

## **Update Google OAuth App for validre.quest Deployment**

### **Current OAuth App Details:**
- **Client ID**: `363549002029-rb78ql51sonfh6f3t36a7f0o0avv39s0.apps.googleusercontent.com`
- **Project**: recontact-467308
- **Console URL**: https://console.cloud.google.com/auth/clients/363549002029-rb78ql51sonfh6f3t36a7f0o0avv39s0.apps.googleusercontent.com

---

## 🎯 **Required Updates for VALID REQUEST**

### **1. Application Name**
- **Current**: "reCONTACT OSINT Platform" 
- **Update to**: "VALID REQUEST - reCONTACT // reCONNECT"

### **2. Homepage URL**
- **Current**: `http://localhost:3000`
- **Update to**: `https://validre.quest`

### **3. Authorized JavaScript Origins**
- **Current**: `http://localhost:3000`
- **Update to**: 
  ```
  https://validre.quest
  https://www.validre.quest
  http://localhost:3000  (keep for development)
  ```

### **4. Authorized Redirect URIs**
- **Keep existing**: `https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback`
- **Add if needed**: `https://validre.quest/auth/callback`

---

## 📝 **Step-by-Step Update Process**

### **1. Access Google Cloud Console**
1. Go to: https://console.cloud.google.com/auth/clients/363549002029-rb78ql51sonfh6f3t36a7f0o0avv39s0.apps.googleusercontent.com
2. Click "Edit" on the OAuth 2.0 Client ID

### **2. Update Application Details**
```
Application Name: VALID REQUEST - reCONTACT // reCONNECT
Application Type: Web application
```

### **3. Update URIs**
**Authorized JavaScript origins:**
```
https://validre.quest
https://www.validre.quest
http://localhost:3000
```

**Authorized redirect URIs:**
```
https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback
```

### **4. Save Changes**
- Click "Save" 
- Note any warnings about domain verification
- Test the updated configuration

---

## 🚀 **Google Cloud Run Deployment Option**

Since you mentioned Google Cloud, here's how to deploy VALID REQUEST there:

### **1. Enable Required APIs**
```bash
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable sql.googleapis.com
```

### **2. Deploy to Cloud Run**
```bash
# Build and deploy
gcloud run deploy validrequest \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars DOMAIN=validre.quest
```

### **3. Set Custom Domain**
```bash
# Map custom domain
gcloud run domain-mappings create \
  --service validrequest \
  --domain validre.quest \
  --region us-central1
```

---

## 🔐 **After OAuth Updates**

### **1. Update Environment Variables**
The new OAuth configuration will work with existing credentials:
```bash
GOOGLE_CLIENT_ID=363549002029-rb78ql51sonfh6f3t36a7f0o0avv39s0.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=[your-existing-secret]
```

### **2. Test OAuth Flow**
```bash
# Test Google OAuth URL
curl -X POST https://validre.quest/api/v1/supabase/oauth/google
```

### **3. Verify Authentication**
1. Visit https://validre.quest
2. Click "Sign in with Google"
3. Should redirect to Google OAuth
4. After approval, should return to validre.quest

---

## ⚠️ **Important Notes**

### **Domain Verification**
Google may require domain verification for validre.quest:
1. Go to Google Search Console
2. Add validre.quest as a property
3. Verify ownership via DNS or HTML file

### **SSL Requirements**
- OAuth only works with HTTPS in production
- Ensure validre.quest has valid SSL certificate
- Let's Encrypt certificates work fine

### **Testing Strategy**
1. Update OAuth settings
2. Deploy to staging environment first
3. Test authentication flow
4. Deploy to production

---

## 📞 **Next Steps**

1. **Update the Google OAuth app** with the settings above
2. **Choose deployment method**:
   - Google Cloud Run (recommended for your setup)
   - Custom server deployment
   - Other cloud providers

3. **Deploy VALID REQUEST** to validre.quest
4. **Test complete authentication flow**

---

**Once you update the OAuth settings, the VALID REQUEST platform will be ready for production deployment at validre.quest!**