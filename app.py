import os
import json
import re
from flask import Flask, request, render_template
from dotenv import load_dotenv
from openai import OpenAI

# Load Groq API Key
load_dotenv('groq.env')
api_key = os.getenv('GROQ_API_KEY')

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=api_key
)
MODEL_NAME = "llama-3.3-70b-versatile"

app = Flask(__name__)

def clean_json_response(text):
    text = text.strip()
    match = re.search(r'```json\s*(.*?)\s*```', text, re.DOTALL)
    if match:
        text = match.group(1)
    else:
        match = re.search(r'```\s*(.*?)\s*```', text, re.DOTALL)
        if match:
            text = match.group(1)
    return text.strip()

def search_movies_with_openai(query):
    prompt = (
        f"You are a movie database API. Find all actual films matching or closely matching the user query: '{query}'.\n"
        "If there are spelling errors (e.g., 'interstellarr'), correct it to the actual movie ('Interstellar').\n"
        "If there are multiple distinct real movies with this title (e.g. 'Frozen', 'Avatar'), return ALL of them with their correct year.\n"
        "Return ONLY a raw JSON array of objects. No markdown, no code blocks, no extra text.\n"
        "Each object must have exactly these fields:\n"
        '- "title": (string) The corrected movie title\n'
        '- "year": (integer) The release year\n'
        '- "genre": (string) Genres comma separated\n'
        '- "director": (string) The real director name\n'
    )
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2
        )
        cleaned_text = clean_json_response(response.choices[0].message.content)
        results = json.loads(cleaned_text)
        if isinstance(results, list):
            return results
        elif isinstance(results, dict):
            return [results]
        return []
    except Exception as e:
        print(f"Error querying OpenAI for search: {e}")
        return []

def generate_critic_review(title, year, genre, director):
    prompt = (
        f"You are a professional movie critic. Generate a sophisticated review for the movie:\n"
        f"Title: {title}\n"
        f"Year: {year}\n"
        f"Director: {director}\n"
        f"Genre: {genre}\n\n"
        "Return ONLY a raw JSON object (no markdown, no code blocks) with these fields:\n"
        '- "rating": (float) A rating out of 10.0 (e.g., 9.2)\n'
        '- "verdict": (string) A one-word verdict (e.g., "Masterpiece", "Excellent", "Very Good", "Good", "Average", "Disappointing")\n'
        '- "summary": (string) A beautiful, witty critic-style summary (3-4 sentences) tailored to this specific movie.\n'
    )
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )
        cleaned_text = clean_json_response(response.choices[0].message.content)
        return json.loads(cleaned_text)
    except Exception as e:
        print(f"Error generating review: {e}")
        return {
            "rating": 7.5,
            "verdict": "Good",
            "summary": f"A notable film within the {genre} genre directed by {director}."
        }

@app.route('/')
def home():
    q = request.args.get('title', '')
    selected = request.args.get('selected', '')
    print(f"req received: title = {q}")

    searched = False
    matches = []
    selected_movie = None
    review = None

    if q:
        searched = True
        if selected == 'true':
            year = request.args.get('year', '')
            genre = request.args.get('genre', '')
            director = request.args.get('director', '')
            selected_movie = {"title": q, "year": year, "genre": genre, "director": director}
            review = generate_critic_review(q, year, genre, director)
        else:
            matches = search_movies_with_openai(q)
            if len(matches) == 1:
                selected_movie = matches[0]
                review = generate_critic_review(
                    selected_movie['title'],
                    selected_movie['year'],
                    selected_movie['genre'],
                    selected_movie['director']
                )

    return render_template('index.html', q=q, searched=searched, matches=matches,
                           selected_movie=selected_movie, review=review)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
