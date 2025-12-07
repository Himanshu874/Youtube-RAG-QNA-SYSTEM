import re
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled
from deep_translator import GoogleTranslator

def extract_video_id(url: str) -> str:
    """Extract YouTube video ID from URL"""
    pattern = r"(?:v=|\/)([0-9A-Za-z_-]{11}).*"
    match = re.search(pattern, url)
    if match:
        return match.group(1)
    raise ValueError("Invalid YouTube URL")

def fetch_transcript(video_id: str) -> str:
    """Fetch YouTube transcript in any available language and return as text"""
    try:
        # Try to get English transcript first
        transcript_list = YouTubeTranscriptApi().fetch(video_id, languages=['en'])
        transcript_text = " ".join(chunk.text for chunk in transcript_list)
        return transcript_text
    except Exception as e:
        # If English not available, try to get any available transcript
        print(f"English transcript not available, trying other languages...")
        try:
            # Get transcript without specifying language - will get first available
            transcript_list = YouTubeTranscriptApi().fetch(video_id, languages=['hi', 'en', 'es', 'fr', 'de'])
            transcript_text = " ".join(chunk.text for chunk in transcript_list)
            
            # Translate to English
            print(f"Translating transcript to English...")
            transcript_text = translate_to_english(transcript_text)
            
            return transcript_text
                
        except TranscriptsDisabled:
            raise ValueError("Transcripts are disabled for this video.")
        except Exception as ex:
            raise ValueError(f"Could not fetch transcript: {ex}")

def translate_to_english(text: str) -> str:
    """Translate text to English in chunks if too long"""
    import time
    
    try:
        # deep_translator has a limit of ~5000 characters per request
        max_len = 4500
        chunks = [text[i:i+max_len] for i in range(0, len(text), max_len)]
        
        translated_chunks = []
        for i, chunk in enumerate(chunks):
            print(f"Translating chunk {i+1}/{len(chunks)}...")
            
            # Retry logic for translation
            for attempt in range(3):
                try:
                    translator = GoogleTranslator(source='auto', target='en')
                    translated = translator.translate(chunk)
                    translated_chunks.append(translated)
                    time.sleep(1)  # Delay to avoid rate limiting
                    break
                except Exception as e:
                    if attempt < 2:
                        print(f"Translation attempt {attempt+1} failed, retrying...")
                        time.sleep(3)
                    else:
                        raise e
        
        return " ".join(translated_chunks)
    except Exception as e:
        print(f"Translation error: {e}")
        # Return original text if translation fails
        print("Translation failed, returning original text")
        return text
