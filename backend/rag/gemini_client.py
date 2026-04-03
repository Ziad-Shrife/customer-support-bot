import os
from groq import Groq

def ask_gemini(prompt: str, is_data_analysis: bool = False) -> str:
    """
    Send prompt to Groq LLM
    is_data_analysis: If True, uses a model better for data/code analysis
    """
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
    
    # Use different settings for data analysis
    if is_data_analysis:
        model = "llama-3.3-70b-versatile"
        temperature = 0.0  # More deterministic for data
        max_tokens = 2048  # More tokens for detailed analysis
    else:
        model = "llama-3.3-70b-versatile"
        temperature = 0.1
        max_tokens = 1024
    
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=temperature,
        max_tokens=max_tokens
    )
    
    return response.choices[0].message.content