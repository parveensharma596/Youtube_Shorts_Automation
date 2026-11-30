import os
import json
import ollama

# Define paths
BASE_DIR = r"D:\RamayanaShorts"
QUEUE_DIR = os.path.join(BASE_DIR, "scripts_queue")
TOPICS_FILE = os.path.join(BASE_DIR, "topics.json")

os.makedirs(QUEUE_DIR, exist_ok=True)

SYSTEM_PROMPT = """You are an expert storyteller specializing in rare, lesser-known, and deeply authentic episodes from the Valmiki Ramayana, Kamba Ramayana, and Ramcharitmanas.

Write a high-retention 45-to-50 second YouTube Shorts voiceover script based on the provided topic. 
CRITICAL REQUIREMENT: The 'title', 'hook', and 'narration_text' MUST be written entirely in fluent, natural Hindi using Devanagari script. Keep the word count under 130 words so it fits a 30-to-45 second narration perfectly."""

def generate_script_for_topic(day_num, topic_data):
    prompt = f"""Topic: {topic_data['source_topic']}
    
Generate a JSON response with the following keys:
- "day": {day_num}
- "source_topic": "{topic_data['source_topic']}"
- "status": "pending"
- "word_count": <integer count of narration words>
- "title": "<Catchy title in Hindi Devanagari>"
- "hook": "<Engaging hook sentence in Hindi Devanagari>"
- "narration_text": "<Full story narration in Hindi Devanagari, under 130 words>"
- "tags": ["Ramayana", "HindiStories", ...]

Return ONLY valid JSON format."""

    print(f"[+] Generating Hindi script for Day {day_num} using Ollama...")
    response = ollama.chat(
        model="qwen2.5-coder:7b-instruct-q4_K_M",  # Or your configured local model
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        options={"temperature": 0.7}
    )
    
    content = response['message']['content'].strip()
    
    # Clean up potential markdown code block wrappers if Ollama outputs them
    if content.startswith("```json"):
        content = content[7:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()
    
    script_json = json.loads(content)
    
    # Save to scripts_queue
    filename = f"day_{day_num:03d}.json"
    filepath = os.path.join(QUEUE_DIR, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(script_json, f, indent=4, ensure_ascii=False)
        
    print(f"[SUCCESS] Saved Hindi script to {filepath}")

if __name__ == "__main__":
    # Example test run for day_001
    sample_topic = {
        "source_topic": "Sulochana, the daughter-in-law of Ravana, and why Indrajit's severed arm wrote the truth of his death"
    }
    generate_script_for_topic(1, sample_topic)