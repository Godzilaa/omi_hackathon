import requests
from typing import Optional, Dict, Any
import os
from dotenv import load_dotenv
import json
import urllib.parse

load_dotenv()  # Load .env file


class LinkedInClient:
    """Handles LinkedIn API interactions."""
    
    def __init__(self):
        self.client_id = os.getenv("LINKEDIN_CLIENT_ID")
        self.client_secret = os.getenv("LINKEDIN_CLIENT_SECRET")
        self._state_to_uid = {}  # Map state to our uid
        
        # LinkedIn API endpoints
        self.auth_url = "https://www.linkedin.com/oauth/v2/authorization"
        self.token_url = "https://www.linkedin.com/oauth/v2/accessToken"
        self.api_base = "https://api.linkedin.com/v2"
        
    async def post_to_linkedin(self, access_token: str, text: str) -> Optional[Dict[str, Any]]:
        """Post content to LinkedIn."""
        try:
            # First, get the user's profile to get their URN
            profile_response = await self._get_user_profile(access_token)
            if not profile_response:
                return {"success": False, "error": "Failed to get user profile"}
            
            user_urn = f"urn:li:person:{profile_response['id']}"
            
            # Create the post payload
            post_data = {
                "author": user_urn,
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.ShareContent": {
                        "shareCommentary": {
                            "text": text
                        },
                        "shareMediaCategory": "NONE"
                    }
                },
                "visibility": {
                    "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
                }
            }
            
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
                "X-Restli-Protocol-Version": "2.0.0"
            }
            
            response = requests.post(
                f"{self.api_base}/ugcPosts",
                json=post_data,
                headers=headers
            )
            
            if response.status_code in [200, 201]:
                result = response.json()
                return {
                    "success": True,
                    "post_id": result.get("id"),
                    "text": text,
                    "response": result
                }
            else:
                print(f"LinkedIn API Error: {response.status_code} - {response.text}")
                return {
                    "success": False,
                    "error": f"LinkedIn API error: {response.status_code}"
                }
                
        except Exception as e:
            print(f"LinkedIn posting error: {e}")
            import traceback
            traceback.print_exc()
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_user_profile(self, access_token: str) -> Optional[Dict[str, Any]]:
        """Get the authenticated user's profile."""
        try:
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            }
            
            response = requests.get(
                f"{self.api_base}/me",
                headers=headers
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Profile fetch error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"Profile fetch exception: {e}")
            return None
    
    def get_authorization_url(self, redirect_uri: str, uid: str) -> str:
        """Generate LinkedIn OAuth authorization URL."""
        # Generate a simple state parameter
        import secrets
        state = secrets.token_urlsafe(32)
        
        # Store the uid mapping
        self._state_to_uid[state] = uid
        
        # Updated LinkedIn OAuth scopes - use proper v2 scopes
        scope = "openid profile email w_member_social"
        
        # Build authorization URL
        params = {
            "response_type": "code",
            "client_id": self.client_id,
            "redirect_uri": redirect_uri,
            "state": state,
            "scope": scope
        }
        
        auth_url = f"{self.auth_url}?" + urllib.parse.urlencode(params)
        print(f"🔗 Generated auth URL: {auth_url}")  # Debug logging
        return auth_url
    
    def get_access_token(self, authorization_code: str, redirect_uri: str, state: str) -> tuple[Dict[str, Any], str]:
        """Exchange authorization code for access token."""
        try:
            # Get the uid for this state
            uid = self._state_to_uid.get(state)
            if not uid:
                raise Exception("Invalid state parameter")
            
            # Prepare token exchange request
            token_data = {
                "grant_type": "authorization_code",
                "code": authorization_code,
                "redirect_uri": redirect_uri,
                "client_id": self.client_id,
                "client_secret": self.client_secret
            }
            
            headers = {
                "Content-Type": "application/x-www-form-urlencoded"
            }
            
            response = requests.post(
                self.token_url,
                data=token_data,
                headers=headers
            )
            
            if response.status_code == 200:
                token_info = response.json()
                
                # Clean up state mapping
                del self._state_to_uid[state]
                
                return token_info, uid
            else:
                raise Exception(f"Token exchange failed: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"Token exchange error: {e}")
            raise e
    
    def refresh_access_token(self, refresh_token: str) -> Optional[Dict[str, Any]]:
        """Refresh an expired access token."""
        try:
            token_data = {
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
                "client_id": self.client_id,
                "client_secret": self.client_secret
            }
            
            headers = {
                "Content-Type": "application/x-www-form-urlencoded"
            }
            
            response = requests.post(
                self.token_url,
                data=token_data,
                headers=headers
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except Exception as e:
            print(f"Token refresh error: {e}")
            return None