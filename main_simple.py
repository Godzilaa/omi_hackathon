from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from datetime import datetime
import os
from dotenv import load_dotenv
from typing import List, Dict, Any

# Fix for Railway/production: Allow OAuth over HTTP (Railway handles HTTPS at proxy)
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

from simple_storage import SimpleUserStorage, SimpleSessionStorage, OAuthStateStorage, users, save_users
from linkedin_client import LinkedInClient
from linkedin_post_detector import LinkedInPostDetector

load_dotenv()

# Initialize services
linkedin_client = LinkedInClient()
post_detector = LinkedInPostDetector()

app = FastAPI(
    title="OMI LinkedIn Integration",
    description="Real-time LinkedIn posting via OMI voice commands",
    version="1.0.0"
)


@app.get("/")
async def root(uid: str = Query(None)):
    """Root endpoint with setup instructions."""
    # If uid provided, show personalized setup page
    if uid:
        auth_url = f"/auth?uid={uid}"
        return HTMLResponse(content=f"""
        <html>
            <head>
                <meta name="viewport" content="width=device-width, initial-scale=1">
                <style>
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
                        margin: 0;
                        padding: 20px;
                        background: linear-gradient(135deg, #0077B5 0%, #005885 100%);
                        min-height: 100vh;
                    }}
                    .container {{
                        max-width: 600px;
                        margin: 0 auto;
                        background: white;
                        border-radius: 16px;
                        padding: 30px;
                        box-shadow: 0 10px 40px rgba(0,0,0,0.2);
                    }}
                    h1 {{
                        color: #0077B5;
                        margin-top: 0;
                        font-size: 28px;
                    }}
                    .icon {{
                        font-size: 48px;
                        margin-bottom: 20px;
                    }}
                    .step {{
                        background: #f8f9fa;
                        padding: 15px;
                        border-radius: 8px;
                        margin: 15px 0;
                        border-left: 4px solid #0077B5;
                    }}
                    .step h3 {{
                        margin-top: 0;
                        color: #0077B5;
                        font-size: 16px;
                    }}
                    .example {{
                        background: #e8f4fd;
                        padding: 10px;
                        border-radius: 6px;
                        margin: 10px 0;
                        font-style: italic;
                    }}
                    .btn {{
                        display: inline-block;
                        background: #0077B5;
                        color: white;
                        padding: 15px 30px;
                        border-radius: 30px;
                        text-decoration: none;
                        font-weight: bold;
                        margin: 20px 0;
                        transition: background 0.3s;
                    }}
                    .btn:hover {{
                        background: #005885;
                    }}
                    ul {{
                        line-height: 1.8;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="icon">💼✨</div>
                    <h1>LinkedIn Voice Poster</h1>
                    <p>Share professional updates with your voice using OMI!</p>
                    
                    <a href="{auth_url}" class="btn">🔐 Connect LinkedIn Account</a>
                    
                    <div class="step">
                        <h3>📱 How to Use</h3>
                        <p>After connecting your LinkedIn account:</p>
                        <ol>
                            <li>Say <strong>"Post to LinkedIn"</strong> to your OMI device</li>
                            <li>Speak your professional update naturally</li>
                            <li>AI automatically formats it for LinkedIn</li>
                            <li>Your post goes live instantly! 🚀</li>
                        </ol>
                    </div>
                    
                    <div class="step">
                        <h3>💬 Examples</h3>
                        <div class="example">
                            "Post to LinkedIn. Just finished an incredible project on machine learning and data visualization!"
                        </div>
                        <div class="example">
                            "LinkedIn post. Excited to share insights from today's conference about the future of AI. End post."
                        </div>
                        <div class="example">
                            "Share on LinkedIn. Grateful for the amazing team I get to work with every day."
                        </div>
                    </div>
                    
                    <div class="step">
                        <h3>🎯 Trigger Phrases</h3>
                        <ul>
                            <li>"Post to LinkedIn"</li>
                            <li>"LinkedIn post"</li>
                            <li>"Share on LinkedIn"</li>
                            <li>"LinkedIn now"</li>
                            <li>"Create LinkedIn post"</li>
                        </ul>
                    </div>
                    
                    <div class="step">
                        <h3>💡 Pro Tips</h3>
                        <ul>
                            <li>Speak professionally but authentically</li>
                            <li>AI automatically formats for professional tone</li>
                            <li>Say "End post" to finish explicitly</li>
                            <li>Natural pauses are detected automatically</li>
                            <li>Perfect for quick industry insights and updates</li>
                        </ul>
                    </div>
                    
                    <p style="text-align: center; color: #666; margin-top: 30px;">
                        Made with ❤️ for professional OMI users
                    </p>
                </div>
            </body>
        </html>
        """)
    
    # Default API info
    return {
        "app": "OMI LinkedIn Integration",
        "version": "1.0.0",
        "status": "active",
        "storage": "in-memory (simple mode)",
        "endpoints": {
            "auth": "/auth?uid=<user_id>",
            "webhook": "/webhook?session_id=<session>&uid=<user_id>",
            "setup_check": "/setup-completed?uid=<user_id>"
        }
    }


@app.get("/auth")
async def auth_start(uid: str = Query(..., description="User ID from OMI")):
    """Start OAuth flow for LinkedIn authentication."""
    redirect_uri = os.getenv("OAUTH_REDIRECT_URL", "https://f813-106-51-158-52.ngrok-free.app/auth/callback")
    
    try:
        # Get authorization URL
        auth_url = linkedin_client.get_authorization_url(redirect_uri, uid)
        return RedirectResponse(url=auth_url)
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"OAuth initialization failed: {str(e)}")


@app.get("/auth/callback")
async def auth_callback(
    request: Request,
    state: str = Query(None),
    code: str = Query(None),
    error: str = Query(None),
    error_description: str = Query(None)
):
    """Handle OAuth callback from LinkedIn."""
    
    # Check for LinkedIn OAuth errors first
    if error:
        return HTMLResponse(
            content=f"""
            <html><body style='font-family: Arial, sans-serif; padding: 20px;'>
                <h1 style='color: red;'>❌ LinkedIn OAuth Error</h1>
                <p><strong>Error:</strong> {error}</p>
                <p><strong>Description:</strong> {error_description or 'No description provided'}</p>
                <h3>Common Solutions:</h3>
                <ul>
                    <li>Check if LinkedIn app has correct redirect URL: <code>https://f813-106-51-158-52.ngrok-free.app/auth/callback</code></li>
                    <li>Verify LinkedIn app has these scopes: <code>openid profile email w_member_social</code></li>
                    <li>Make sure LinkedIn app is not in development mode restrictions</li>
                </ul>
                <a href="/" style="color: blue;">← Try again</a>
            </body></html>
            """,
            status_code=400
        )
    
    if not code:
        return HTMLResponse(
            content="""
            <html><body style='font-family: Arial, sans-serif; padding: 20px;'>
                <h1 style='color: red;'>❌ Authorization Failed</h1>
                <p>No authorization code received from LinkedIn.</p>
                <p>This usually means the OAuth was cancelled or there was an error.</p>
                <a href="/" style="color: blue;">← Try again</a>
            </body></html>
            """,
            status_code=400
        )
    
    try:
        redirect_uri = os.getenv("OAUTH_REDIRECT_URL", "https://f813-106-51-158-52.ngrok-free.app/auth/callback")
        
        # Exchange code for access token
        token_info, uid = linkedin_client.get_access_token(code, redirect_uri, state)
        
        # Save user data
        access_token = token_info.get("access_token")
        refresh_token = token_info.get("refresh_token")
        expires_in = token_info.get("expires_in", 5184000)  # Default 60 days
        
        # Store tokens
        SimpleUserStorage.save_user(uid, access_token, refresh_token, expires_in)
        
        return HTMLResponse(content=f"""
        <html>
            <head>
                <meta name="viewport" content="width=device-width, initial-scale=1">
                <style>
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
                        margin: 0;
                        padding: 20px;
                        background: linear-gradient(135deg, #0077B5 0%, #005885 100%);
                        min-height: 100vh;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                    }}
                    .container {{
                        max-width: 500px;
                        background: white;
                        border-radius: 16px;
                        padding: 40px;
                        text-align: center;
                        box-shadow: 0 10px 40px rgba(0,0,0,0.2);
                    }}
                    .success-icon {{
                        font-size: 64px;
                        margin-bottom: 20px;
                    }}
                    h1 {{
                        color: #0077B5;
                        margin: 0 0 20px 0;
                    }}
                    .highlight {{
                        background: #e8f4fd;
                        padding: 20px;
                        border-radius: 8px;
                        margin: 20px 0;
                        border-left: 4px solid #0077B5;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="success-icon">✅</div>
                    <h1>LinkedIn Connected Successfully!</h1>
                    <p>Your OMI device can now post to LinkedIn with voice commands.</p>
                    
                    <div class="highlight">
                        <h3>🎤 Try it now:</h3>
                        <p><strong>"Post to LinkedIn, Excited to be using voice commands for professional updates!"</strong></p>
                    </div>
                    
                    <p style="color: #666; margin-top: 30px;">
                        User ID: {uid[:10]}...
                    </p>
                </div>
            </body>
        </html>
        """)
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return HTMLResponse(
            content=f"""
            <html><body style='font-family: Arial, sans-serif; padding: 20px;'>
                <h1 style='color: red;'>❌ Authentication Error</h1>
                <p>Failed to complete LinkedIn authentication.</p>
                <p>Error: {str(e)}</p>
                <p>Please try the authentication process again.</p>
            </body></html>
            """,
            status_code=500
        )


@app.get("/setup-completed")
async def setup_completed(uid: str = Query(...)):
    """Check if user has completed LinkedIn setup."""
    try:
        is_auth = SimpleUserStorage.is_authenticated(uid)
        is_expired = SimpleUserStorage.is_token_expired(uid) if is_auth else True
        
        return {
            "setup_completed": is_auth and not is_expired,
            "authenticated": is_auth,
            "token_expired": is_expired,
            "uid": uid
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/webhook")
async def webhook(
    request: Request,
    session_id: str = Query(..., description="Session ID from OMI"),
    uid: str = Query(..., description="User ID from OMI")
):
    """Handle OMI webhook for LinkedIn posting."""
    try:
        # Parse request body
        try:
            request_data = await request.json()
        except Exception as e:
            return {"success": False, "error": "Invalid JSON in request body"}
        
        # Extract transcript
        transcript = request_data.get("text", "").strip()
        
        if not transcript:
            return {"success": False, "error": "No transcript provided"}
        
        print(f"📝 LinkedIn Webhook - Session: {session_id}, UID: {uid}, Text: {transcript}")
        
        # Get or create session
        session = SimpleSessionStorage.get_or_create_session(session_id, uid)
        
        # Process transcript for LinkedIn post (ALWAYS process, ignore auth for testing)
        post_content = await post_detector.process_voice_command(transcript)
        
        if post_content:
            print(f"🎉 Generated LinkedIn Post:\\n{post_content}")
            
            # For now, just return the generated content instead of posting
            # TODO: Re-enable actual LinkedIn posting once OAuth is fixed
            return {
                "success": True,
                "message": "LinkedIn post generated successfully! (Authentication needed for actual posting)",
                "post_content": post_content,
                "session_id": session_id,
                "note": "Fix LinkedIn app configuration to enable actual posting"
            }
        else:
            # No complete post detected yet, just acknowledge
            return {
                "success": True,
                "message": "Transcript received, no LinkedIn post detected",
                "session_id": session_id
            }
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "error": f"Webhook processing failed: {str(e)}"
        }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "OMI LinkedIn Integration",
        "version": "1.0.0",
        "users_count": len(users)
    }


@app.get("/users")
async def list_users() -> Dict[str, Any]:
    """List all registered users (for debugging)."""
    user_list = []
    for uid, user_data in users.items():
        user_list.append({
            "uid": uid,
            "created_at": user_data.get("created_at"),
            "has_token": bool(user_data.get("access_token")),
            "token_expired": SimpleUserStorage.is_token_expired(uid)
        })
    
    return {
        "total_users": len(users),
        "users": user_list
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)