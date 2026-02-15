# OMI LinkedIn Integration

Voice-activated LinkedIn posting through your OMI device! Post professional updates and insights using natural speech.

## Features

- 🎤 Voice-activated LinkedIn posting
- 🤖 AI-powered content cleaning and formatting  
- 💼 Professional tone optimization
- 🔐 Secure OAuth authentication
- 📱 Mobile-friendly setup interface
- ⚡ Real-time posting

## Setup Instructions

### 1. LinkedIn Developer App Setup

1. Go to [LinkedIn Developer Portal](https://www.linkedin.com/developers/)
2. Create a new app
3. In app settings:
   - Add `r_liteprofile`, `r_emailaddress`, and `w_member_social` scopes
   - Add your redirect URL: `http://your-domain.com/auth/callback`
4. Copy your Client ID and Client Secret

### 2. Environment Configuration

1. Copy `.env.template` to `.env`
2. Fill in your credentials:

```env
LINKEDIN_CLIENT_ID=your_linkedin_client_id
LINKEDIN_CLIENT_SECRET=your_linkedin_client_secret
OPENAI_API_KEY=your_openai_api_key
OAUTH_REDIRECT_URL=http://localhost:8000/auth/callback
```

### 3. Installation

```bash
pip install -r requirements.txt
```

### 4. Run the Server

```bash
python main_simple.py
```

### 5. Connect Your OMI Device

1. Visit `http://localhost:8000/?uid=your_omi_user_id`
2. Click "Connect LinkedIn Account"
3. Complete OAuth authentication
4. Start using voice commands!

## Voice Commands

### Trigger Phrases
- "Post to LinkedIn"
- "LinkedIn post" 
- "Share on LinkedIn"
- "LinkedIn now"
- "Create LinkedIn post"

### End Phrases (Optional)
- "End post"
- "Stop posting"
- "That's the post"
- "Finish post"

## Usage Examples

```
"Post to LinkedIn. Just completed an amazing project on machine learning! 
The insights we gained about data visualization will help so many teams."
```

```
"LinkedIn post. Excited to share my experience from today's AI conference. 
The future of technology is incredibly bright. End post."
```

```
"Share on LinkedIn. Grateful for the opportunity to work with such talented 
developers on this innovative solution."
```

## How It Works

1. **Voice Detection**: OMI captures your speech and sends transcript
2. **Trigger Recognition**: AI detects LinkedIn posting intent
3. **Content Extraction**: Extracts the post content after trigger phrase
4. **AI Processing**: Cleans up speech-to-text artifacts, improves formatting
5. **Professional Formatting**: Optimizes tone for LinkedIn audience
6. **Instant Posting**: Posts directly to your LinkedIn feed

## API Endpoints

- `GET /` - Setup instructions and authentication
- `GET /auth?uid=<user_id>` - Start OAuth flow
- `GET /auth/callback` - OAuth callback handler
- `POST /webhook?session_id=<id>&uid=<user_id>` - OMI webhook receiver
- `GET /setup-completed?uid=<user_id>` - Check authentication status
- `GET /health` - Health check

## Technical Features

- **Smart Content Detection**: AI automatically detects when you're done speaking
- **Professional Tone**: Content is optimized for professional networking
- **Error Handling**: Graceful handling of API errors and network issues
- **Token Management**: Automatic token refresh and expiration handling
- **Persistent Storage**: User data survives server restarts
- **Security**: OAuth 2.0 secure authentication flow

## Deployment

### Railway/Heroku
1. Set environment variables in dashboard
2. Deploy from GitHub
3. Update `OAUTH_REDIRECT_URL` to your deployed domain

### Docker
```bash
docker build -t omi-linkedin .
docker run -p 8000:8000 --env-file .env omi-linkedin
```

## Troubleshooting

### Authentication Issues
- Verify LinkedIn app scopes include `w_member_social`
- Check redirect URL matches exactly
- Ensure client credentials are correct

### Posting Failures  
- Check LinkedIn API rate limits
- Verify token hasn't expired
- Ensure content meets LinkedIn's guidelines

### Voice Recognition Issues
- Speak clearly and at moderate pace
- Use explicit trigger phrases
- Try saying "End post" for manual completion

## Contributing

1. Fork the repository
2. Create your feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

MIT License - feel free to use and modify for your needs!

## Support

For issues or questions:
1. Check existing GitHub issues
2. Create new issue with detailed description
3. Include logs and error messages

---

Made with ❤️ for the OMI community