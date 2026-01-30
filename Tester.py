import os
import google.generativeai as generativeai

os.environ["GEMINI_API_KEY"] = "AIzaSyAma8sv3_yXGSjntB_6mSLd8xTwHpCNX44"
generativeai.configure(api_key=os.environ["GEMINI_API_KEY"])

response = generativeai.generate_text(
    model="models/text-bison-001",  
    prompt="Bonjour, génère un court texte LaTeX pour test."
)

print(response.text)
