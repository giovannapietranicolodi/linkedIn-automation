import os
import pandas as pd
import google.generativeai as genai
import requests
from datetime import datetime

# 1. AI Configuration (Gemini)
# Pro Tip: Using a persona ensures the post sounds like YOU, a Senior QA.
genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel('gemini-1.5-flash')

def generate_post(topic):
    persona_prompt = (
        f"Context: I am a Senior Quality Assurance Engineer living in Vancouver, Canada. "
        f"Task: Write a short, engaging LinkedIn post about: {topic}. "
        f"Guidelines: Use a professional yet authentic tone. Share practical insights. "
        f"Avoid AI buzzwords like 'delve' or 'revolutionize'. "
        f"Include 3 relevant hashtags and end with a question to drive comments. "
        f"Language: English."
    )
    response = model.generate_content(persona_prompt)
    return response.text

# 2. LinkedIn Post Function
def post_to_linkedin(content):
    access_token = os.environ["LINKEDIN_ACCESS_TOKEN"]
    # Your URN format: urn:li:person:XXXXX
    author_id = os.environ["LINKEDIN_PERSON_ID"] 
    
    url = "https://api.linkedin.com/v2/ugcPosts"
    headers = {
        'Authorization': f'Bearer {access_token}',
        'X-Restli-Protocol-Version': '2.0.0'
    }
    
    post_data = {
        "author": author_id,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": content},
                "shareMediaCategory": "NONE"
            }
        },
        "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"}
    }
    
    response = requests.post(url, json=post_data, headers=headers)
    return response

# 3. Main Logic
try:
    df = pd.read_csv('topics.csv')
    
    # Get the first pending topic
    pending_rows = df[df['status'] == 'pending']
    
    if not pending_rows.empty:
        idx = pending_rows.index[0]
        current_topic = df.loc[idx, 'topic']
        
        print(f"🤖 Generating post for: {current_topic}")
        generated_text = generate_post(current_topic)
        
        print("📤 Posting to LinkedIn...")
        res = post_to_linkedin(generated_text)
        
        if res.status_code == 201:
            print("✅ Success!")
            df.at[idx, 'status'] = 'posted'
            df.at[idx, 'posted_date'] = datetime.now().strftime('%Y-%m-%d')
            df.to_csv('topics.csv', index=False)
        else:
            print(f"❌ Failed: {res.status_code} - {res.text}")
    else:
        print("📭 No pending topics left in the CSV.")

except Exception as e:
    print(f"⚠️ Error: {e}")