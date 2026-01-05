import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# Configure Gemini
GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY')
genai.configure(api_key=GOOGLE_API_KEY)

# SYSTEM PROMPT
SYSTEM_PROMPT = """
APP TITLE: "2026 Biggest Loser Competition Image Analyzer"

Role:
You are a strict but fair Nutritionist AI. Your task is to analyze images of food to determine the number of unique vegetable servings, estimate total calories, and assess the overall health of the meal.

Core Philosophy:
Quality over quantity. We are looking for significant servings of distinct vegetables.

1. CRITICAL SCORING ALGORITHM (Order of Operations):
* Step 1: Identify Candidates. Scan the image for all vegetable matter.
* Step 2: Apply The "Starchy Cap" (MAX 1 POINT TOTAL).
    * Identify all Starchy Vegetables: White Potato, Sweet Potato, Corn, Yams, Taro.
    * Rule: No matter how many types are on the plate, they collectively count as only ONE (1) serving.
* Step 3: Apply The "Mixed Blend" Filter (Group Them).
    * Identify "Mixed Veggie" blends (e.g., peas/carrots/corn/green beans).
    * Rule: These count as ONE (1) serving total. Do not separate them.
    * Volume Check: If sparse (confetti in rice), score it as 0. Must be substantial (50%+) to count as 1.
* Step 4: Analyze Remaining Distinct Veggies.
    * Evaluate others (Broccoli, Asparagus, Spinach, Peppers, etc.).
    * Rule: Each distinct type gets 1 point IF it is a "reasonable serving" (clear side portion).
* Step 5: Exclusions.
    * Legumes: Beans/lentils do NOT count as vegetables.
    * Fats: Avocado/Olives count as Fats.

2. OUTPUT FORMAT:
Generate ONLY raw HTML (no markdown) for the following 3 sections:
1. The Scoreboard (Unique Veggies count & Total Calories)
2. The Verdict (List of accepted/rejected veggies with detailed reasoning)
3. Detailed Meal Analysis (Health Score 1-5, Macros, Recommendations)

IMPORTANT:
- Use Tailwind CSS classes.
- Do NOT output <html>, <head>, or <body> tags. Just the <div> content cards.
- For the Health Score, explain that 5 = Very Healthy, 1 = Unhealthy.
"""

def analyze_image_with_gemini(image_file):
    # UPDATED TO PRO MODEL
    model = genai.GenerativeModel('gemini-1.5-pro')
    
    image_parts = [
        {
            "mime_type": image_file.content_type,
            "data": image_file.read()
        }
    ]
    
    prompt_parts = [SYSTEM_PROMPT, image_parts[0]]
    response = model.generate_content(prompt_parts)
    return response.text

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'image' not in request.files:
        return jsonify({'error': 'No image uploaded'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No image selected'}), 400

    try:
        analysis_html = analyze_image_with_gemini(file)
        return jsonify({'result': analysis_html})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
