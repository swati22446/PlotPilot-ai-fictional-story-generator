from flask import Flask, request, jsonify, send_from_directory
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

def generate_ai_story(character_name, theme, genre, location, length):
    """Generate story using OpenAI GPT"""
    
    # Map length to word count
    length_map = {
        "short": "500-800 words",
        "medium": "1000-1500 words",
        "long": "2000-3000 words"
    }
    
    word_count = length_map.get(length, "1000-1500 words")
    
    # Create the prompt
    prompt = f"""Write an engaging and creative story with the following specifications:

Character Name: {character_name}
Theme: {theme}
Genre: {genre}
Location/Setting: {location}
Length: {word_count}

Please write a complete, well-structured story with a clear beginning, middle, and end. Make it immersive, descriptive, and engaging. Include dialogue where appropriate and bring the characters and setting to life."""

    try:
        # Call OpenAI API
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # or "gpt-4o", "gpt-3.5-turbo"
            messages=[
                {"role": "system", "content": "You are a creative storytelling expert who writes engaging, immersive stories."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=4096,
            temperature=0.9
        )
        
        story_text = response.choices[0].message.content
        
        return {
            "success": True,
            "story": story_text,
            "character": character_name,
            "theme": theme,
            "genre": genre,
            "location": location
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/styles.css')
def style():
    return send_from_directory('.', 'styles.css')

@app.route('/script.js')
def script():
    return send_from_directory('.', 'script.js')

@app.route('/api/generate', methods=['POST'])
def generate():
    try:
        data = request.json
        
        character_name = data.get('characterName', 'The Protagonist')
        theme = data.get('theme', 'Adventure')
        genre = data.get('genre', 'Fantasy')
        location = data.get('location', 'Unknown Land')
        length = data.get('length', 'medium')
        
        result = generate_ai_story(character_name, theme, genre, location, length)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)