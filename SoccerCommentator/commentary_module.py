from openai import OpenAI

# We are now pointing the OpenAI client to our local Ollama server.
# The 'litellm' library handles this redirection for us.
# The api_key can be anything, as it's not needed for a local model.
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama", 
)
# ---------------------

# In commentary_module.py, replace the generate_commentary function

def generate_commentary(event_info: dict, player_data: dict) -> str:
    """
    Generates soccer commentary using the rich, structured data from Wikidata.
    """
    print("CommentaryModule: Generating commentary using local model...")

    # A new, more detailed prompt that uses all the accurate data
    prompt = f"""
    You are an expert soccer commentator. Generate one exciting, broadcast-style sentence for the following event, using the detailed player information provided.

    - Event: A player performed a "{event_info['event']}".
    - Player Name: {player_data['name']}
    - Player's Nationality: {player_data['nationality']}
    - Player's Team: {player_data['team']}
    - Player's Position: {player_data['position']}

    Be creative and energetic. Weave in the team and position. For example, if the event is a "Shot" for Messi, you might say:
    "There he goes! The Inter Miami forward, Lionel Messi, unleashes a blistering shot!"
    """

    try:
        response = client.chat.completions.create(
            # Important: Change the model name to the one you downloaded
            model="llama3", 
            messages=[{"role": "user", "content": prompt}],
            temperature=0.8,
            max_tokens=100
        )
        commentary = response.choices[0].message.content.strip()
        print("CommentaryModule: Commentary generated successfully.")
        return commentary
    except Exception as e:
        print(f"CommentaryModule: An error occurred. Is Ollama running? Error: {e}")
        return "Error generating commentary."

# This block allows us to test the file directly
if __name__ == "__main__":
    # Make sure the Ollama application is running on your computer first!
    sample_event_info = {"event": "Shot", "player_id": "player123"}
    sample_player_context = {'name': 'Lionel Messi', 'team': 'unknown', 'nationality': 'Argentine'}

    final_commentary = generate_commentary(sample_event_info, sample_player_context)
    
    print("\n--- Test Output for commentary_module.py ---")
    print(f'Generated Commentary: "{final_commentary}"')
    print("------------------------------------------")