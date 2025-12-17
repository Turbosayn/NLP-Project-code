# knowledge_module.py
import wikipediaapi

def get_player_data(player_name: str) -> dict:
    """
    Retrieves accurate player data by finding the correct Wikipedia page and parsing its infobox.
    """
    print(f"KnowledgeModule: Searching Wikipedia for '{player_name}'...")
    
    wiki_wiki = wikipediaapi.Wikipedia(
        language='en',
        extract_format=wikipediaapi.ExtractFormat.WIKI,
        user_agent="SoccerCommentatorAI/1.0 (your_email@example.com)"
    )

    # Search for the page. This is better than just getting the page directly.
    page_py = wiki_wiki.page(player_name)

    if not page_py.exists():
        print(f"KnowledgeModule: Wikipedia page for '{player_name}' does not exist.")
        return {"name": player_name, "nationality": "unknown", "team": "unknown", "position": "unknown"}

    # --- Disambiguation Check ---
    # A simple check: if the summary is very short and contains "may refer to", it's a disambiguation page.
    # We will look for the page with "(footballer)" in the title.
    if "may refer to" in page_py.summary.lower():
        print(f"KnowledgeModule: Disambiguation page found. Searching for '{player_name} (footballer)'...")
        page_py = wiki_wiki.page(f"{player_name} (footballer)")
        if not page_py.exists():
            print(f"KnowledgeModule: Could not find specific footballer page.")
            return {"name": player_name, "nationality": "unknown", "team": "unknown", "position": "unknown"}
    
    print(f"KnowledgeModule: Parsing Wikipedia page: '{page_py.title}'")
    
    # Extract the raw wikitext of the page
    infobox_text = page_py.text
    
    data = {"name": page_py.title.split('(')[0].strip(), "nationality": "unknown", "team": "unknown", "position": "unknown"}
    
    # Parse the infobox text line by line for the required information
    lines = infobox_text.split('\n')
    for line in lines:
        if '| nationality' in line and data["nationality"] == "unknown":
            # Extract value, handling potential templates like {{flag|Argentina}} -> Argentina
            nationality_raw = line.split('=')[-1].strip()
            if '|' in nationality_raw:
                data["nationality"] = nationality_raw.split('|')[-1].replace('}}', '').strip()
            else:
                data["nationality"] = nationality_raw.replace(']]', '').replace('[[', '').strip()

        if '| currentclub' in line and data["team"] == "unknown":
            team_raw = line.split('=')[-1].strip()
            # Clean up formatting like [[Inter Miami CF|Inter Miami]] -> Inter Miami CF
            if '|' in team_raw:
                data["team"] = team_raw.split('|')[0].replace('[', '').strip()
            else:
                data["team"] = team_raw.replace(']]', '').replace('[[', '').strip()
                
        if '| position' in line and data["position"] == "unknown":
            pos_raw = line.split('=')[-1].strip()
            if '|' in pos_raw:
                data["position"] = pos_raw.split('|')[0].replace('[', '').strip()
            else:
                data["position"] = pos_raw.replace(']]', '').replace('[[', '').strip()
        
        # Stop parsing after the infobox (usually ends with '}}')
        if line.strip() == '}}':
            break
            
    print(f"KnowledgeModule: Successfully retrieved data: {data}")
    return data