import os
from vision_module import detect_event_from_clip_real
from knowledge_module import get_player_data
from commentary_module import generate_commentary

# In main.py, replace the run_commentary_pipeline function and the __main__ block

# The function now accepts a player_name
def run_commentary_pipeline(video_path: str, player_name: str = None):
    """
    This function runs the full pipeline.
    If a player_name is provided, it uses it. Otherwise, it uses the placeholder from the vision module.
    """
    print("--- Starting Soccer Commentary Pipeline ---")

    # 1. Vision Module
    event_info = detect_event_from_clip_real(video_path)
    print("\n[Step 1 - Vision] -> Detected Event:")
    print(event_info)
    
    player_data = get_player_data(player_name)
    
    print("\n[Step 2 - Knowledge] -> Retrieved Player Data:")
    print(player_data)

    # 3. Commentary Module
    print("\n[Step 3 - Generation] -> Generating final commentary...")
    final_commentary = generate_commentary(event_info, player_data)

    print("\n--- PIPELINE COMPLETE ---")
    print("\nFINAL COMMENTARY:")
    print(f'>>> "{final_commentary}" <<<')
    
    # We will return the final commentary so the app can use it
    return final_commentary

# We update the main block to reflect this change (optional)
if __name__ == "__main__":
    test_clip_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clips", "test.mp4")
    print(f"Attempting to load video from absolute path: {test_clip_path}")
    
    # We can test by passing a player name directly
    run_commentary_pipeline(test_clip_path, player_name="Lionel Messi")