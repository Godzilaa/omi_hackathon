# LinkedIn App Setup Guide

## Create New LinkedIn Developer App

1. **Go to LinkedIn Developer Portal:**
   - Visit: https://www.linkedin.com/developers/apps
   - Click "Create app"

2. **App Information:**
   - **App name:** OMI LinkedIn Voice Poster
   - **LinkedIn Page:** Select your personal/company page
   - **Privacy policy URL:** https://your-domain.com/privacy (or use a placeholder)
   - **App logo:** Upload any logo image

3. **Products (CRITICAL):**
   - ✅ Enable "Sign In with LinkedIn using OpenID Connect"
   - ✅ Enable "Share on LinkedIn" 
   - ✅ Enable "Marketing Developer Platform" (if available)
   - Wait for approval (usually instant for basic products)

4. **Auth Settings:**
   
   **Redirect URLs:** (Add both)
   ```
   https://f813-106-51-158-52.ngrok-free.app/auth/callback
   http://localhost:8000/auth/callback
   ```
   
   **OAuth 2.0 scopes:** (Should auto-populate after enabling products)
   - openid
   - profile  
   - email
   - w_member_social

5. **Get Credentials:**
   
   **Auth Tab → Application credentials:**
   - Copy **Client ID** 
   - Copy **Client Secret**
   - Update your .env file

## Test with Minimal Scopes

If still having issues, try basic scopes first:
- Only request: `openid profile email`
- Test authentication 
- Then add `w_member_social` for posting

## Common Issues

- **"Bummer" error:** App products not enabled or scopes don't match
- **Redirect mismatch:** URL in app must match exactly (including https)
- **Invalid client:** Wrong client ID or app not approved
- **Unauthorized:** Missing required scopes or products not enabled

## Debug Steps

1. Check browser network tab for actual error details  
2. Verify redirect URL matches exactly
3. Ensure products are enabled and approved
4. Try with minimal scopes first
5. Create fresh app if needed