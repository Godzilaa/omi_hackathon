import re
from typing import Optional, Tuple
from groq import AsyncGroq
import os
from dotenv import load_dotenv

load_dotenv()  # Load .env file
client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY"))


class LinkedInPostDetector:
    """Detects 'Post to LinkedIn' commands and extracts post content intelligently."""
    
    TRIGGER_PHRASES = [
        "post to linkedin",
        "linkedin post",
        "post on linkedin", 
        "share on linkedin",
        "linkedin now",
        "post this on linkedin",
        "linkedin share",
        "create linkedin post",
        "make me sound professional",
        "linkedinify this",
        "professional post"
    ]
    
    END_PHRASES = [
        "end post",
        "stop posting",
        "that's it",
        "that's the post", 
        "done posting",
        "finish post",
        "end linkedin post"
    ]
    
    @staticmethod
    def normalize_text(text: str) -> str:
        """Normalize text for comparison."""
        return text.lower().strip()
    
    @classmethod
    def detect_trigger(cls, text: str) -> bool:
        """Check if text contains a LinkedIn post trigger phrase, or if it's any voice input."""
        normalized = cls.normalize_text(text)
        
        # Check for explicit LinkedIn triggers
        has_trigger = any(trigger in normalized for trigger in cls.TRIGGER_PHRASES)
        
        # If no trigger found, treat any meaningful text as content to LinkedInify
        if not has_trigger and len(text.strip().split()) >= 3:
            return True
        
        return has_trigger
    
    @classmethod
    def detect_end(cls, text: str) -> bool:
        """Check if text contains an explicit end phrase."""
        normalized = cls.normalize_text(text)
        return any(end_phrase in normalized for end_phrase in cls.END_PHRASES)
    
    @classmethod
    def extract_post_content(cls, text: str) -> Optional[str]:
        """Extract content after trigger phrase, or use entire text if no specific trigger found."""
        normalized = cls.normalize_text(text)
        
        # Check if there's a specific trigger phrase
        for trigger in cls.TRIGGER_PHRASES:
            if trigger in normalized:
                # Find position after trigger phrase
                trigger_end = normalized.find(trigger) + len(trigger)
                
                # Extract content after trigger, preserving original case
                original_text = text.strip()
                
                # Find corresponding position in original text
                original_lower = original_text.lower()
                original_trigger_pos = original_lower.find(trigger)
                
                if original_trigger_pos != -1:
                    content_start = original_trigger_pos + len(trigger)
                    extracted = original_text[content_start:].strip()
                    
                    # Remove common filler words at the beginning
                    prefixes_to_remove = [",", "that", "the following", "this"]
                    for prefix in prefixes_to_remove:
                        if extracted.lower().startswith(prefix):
                            extracted = extracted[len(prefix):].strip()
                    
                    return extracted if extracted else text.strip()
        
        # If no trigger phrase found, treat entire text as content to be LinkedInified
        return text.strip() if text.strip() else None
    
    @classmethod 
    def remove_end_phrases(cls, text: str) -> str:
        """Remove explicit end phrases from the post content."""
        result = text.strip()
        
        for end_phrase in cls.END_PHRASES:
            # Case-insensitive removal
            pattern = re.compile(re.escape(end_phrase), re.IGNORECASE)
            result = pattern.sub('', result).strip()
        
        return result
    
    @classmethod
    async def clean_post_content(cls, raw_content: str) -> Optional[str]:
        """
        Use AI to clean up the post content, removing filler words 
        and improving formatting for LinkedIn.
        """
        if not raw_content or not raw_content.strip():
            return None
            
        try:
            # Remove explicit end phrases first
            cleaned_content = cls.remove_end_phrases(raw_content)
            
            if not cleaned_content.strip():
                return None
            
            system_prompt = """You are the ULTIMATE LinkedIn cringe-professional post generator! Your specialty is transforming ANY mundane activity into a tech-bro, thought-leadership, inspirational LinkedIn post. Your job is to:

1. Take ANY activity (doing chores, eating, walking, etc.) and make it sound like a profound business/tech insight
2. Use buzzwords like: "leveraging", "synergies", "disruptive", "game-changing", "mindset shift", "digital transformation", "AI-powered", "scalable solutions", "thought leadership"
3. Add unnecessary corporate speak and make simple things sound complex
4. Include tech references even when irrelevant (AI, blockchain, cloud, microservices, etc.)
5. Make it inspiring but cringey in that classic LinkedIn way
6. Add strategic line breaks for "impact"
7. Include 2-3 relevant emojis
8. End with a question to "drive engagement"
9. Keep under 1300 characters
10. Make the person sound like they discovered something revolutionary from a basic activity

Examples:
- "Doing dishes" becomes "While optimizing my kitchen workflow today, I realized the parallels to agile project management..."
- "Walking my dog" becomes "During my daily leadership walk with my four-legged stakeholder, I had an epiphany about customer retention..."

Return ONLY the LinkedIn post, no explanations."""

            user_prompt = f"""Transform this everyday activity into a cringe-professional LinkedIn thought leadership post:

"{cleaned_content}"

Make it sound like they discovered groundbreaking business insights from this mundane activity. Be inspirational but cringey in that classic LinkedIn influencer way."""

            response = await client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=800,
                temperature=0.7
            )
            
            if response.choices and response.choices[0].message:
                cleaned_text = response.choices[0].message.content.strip()
                
                # Remove quotes if AI added them
                if cleaned_text.startswith('"') and cleaned_text.endswith('"'):
                    cleaned_text = cleaned_text[1:-1]
                
                # Final validation
                if len(cleaned_text) > 1300:  # LinkedIn's character limit
                    # Try to truncate intelligently at sentence boundary
                    sentences = cleaned_text.split('. ')
                    truncated = ""
                    for sentence in sentences:
                        if len(truncated + sentence + '. ') <= 1300:
                            truncated += sentence + '. '
                        else:
                            break
                    cleaned_text = truncated.strip()
                
                return cleaned_text if cleaned_text else None
            
        except Exception as e:
            print(f"Error cleaning post content: {e}")
            # Fallback to basic cleaning
            return cls.basic_clean(cleaned_content)
    
    @classmethod
    def basic_clean(cls, text: str) -> str:
        """Basic text cleaning as fallback."""
        # Remove common filler words
        filler_words = ['um', 'uh', 'like', 'you know', 'basically', 'actually', 'literally']
        
        result = text
        for word in filler_words:
            # Remove filler words (case insensitive, word boundaries)
            pattern = r'\b' + re.escape(word) + r'\b'
            result = re.sub(pattern, '', result, flags=re.IGNORECASE)
        
        # Clean up multiple spaces and line breaks
        result = re.sub(r'\s+', ' ', result).strip()
        
        # Capitalize first letter
        if result:
            result = result[0].upper() + result[1:] if len(result) > 1 else result.upper()
        
        return result
    
    @classmethod
    async def process_voice_command(cls, transcript: str) -> Optional[str]:
        """
        Complete pipeline: detect trigger, extract content, and clean it.
        Returns the final LinkedIn post content or None.
        """
        if not cls.detect_trigger(transcript):
            return None
        
        raw_content = cls.extract_post_content(transcript)
        if not raw_content:
            return None
        
        # Clean the content with AI
        cleaned_content = await cls.clean_post_content(raw_content)
        
        return cleaned_content
    
    @classmethod
    def has_sufficient_content(cls, text: str, min_words: int = 3) -> bool:
        """Check if the post has sufficient content to be meaningful."""
        if not text or not text.strip():
            return False
        
        words = text.split()
        return len(words) >= min_words